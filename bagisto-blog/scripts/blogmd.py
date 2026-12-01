# Shared handling for md2preview.py, md2wp.py and validate.py: finding the post, parsing its
# blocks, inline markup, the header fields, and the publishing checks.
import glob
import html
import math
import os
import re
import sys
from urllib.parse import urlparse

PARAGRAPH_LIMIT = 150

INTERNAL_HOSTS = {"bagisto.com", "www.bagisto.com"}

INTERNAL_LINKS_MIN = 2

PASSIVE_LIMIT = 10

# The widest code line the site's code box shows without scrolling sideways; the user wraps anything longer.
CODE_LINE_LIMIT = 60

# Yoast's keyphrase density range, in percent of the words in the post, code blocks included.
DENSITY_MIN = 0.5
DENSITY_MAX = 3.0

# Yoast's range for the share of H2 and H3 subheadings that carry the keyphrase, in percent.
SUBHEADING_SHARE_MIN = 30
SUBHEADING_SHARE_MAX = 75

# Code fence language to the site highlighter's lang: class; anything else renders as lang:default.
CODE_LANGUAGES = {
    "php": "php", "blade": "php",
    "bash": "sh", "sh": "sh", "shell": "sh", "console": "sh",
    "js": "js", "javascript": "js", "json": "json",
    "css": "css", "html": "xhtml", "xml": "xhtml",
    "sql": "sql", "yaml": "yaml", "yml": "yaml",
}

IRREGULAR_PARTICIPLES = (
    "arisen|beaten|become|begun|bent|bound|bitten|blown|broken|brought|built|burnt|bought|caught|chosen|cut|dealt|done|"
    "drawn|driven|eaten|fallen|fed|felt|fought|found|flown|forbidden|forgotten|forgiven|frozen|given|grown|hung|heard|"
    "hidden|hit|held|hurt|kept|known|laid|led|left|lent|lost|made|meant|met|paid|put|read|ridden|risen|run|said|seen|"
    "sought|sold|sent|set|shaken|shown|shut|spoken|spent|split|spread|stood|stolen|stuck|struck|swept|taken|taught|torn|"
    "told|thought|thrown|understood|worn|won|written|withdrawn|upset|overridden|rewritten|undone"
)

PASSIVE = re.compile(
    r"\b(?:am|is|are|was|were|be|been|being|get|gets|got|gotten|getting)\b"
    r"(?:\s+(?:not|never|also|just|already|easily|often|always|still|then|only|really|fully|slightly|being|been))*"
    r"\s+(?:\w+ed|" + IRREGULAR_PARTICIPLES + r")\b",
    re.I,
)

LINK = re.compile(r"\[([^\]]+)\]\(((?:[^()\s]|\([^()\s]*\))+)\)")

# A Bagisto release written without its v prefix: "Bagisto 2.5.1", "since 2.5.1". Units and decimals are left alone.
BARE_VERSION = re.compile(
    r"(?<![\w.$€£/\\-])([1-3]\.\d+(?:\.\d+)?)(?!\w|\.\d|\s?(?:%|[KMGT]B\b|ms\b|s\b|x\b|"
    r"seconds?\b|minutes?\b|hours?\b|days?\b|million\b|billion\b|stars?\b))"
)

# A version that belongs to another product when its name comes right before it: TLS 1.3, Vue 3.5, OAuth 2.0.
OTHER_PRODUCT = re.compile(
    r"\b(?:HTTP|TLS|SSL|OAuth|OpenAPI|Swagger|API|Vue(?:\.js)?|Tailwind(?: CSS)?|Python|Imagick|Composer|"
    r"Playwright|Pest|PHPUnit|Node(?:\.js)?)\s+$",
    re.I,
)


def find_post_md(script):
    mds = sorted(glob.glob("*-bagisto.md")) or [
        f for f in sorted(glob.glob("*.md")) if not f.lower().startswith("readme") and not f.endswith("-details.md")
    ]
    if len(mds) == 1:
        return mds[0]
    if not mds:
        sys.exit(f"No post .md found here. Run from the post folder or pass the file: {script} <post.md>")
    sys.exit("Several .md candidates (" + ", ".join(mds) + f"). Pass one: {script} <post.md>")


def read_post(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"\s*<!--(.*?)-->\s*", text, flags=re.S)
    header = m.group(1) if m else ""
    return header, text[m.end():] if m else text


