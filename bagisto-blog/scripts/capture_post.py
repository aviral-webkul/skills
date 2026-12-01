# Usage: python3 capture_post.py <post-url> [out-dir]
# Saves a live bagisto.com post as a reference for this skill:
#   <out-dir>/live.md                the metadata, publishing stats and body of the live page, as markdown
#   <out-dir>/featured-card.<ext>    the 768px card the blog listing shows, when the post is on its first page
# Default out-dir: references/posts/<slug>/ in this skill. Rewrites live.md and the card; never touches source/.
# Read live.md afterwards: drop anything written to an AI rather than to a reader before it stays in the skill.
import datetime
import html
import json
import os
import re
import sys
import urllib.request
from html.parser import HTMLParser
from urllib.parse import quote, urlparse

sys.dont_write_bytecode = True

AGENT = "Mozilla/5.0 (compatible; bagisto-blog-skill)"

LISTING = "https://bagisto.com/en/blog/"

if len(sys.argv) < 2:
    sys.exit("Usage: python3 capture_post.py <post-url> [out-dir]")

URL = sys.argv[1]
SLUG = urlparse(URL).path.rstrip("/").rsplit("/", 1)[-1]
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(SKILL, "references", "posts", SLUG))


def fetch(url):
    request = urllib.request.Request(quote(url, safe=":/?#[]@!$&'()*+,;=%"), headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


page = fetch(URL).decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")


def meta(attr, name):
    m = re.search(rf'<meta {attr}="{re.escape(name)}" content="([^"]*)"', page)
    return html.unescape(m.group(1)) if m else ""


h1 = re.search(r'<h1 data-story="article">(.*?)</h1>', page, re.S)
title = html.unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip() if h1 else ""
published = meta("property", "article:published_time")[:10]
modified = meta("property", "article:modified_time")[:10]
keywords = re.search(r'"keywords":(\[[^\]]*\])', page)
word_count = re.search(r'"wordCount":(\d+)', page)
tag_area = page.split('<div class="bs-tags">', 1)[1][:4000] if '<div class="bs-tags">' in page else ""
tags = [html.unescape(t).strip() for t in re.findall(r'<a href="https://bagisto.com/en/tag/[^"]*"[^>]*>([^<]*)</a>', tag_area)]

explanations = []
m = re.search(r"<script id='wkcb-explanation-data' type=\"application/json\">(.*?)</script>", page, re.S)
if m:
    try:
        explanations = [r[0] if isinstance(r, list) else r for r in json.loads(m.group(1)).get("result", [])]
    except ValueError:
        explanations = ["(the explanation JSON could not be parsed)"]

start = page.find('<div class="bs-editor">')
if start < 0:
    sys.exit("No post body (div.bs-editor) found. Is this a bagisto.com blog post?")

ends = [i for i in (page.find("</body></html>", start), page.find('<div class="bs-tags">', start), page.find('<div class="bs-sep">', start)) if i > 0]
body = page[start:min(ends) if ends else None]
body = re.sub(r"<(style|script)\b[^>]*>.*?</\1>", "", body, flags=re.S | re.I)


def code_block(match):
    textarea = re.search(r'<textarea[^>]*class="urvanov-syntax-highlighter-plain[^"]*"[^>]*>(.*?)</textarea>', match.group(0), re.S)
    code = html.unescape(textarea.group(1)) if textarea else "(code not found)"
    return "<pre>" + html.escape(code) + "</pre>"


body = re.sub(r"<!-- Urvanov Syntax Highlighter.*?<!-- \[Format Time:[^>]*-->", code_block, body, flags=re.S)


class Markdown(HTMLParser):
    """Converts the post body to markdown, collecting what the stats need on the way."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.buf, self.links, self.paragraphs, self.images = [], [], [], [], []
        self.lists, self.table, self.row, self.saved = [], None, None, []
        self.in_pre, self.href, self.codes = False, None, 0

    def flush(self, prefix=""):
        text = re.sub(r"[ \t\r\n]+", " ", "".join(self.buf)).strip()
        self.buf = []
        if text:
            self.out.append(prefix + text)
        return text

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "pre":
            self.flush()
            self.in_pre = True
        elif tag in ("h2", "h3", "h4", "p", "div", "details", "blockquote", "table"):
            self.flush()
            if tag == "table":
                self.table = []
        elif tag == "summary":
            self.flush()
            self.buf.append("**Q: ")
        elif tag in ("ul", "ol"):
            self.flush()
            self.lists.append(tag)
        elif tag == "li":
            self.flush()
        elif tag in ("strong", "b"):
            self.buf.append("**")
        elif tag in ("em", "i"):
            self.buf.append("*")
        elif tag == "code" and not self.in_pre:
            self.buf.append("`")
        elif tag == "a":
            self.href = a.get("href", "")
            self.buf.append("[")
        elif tag == "img":
            src = a.get("src", "")
            if src.startswith("data:"):
                src = f"(inline data URI, {len(src) // 1024} KB)"
            self.images.append(src)
            self.flush()
            self.out.append(f"![{a.get('alt', '')}]({src})")
        elif tag == "tr":
            self.row = []
        elif tag in ("td", "th"):
            self.saved, self.buf = self.buf, []
        elif tag == "br":
            self.buf.append(" ")

    def handle_endtag(self, tag):
        if tag == "pre":
            code = "".join(self.buf).strip("\n")
            self.buf, self.in_pre = [], False
            self.codes += 1
            self.out.append("```\n" + code + "\n```")
        elif tag in ("h2", "h3", "h4"):
            self.flush({"h2": "## ", "h3": "### ", "h4": "#### "}[tag])
        elif tag == "p":
            text = self.flush()
            if text:
                self.paragraphs.append(text)
        elif tag == "summary":
            self.buf.append("**")
            self.flush()
        elif tag in ("div", "details"):
            self.flush()
        elif tag == "li":
            text = self.flush("1. " if self.lists and self.lists[-1] == "ol" else "- ")
            if text:
                self.paragraphs.append(text)
        elif tag in ("ul", "ol"):
            self.flush()
            if self.lists:
                self.lists.pop()
        elif tag == "blockquote":
            text = self.flush("> ")
            if text:
                self.paragraphs.append(text[2:])
        elif tag in ("strong", "b"):
            self.buf.append("**")
        elif tag in ("em", "i"):
            self.buf.append("*")
        elif tag == "code" and not self.in_pre:
            self.buf.append("`")
        elif tag == "a":
            self.buf.append(f"]({self.href})")
            self.links.append(self.href)
            self.href = None
        elif tag in ("td", "th"):
            text = re.sub(r"\s+", " ", "".join(self.buf)).strip().replace("|", "\\|")
            self.buf = self.saved
            if self.row is not None:
                self.row.append(text)
        elif tag == "tr":
            if self.table is not None and self.row is not None:
                self.table.append(self.row)
            self.row = None
        elif tag == "table":
            if self.table:
                width = max(len(r) for r in self.table)
                rows = [r + [""] * (width - len(r)) for r in self.table]
                lines = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * width] + ["| " + " | ".join(r) + " |" for r in rows[1:]]
                self.out.append("\n".join(lines))
            self.table = None

    def handle_data(self, data):
        self.buf.append(data)


parser = Markdown()
parser.feed(re.sub(r"<!DOCTYPE[^>]*>|</?html>|</?body>", "", body))
parser.flush()


def visible(text):
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text).replace("**", "").replace("`", "")


long_paragraphs = [(len(visible(t)), t) for t in parser.paragraphs if len(visible(t)) > 150]
internal, subdomain, outbound = set(), set(), set()
for href in parser.links:
    host = urlparse(href).netloc.lower()
    if host in ("bagisto.com", "www.bagisto.com"):
        internal.add(href.split("#")[0])
    elif host.endswith("bagisto.com") or "github.com/bagisto" in href:
        subdomain.add(href)
    elif host:
        outbound.add(href)

h2 = sum(1 for line in parser.out if line.startswith("## "))
h3 = sum(1 for line in parser.out if line.startswith("### "))
inline_images = sum(1 for src in parser.images if src.startswith("(inline"))
description = meta("name", "description")

lines = [
    f"# {title}",
    "",
    f"Captured from {URL} on {datetime.date.today().isoformat()} by `scripts/capture_post.py`.",
    "",
    "## Metadata",
    "",
    f"- **Published:** {published}" + (f" (modified {modified})" if modified and modified != published else ""),
    f"- **Author:** {meta('name', 'author')}",
    f"- **Post title (H1):** {title}",
    f"- **SEO title:** {meta('property', 'og:title')}",
    f"- **Meta description ({len(description)} characters):** {description}",
    f"- **Tags:** {', '.join(tags) if tags else 'none shown'}",
    f"- **Schema keywords:** {', '.join(json.loads(keywords.group(1))) if keywords else 'none'}",
    f"- **Length:** {word_count.group(1) + ' words, ' if word_count else ''}{meta('name', 'twitter:data2') or '?'} reading time",
    f"- **og:image:** {meta('property', 'og:image')}",
    "",
    "## Publishing Stats",
    "",
    f"- **Headings:** {h2} H2, {h3} H3",
    f"- **Paragraphs and list items:** {len(parser.paragraphs)}, of which {len(long_paragraphs)} run over 150 characters",
    f"- **Links:** {len(internal)} distinct bagisto.com pages, {len(subdomain)} subdomain or GitHub, {len(outbound)} outbound",
    f"- **Images:** {len(parser.images)}" + (f", {inline_images} inlined as data: URIs" if inline_images else ""),
    f"- **Code blocks:** {parser.codes}; Explain Code entries: {len(explanations)}",
    "",
]

if explanations:
    flat = [" ".join(e.split()) for e in explanations]
    lines += ["### Explain Code Entries", ""] + [f"{i}. {e}" for i, e in enumerate(flat, 1)] + [""]

lines += ["### Links in Order", ""] + [f"- {href}" for href in parser.links] + [""]

if long_paragraphs:
    lines += ["### Paragraphs Over 150 Characters", ""] + [f"- ({n}) {t}" for n, t in long_paragraphs] + [""]

lines += ["## Body", ""] + [block + "\n" for block in parser.out]

os.makedirs(OUT, exist_ok=True)
live = os.path.join(OUT, "live.md")
open(live, "w", encoding="utf-8").write("\n".join(lines).rstrip() + "\n")
print(live)

listing = fetch(LISTING).decode("utf-8", errors="replace")
cards, last = {}, None
for m in re.finditer(r'(?:src|data-src)="(https://bagisto.com/wp-content/uploads/[^"]+-768x\d+\.(?:png|webp|jpe?g))"|href="https://bagisto.com/en/([a-z0-9-]+)/"', listing):
    if m.group(1):
        last = m.group(1)
    elif last:
        cards.setdefault(m.group(2), last)
        last = None

if SLUG in cards:
    image = fetch(cards[SLUG])
    for old in os.listdir(OUT):
        if old.startswith("featured-card."):
            os.remove(os.path.join(OUT, old))
    card = os.path.join(OUT, "featured-card." + cards[SLUG].rsplit(".", 1)[-1])
    open(card, "wb").write(image)
    print(card)
else:
    print(f"No listing card: the post is not on the first page of {LISTING}. Save its featured image by hand if it matters.")