def header_fields(header):
    fields = {}
    for line in header.splitlines():
        m = re.match(r"^([A-Z][A-Za-z ()-]+):\s+(.+)$", line.strip())
        if m:
            fields.setdefault(m.group(1).strip(), m.group(2).strip())
    return fields


def inline(s, heading=False):
    """Markdown inline markup as HTML. Inline code goes in bold and italic, never <code>; a heading keeps it plain."""
    codes = []

    def stash(m):
        codes.append(m.group(1) if heading else "<em><strong>" + m.group(1) + "</strong></em>")
        return f"\x00{len(codes) - 1}\x00"

    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", stash, s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    s = LINK.sub(r'<a href="\2">\1</a>', s)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], s)


def plain(s):
    s = LINK.sub(r"\1", s)
    return re.sub(r"[`*]", "", s).strip()


def prose(s):
    """The words a reader sees in a md text, with inline code and link targets left out."""
    return re.sub(r"\s+", " ", plain(re.sub(r"`[^`]*`", " ", s)))


def parse(body):
    """Splits the post body into (kind, ...) blocks; a paragraph may span several lines."""
    lines = body.split("\n")
    blocks, para, i = [], [], 0

    def flush():
        if para:
            blocks.append(("p", " ".join(x.strip() for x in para)))
            para.clear()

    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            flush()
            lang, code = line[3:].strip(), []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            blocks.append(("code", lang, "\n".join(code)))
        elif m := re.match(r"^(#{1,3}) (.*)", line):
            flush()
            blocks.append(("heading", len(m.group(1)), m.group(2).strip()))
        elif m := re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", line):
            flush()
            blocks.append(("image", m.group(1), m.group(2)))
        elif line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s\-:|]+\|$", lines[i + 1]):
            flush()
            header = [c.strip() for c in line.strip().strip("|").split("|")]
            rows = []
            i += 2
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            i -= 1
            blocks.append(("table", header, rows))
        elif re.match(r"^\d+\. ", line) or line.startswith("- "):
            flush()
            ordered, items = line[0].isdigit(), []
            while i < len(lines) and (re.match(r"^\d+\. ", lines[i]) if ordered else lines[i].startswith("- ")):
                items.append(re.sub(r"^(\d+\.|-) ", "", lines[i]).strip())
                i += 1
            i -= 1
            blocks.append(("ol" if ordered else "ul", items))
        elif line.startswith(">"):
            flush()
            quote = []
            while i < len(lines) and lines[i].startswith(">"):
                quote.append(lines[i].lstrip(">").strip())
                i += 1
            i -= 1
            blocks.append(("quote", " ".join(quote)))
        elif line.strip():
            para.append(line)
        else:
            flush()
        i += 1

    flush()
    return blocks


def code_explanations(header):
    """The numbered lines under "Code explanations" in the header, one per code block, in order."""
    lines = header.splitlines()
    for i, line in enumerate(lines):
        if line.strip().lower().startswith("code explanations"):
            found = []
            for item in lines[i + 1:]:
                m = re.match(r"^\s*\d+\.\s+(.+)$", item)
                if not m:
                    break
                found.append(m.group(1).strip())
            return found
    return []


def validate_explanations(blocks, explanations):
    """The site's Explain Code button matches explanations to code blocks by position."""
    count = sum(1 for b in blocks if b[0] == "code")
    failures = []
    if len(explanations) != count:
        failures.append(
            f"{count} code block(s) but {len(explanations)} code explanation(s) in the header;"
            " Explain Code needs exactly one per block, in order"
        )
    failures += [
        f"Code explanation of {len(e)} characters (limit {PARAGRAPH_LIMIT}): {e[:80]}..."
        for e in explanations if len(e) > PARAGRAPH_LIMIT
    ]
    return failures


DETAIL_FIELDS = ("Focus keyphrase", "SEO title", "Slug", "Meta description")


def write_details(src, header, blocks):
    """Writes <post>-details.md beside the md: the fields and code explanations to enter in WordPress."""
    fields = header_fields(header)
    explanations = code_explanations(header)
    codes = [b for b in blocks if b[0] == "code"]
    title = fields.get("Post title") or next((b[2] for b in blocks if b[0] == "heading" and b[1] == 1), "")
    out = [f"# Publishing Details: {title}", ""]
    for field in DETAIL_FIELDS:
        out += [f"## {field}", "", fields.get(field, "(missing from the md header)"), ""]
    out += ["## Code Blocks Explanation", ""]
    if not codes:
        out += ["This post has no code blocks.", ""]
    for i, block in enumerate(codes):
        first = next((line.strip() for line in block[2].splitlines() if line.strip()), "")
        out += [f"### Block {i + 1}: `{first[:70]}`", "", explanations[i] if i < len(explanations) else "(missing)", ""]
    path = os.path.splitext(src)[0] + "-details.md"
    open(path, "w", encoding="utf-8").write("\n".join(out).rstrip() + "\n")
    return path


def md_prose(header, blocks):
    """Every text a reader sees, code left out: title and SEO fields, headings, prose, lists, tables and alt text."""
    fields = header_fields(header)
    texts = [fields.get(k, "") for k in ("Post title", "SEO title", "Meta description", "Featured image alt")]
    for b in blocks:
        if b[0] in ("p", "quote"):
            texts.append(b[1])
        elif b[0] in ("ol", "ul"):
            texts.extend(b[1])
        elif b[0] == "heading":
            texts.append(b[2])
        elif b[0] == "table":
            texts.extend(b[1] + [c for r in b[2] for c in r])
        elif b[0] == "image":
            texts.append(b[1])
    return [prose(t) for t in texts if t]


def version_failures(texts):
    """Bagisto releases written without their v prefix: the site writes Bagisto v2.5.1 and since v2.5.1."""
    failures = []
    for t in texts:
        for m in BARE_VERSION.finditer(t):
            if OTHER_PRODUCT.search(t[:m.start()]):
                continue
            context = t[max(0, m.start() - 40):m.end() + 30].strip()
            failures.append(f'Version "{m.group(1)}" without its v prefix; write v{m.group(1)}: ...{context}...')
    return failures


def hero_failures(header, blocks):
    """The featured image doubles as the post's hero: the first image in the body is its light variant, with its alt."""
    fields = header_fields(header)
    featured = (fields.get("Featured image") or "").split()
    if not featured:
        return ["No Featured image line in the md header; the light featured image is also the post's hero"]
    name = os.path.basename(featured[0])
    images = [b for b in blocks if b[0] == "image"]
    if not images or os.path.basename(images[0][2]) != name:
        return [f"The first image in the post is not the featured image; put ![<featured alt>](featured-images/{name}) after the opening"]
    alt = fields.get("Featured image alt")
    if alt and images[0][1].strip() != alt.strip():
        return ["The hero's alt differs from the Featured image alt; the post and the featured image share one upload and one alt"]
    return []


def md_texts(blocks):
    """Paragraphs, quotes and list items: the units the 150-character limit applies to."""
    texts = []
    for b in blocks:
        if b[0] in ("p", "quote"):
            texts.append(plain(b[1]))
        elif b[0] in ("ol", "ul"):
            texts.extend(plain(x) for x in b[1])
    return texts


def md_links(blocks):
    texts = []
    for b in blocks:
        if b[0] in ("p", "quote"):
            texts.append(b[1])
        elif b[0] in ("ol", "ul"):
            texts.extend(b[1])
        elif b[0] == "heading":
            texts.append(b[2])
        elif b[0] == "table":
            texts.extend(b[1] + [c for r in b[2] for c in r])
    return [m.group(2) for t in texts for m in LINK.finditer(t)]


def html_texts(content):
    """Paragraph units of classic-editor HTML: <p>, <li>, and bare text between blank lines or block tags.

    WordPress shortcodes such as [video] are not text and are dropped first.
    """
    units = []

    def take(m):
        units.append(m.group(1))
        return "\n\n"

    s = re.sub(r"\[(\w+)\b[^\]]*\](?:.*?\[/\1\])?", "\n\n", content, flags=re.S)
    s = re.sub(r"<(pre|table|figure|h[1-6])\b.*?</\1>", "\n\n", s, flags=re.S | re.I)
    s = re.sub(r"<li\b[^>]*>(.*?)</li>", take, s, flags=re.S | re.I)
    s = re.sub(r"<p\b[^>]*>(.*?)</p>", take, s, flags=re.S | re.I)
    s = re.sub(r"<img\b[^>]*>|</?(ul|ol|div|blockquote|hr)\b[^>]*>", "\n\n", s, flags=re.I)
    units.extend(chunk.strip() for chunk in re.split(r"\n\s*\n", s))
    cleaned = (re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", u))).strip() for u in units)
    return [t for t in cleaned if t]


def html_links(content):
    return re.findall(r"<a\b[^>]*\bhref=[\"']([^\"']+)[\"']", content, flags=re.I)


def internal_links(links):
    """Distinct links to bagisto.com itself; docs., devdocs., demo. and other subdomains do not count."""
    return sorted({u.rstrip("/") for u in links if (urlparse(u).hostname or "").lower() in INTERNAL_HOSTS})


def sentences(texts):
    return [s for t in texts for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\"“(])", t) if len(s.split()) > 1]


def passive_failures(texts):
    """Sentences built on "be" or "get" plus a past participle, past Yoast's 10% readability limit."""
    found = sentences(texts)
    passive = [s for s in found if PASSIVE.search(s)]
    if not found or 100 * len(passive) / len(found) <= PASSIVE_LIMIT:
        return []
    share = 100 * len(passive) / len(found)
    return [f"Passive voice in {len(passive)} of {len(found)} sentences ({share:.0f}%, limit {PASSIVE_LIMIT}%); make these active:"] + [
        f"    passive: {s[:110]}" for s in passive
    ]


def validate(texts, links):
    failures = [
        f"Paragraph of {len(t)} characters (limit {PARAGRAPH_LIMIT}): {t[:80]}..."
        for t in texts if len(t) > PARAGRAPH_LIMIT
    ]
    internal = internal_links(links)
    if len(internal) < INTERNAL_LINKS_MIN:
        failures.append(
            f"{len(internal)} internal link(s) to bagisto.com; at least {INTERNAL_LINKS_MIN} distinct pages needed"
            " (subdomains such as docs.bagisto.com do not count)"
        )
    failures += passive_failures(texts)
    return failures, internal


def code_language(fence):
    """The highlighter class for a code fence's language: lang:php, lang:sh, or lang:default."""
    return "lang:" + CODE_LANGUAGES.get((fence or "").strip().lower(), "default")


def code_width_failures(codes):
    """Code lines over CODE_LINE_LIMIT characters, which scroll sideways in the site's code box."""
    failures = []
    for i, code in enumerate(codes, 1):
        for n, line in enumerate(code.splitlines(), 1):
            width = len(line.rstrip())
            if width > CODE_LINE_LIMIT:
                failures.append(
                    f"Code block {i}, line {n}: {width} characters (limit {CODE_LINE_LIMIT}); wrap it, with a chained"
                    f" call or an operator leading the next line: {line.strip()[:60]}"
                )
    return failures


def words(text):
    """Lowercased words as Yoast splits them: on anything but letters and digits, so buy_now is two words."""
    return re.findall(r"[a-z0-9]+", text.lower())


def keyphrase_check(keyphrase, text, subheadings):
    """Yoast's keyphrase density and keyphrase-in-subheading checks, with a one-line summary of both."""
    phrase = words(keyphrase or "")
    if not phrase:
        return [], "Keyphrase: none in the md header, so density and subheadings were not checked."

    def occurrences(t):
        tokens = words(t)
        return sum(1 for i in range(len(tokens) - len(phrase) + 1) if tokens[i:i + len(phrase)] == phrase)

    total = len(words(text))
    count = occurrences(text)
    most = math.floor(total * DENSITY_MAX / 100)
    least = max(1, math.ceil(total * DENSITY_MIN / 100))
    failures = []
    if count > most:
        failures.append(
            f'Keyphrase "{keyphrase}" appears {count} times in {total} words; Yoast allows at most {most} ({DENSITY_MAX:g}%).'
            " Call repeated things by another name, as \"the separate cart\" for \"the Buy Now cart\""
        )
    elif count < least:
        failures.append(f'Keyphrase "{keyphrase}" appears {count} times in {total} words; Yoast wants at least {least}')

    hits = sum(1 for h in subheadings if occurrences(h))
    share = 100 * hits / len(subheadings) if subheadings else 0
    if len(subheadings) >= 2 and not SUBHEADING_SHARE_MIN <= share <= SUBHEADING_SHARE_MAX:
        failures.append(
            f"{hits} of {len(subheadings)} H2/H3 subheadings ({share:.0f}%) carry the keyphrase;"
            f" Yoast wants {SUBHEADING_SHARE_MIN}-{SUBHEADING_SHARE_MAX}%"
        )

    density = 100 * count / total if total else 0
    summary = (
        f'Keyphrase "{keyphrase}": {count} uses in {total} words ({density:.1f}%, Yoast max {most}),'
        f" in {hits} of {len(subheadings)} subheadings ({share:.0f}%)."
    )
    return failures, summary


def md_keyphrase_text(blocks):
    """The text Yoast reads once the post is pasted: headings below the title, prose, tables and code."""
    parts = []
    for b in blocks:
        if b[0] == "heading" and b[1] > 1:
            parts.append(plain(b[2]))
        elif b[0] in ("p", "quote"):
            parts.append(plain(b[1]))
        elif b[0] in ("ol", "ul"):
            parts.extend(plain(x) for x in b[1])
        elif b[0] == "table":
            parts.extend(plain(c) for c in b[1] + [c for r in b[2] for c in r])
        elif b[0] == "code":
            parts.append(b[2])
    return "\n".join(parts)


def md_subheadings(blocks):
    return [plain(b[2]) for b in blocks if b[0] == "heading" and b[1] in (2, 3)]


def md_checks(header, blocks):
    """Every publishing check on a post's md: paragraphs, links, voice, explanations, code, versions, hero, keyphrase."""
    failures, internal = validate(md_texts(blocks), md_links(blocks))
    failures += validate_explanations(blocks, code_explanations(header))
    failures += code_width_failures([b[2] for b in blocks if b[0] == "code"])
    failures += version_failures(md_prose(header, blocks))
    failures += hero_failures(header, blocks)
    keyphrase_failures, summary = keyphrase_check(
        header_fields(header).get("Focus keyphrase"), md_keyphrase_text(blocks), md_subheadings(blocks)
    )
    return failures + keyphrase_failures, internal, summary


def html_keyphrase_text(content):
    s = re.sub(r"<img\b[^>]*>", " ", content, flags=re.I)
    s = re.sub(r"<h1\b.*?</h1>", " ", s, flags=re.S | re.I)
    return html.unescape(re.sub(r"<[^>]+>", " ", s))


def html_subheadings(content):
    found = re.findall(r"<h[23]\b[^>]*>(.*?)</h[23]>", content, flags=re.S | re.I)
    return [html.unescape(re.sub(r"<[^>]+>", "", h)).strip() for h in found]


def html_codes(content):
    return [html.unescape(c) for c in re.findall(r"<pre\b[^>]*>(.*?)</pre>", content, flags=re.S | re.I)]


def html_image_failures(content):
    """Images go in centred and without a caption: <figure><img class="aligncenter" ...></figure>."""
    failures = []
    if re.search(r"<figcaption|\[caption", content, flags=re.I):
        failures.append("An image carries a caption; images go in centred, with no caption")
    off = [i for i in re.findall(r"<img\b[^>]*>", content, flags=re.I) if not re.search(r"class=[\"'][^\"']*\baligncenter\b", i)]
    if off:
        failures.append(f"{len(off)} image(s) without class=\"aligncenter\"; every image is centred")
    return failures


def html_markup_failures(content):
    """Inline code goes in bold and italic, and Explain Code entries go in the site's plugin, not the content."""
    failures = []
    outside_pre = re.sub(r"<pre\b.*?</pre>", " ", content, flags=re.S | re.I)
    if n := len(re.findall(r"<code\b", outside_pre, flags=re.I)):
        failures.append(f"{n} inline <code> element(s); inline code goes in bold and italic, <em><strong>...</strong></em>")
    if n := len(re.findall(r"<div\b[^>]*\bclass=[\"'][^\"']*\bexplain\b", content, flags=re.I)):
        failures.append(f"{n} Explain Code box(es) in the content; explanations go in the site's plugin, from the details file")
    return failures


def html_prose(content):
    """Text runs of classic-editor HTML with code left out: <pre>, <code> and bold-italic inline code."""
    s = re.sub(r"<pre\b.*?</pre>|<code\b.*?</code>|<em><strong>.*?</strong></em>", " ", content, flags=re.S | re.I)
    s = re.sub(
        r"<[^>]+>",
        lambda m: "\n" if re.match(r"</?(?:h\d|p|li|td|th|tr|div|figure|ul|ol|table|blockquote|br)\b", m.group(0), re.I) else "",
        s,
    )
    return [t for t in (re.sub(r"\s+", " ", html.unescape(u)).strip() for u in s.split("\n")) if t]


def report(failures, internal, summary=None):
    print(f"\nInternal bagisto.com links ({len(internal)}): " + (", ".join(internal) or "none"))
    if summary:
        print(summary)
    if failures:
        print(f"{len(failures)} publishing check(s) failed:")
        for f in failures:
            print("  - " + f)
    else:
        print("All publishing checks passed.")
    return not failures
