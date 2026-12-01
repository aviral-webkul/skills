# The publishing checks behind validate.py. A post is two files named after its slug:
#   <slug>.html  the article, the WordPress post body pasted into the editor's Text tab;
#   <slug>.md    the post title, the SEO fields table, and the Code part explanations
#                (one entry per <pre> code block, each with its Explain Code line).
import glob
import html
import os
import re
import sys
from urllib.parse import urlparse

PARAGRAPH_LIMIT = 160

EXPLAIN_LIMIT = 150

INTERNAL_LINKS_MIN = 3

OUTBOUND_LINKS_MIN = 2

PASSIVE_LIMIT = 10

PROSE_WORDS_MIN = 300

DENSITY_RANGE = (0.8, 1.5)

CODE_BLOCKS_RANGE = (3, 5)

CODE_LINES_RANGE = (2, 8)

CONTENT_H2_RANGE = (4, 6)

META_RANGE = (120, 140)

SEO_TITLE_RANGE = (40, 60)

CLOSING_H2 = "Go Ahead with Bagisto"

PRE_OPEN = '<pre class="lang:default decode:true">'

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

PLUMBING = re.compile(r"\bclass\s+\w|\b(public|protected|private) function\b|\bextends\b|return view")


def find_post(script):
    """The <slug>.html and <slug>.md pair in the current folder, or the html passed as the first argument."""
    if len(sys.argv) > 1:
        page = sys.argv[1]
    else:
        pages = [f for f in sorted(glob.glob("*.html")) if not f.endswith("-preview.html")]
        if len(pages) != 1:
            sys.exit(f"Expected one <slug>.html here, found {len(pages)}. Pass it: {script} <slug>.html")
        page = pages[0]
    md = os.path.splitext(page)[0] + ".md"
    if not os.path.exists(md):
        sys.exit(f"No {md} beside {page}; it holds the SEO fields and the Code part explanations.")
    return page, md


def text(fragment):
    """The visible text of an HTML fragment."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", fragment))).strip()


def words(s):
    return re.findall(r"[A-Za-z0-9%'\-]+", s)


# ---------------------------------------------------------------- the md: SEO fields and Code part explanations

def read_md(path):
    """Returns (post title, SEO fields, code part entries as (snippet, explain line))."""
    s = open(path, encoding="utf-8").read()
    title = (re.search(r"^# (.+)$", s, flags=re.M) or [None, ""])[1].strip()
    fields = {
        m.group(1).strip(): m.group(2).strip().strip("`")
        for m in re.finditer(r"^\|\s*\*\*([^*]+)\*\*\s*\|\s*(.+?)\s*\|\s*$", s, flags=re.M)
    }
    parts = s.split("## Code part explanations", 1)[1] if "## Code part explanations" in s else ""
    entries = []
    for chunk in re.split(r"(?m)^### \d+\.", parts)[1:]:
        snippet = re.search(r"```\w*\n(.*?)\n```", chunk, flags=re.S)
        explain = re.search(r"^\*\*Explain Code:\*\*\s*(.+)$", chunk, flags=re.M)
        entries.append((snippet.group(1) if snippet else None, explain.group(1).strip() if explain else None))
    return title, fields, entries, bool(parts)


def md_failures(title, fields, entries, has_parts, codes):
    failures = []
    kp = fields.get("Focus keyphrase", "")
    if not kp:
        return ["Focus keyphrase missing from the SEO fields table"]
    k = kp.lower()
    if len(kp.split()) > 4:
        failures.append(f"Focus keyphrase has {len(kp.split())} words; keep it to four or fewer")
    if k not in title.lower():
        failures.append("The post title (the md's # line) must carry the keyphrase")
    slug = fields.get("Slug", "")
    if slug != re.sub(r"[^a-z0-9]+", "-", k).strip("-"):
        failures.append(f"Slug '{slug}' must be the keyphrase lowercased and hyphenated")
    seo = fields.get("SEO title", "")
    if not seo.lower().startswith(k) or not SEO_TITLE_RANGE[0] <= len(seo) <= SEO_TITLE_RANGE[1]:
        failures.append(f"SEO title must begin with the keyphrase and be {SEO_TITLE_RANGE[0]}-{SEO_TITLE_RANGE[1]} characters (now {len(seo)})")
    meta = fields.get("Meta description", "")
    if not META_RANGE[0] <= len(meta) <= META_RANGE[1] or k not in meta.lower()[:60]:
        failures.append(
            f"Meta description must be {META_RANGE[0]}-{META_RANGE[1]} characters with the keyphrase in its first words"
            f" (now {len(meta)}); Yoast adds the post date in front, about 15 characters, and warns past 156"
        )
    if k not in fields.get("Featured image alt", "").lower():
        failures.append("Featured image alt must carry the keyphrase")

    if not has_parts:
        return failures + ["No '## Code part explanations' section in the md"]
    if len(entries) != len(codes):
        failures.append(f"Code part explanations has {len(entries)} entries; the HTML has {len(codes)} code block(s), one entry each, in order")
    for n, (snippet, explain) in enumerate(entries, 1):
        if n <= len(codes) and snippet != codes[n - 1]:
            failures.append(f"Code part {n}: the snippet is not byte-identical to code block {n} in the HTML")
        if not explain:
            failures.append(f"Code part {n}: no '**Explain Code:**' line")
        elif len(explain) > EXPLAIN_LIMIT:
            failures.append(f"Code part {n}: Explain Code line of {len(explain)} characters (limit {EXPLAIN_LIMIT})")
    return failures


# ---------------------------------------------------------------- the HTML: the article

def html_blocks(content):
    """Top-level elements in order: (tag, raw fragment)."""
    pattern = re.compile(
        r"<(p|h2|h3|ul|ol|pre|table|blockquote)\b[^>]*>.*?</\1>|<img\b[^>]*/?>",
        flags=re.S | re.I,
    )
    out = []
    for m in pattern.finditer(content):
        frag = m.group(0)
        tag = (m.group(1) or "img").lower()
        out.append((tag, frag))
    return out


def code_blocks(content):
    return [html.unescape(m) for m in re.findall(r"<pre\b[^>]*>(.*?)</pre>", content, flags=re.S | re.I)]


def html_texts(content):
    """Paragraph units: <p> and <li>, outside code blocks."""
    s = re.sub(r"<(pre|style)\b.*?</\1>", "", content, flags=re.S | re.I)
    units = re.findall(r"<p\b[^>]*>(.*?)</p>", s, flags=re.S | re.I) + re.findall(r"<li\b[^>]*>(.*?)</li>", s, flags=re.S | re.I)
    return [t for t in (text(u) for u in units) if t]


def html_links(content):
    return re.findall(r"<a\b[^>]*\bhref=[\"']([^\"']+)[\"']", content, flags=re.I)


def is_internal(url):
    host = (urlparse(url).hostname or "").lower()
    return host == "bagisto.com" or host.endswith(".bagisto.com")


def internal_links(links):
    """Distinct links to bagisto.com and its subdomains (devdocs., docs., forums.)."""
    return sorted({u.rstrip("/") for u in links if is_internal(u)})


def outbound_links(links):
    return sorted({u.rstrip("/") for u in links if urlparse(u).scheme in ("http", "https") and not is_internal(u)})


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


def hygiene_failures(content):
    """What the editor's Text tab expects."""
    failures = []
    if re.search(r"<p>|<p\s+(?!class=\"\")", content):
        failures.append('Every paragraph must open as <p class="">')
    bare = [a for a in re.findall(r"<a\b[^>]*>", content, flags=re.I) if 'target="_blank"' not in a or 'rel="noopener"' not in a]
    if bare:
        failures.append(f'{len(bare)} link(s) without target="_blank" rel="noopener"')
    if re.search(r"<code\b", re.sub(r"<pre\b.*?</pre>", "", content, flags=re.S | re.I), flags=re.I):
        failures.append("Inline <code> outside a code block; write inline code as <em><strong><small>...</small></strong></em>")
    if re.search(r"<pre(?![^>]*class=\"lang:default decode:true\")[^>]*>|<pre[^>]*>\s*<code", content, flags=re.I):
        failures.append(f"Code blocks must be {PRE_OPEN} with no <code> inside")
    pre = " ".join(re.findall(r"<pre\b.*?</pre>", content, flags=re.S | re.I))
    if re.search(r"→|➜|-&amp;gt;", pre):
        failures.append("Arrow glyphs or double-escaped -&amp;gt; inside a code block; write -&gt; so it shows as ->")
    if re.search(r"data-pm-slice|animation:|id=\"object-object\"|text-ui-|wk-highlight-error|<!--more-->", content):
        failures.append("Leftovers from another editor (data-pm-slice, animation, Tailwind classes, wk-highlight-error, <!--more-->)")
    if re.search(r"<h1\b", content, flags=re.I):
        failures.append("No <h1> in the post body; the title goes in the WordPress title field")
    if "wp-image-<ID>" in content:
        failures.append("Use wp-image-ID as the placeholder, not wp-image-<ID>")
    if re.search(r"src=[\"']data:", content):
        failures.append("Image(s) inlined as data: URIs; upload them to the Media Library and use their URLs")
    if re.search(r"src=[\"'](?!https?://)", content):
        failures.append("Image(s) with a local src; upload them to the Media Library and use their URLs")
    return failures


def structure_failures(content, kp):
    """The house structure, the keyphrase placement and the code rules, checked on the HTML."""
    failures = []
    k = kp.lower()
    blocks = html_blocks(content)

    if not blocks or blocks[0][0] != "p" or not re.search(rf"<strong>\s*{re.escape(kp)}\s*</strong>", blocks[0][1], flags=re.I):
        failures.append("The first paragraph must carry the exact keyphrase in <strong>")
    if len(blocks) < 2 or blocks[1][0] != "img":
        failures.append("The hero image must come straight after the intro paragraph")

    h2 = [text(f) for t, f in blocks if t == "h2"]
    if not CONTENT_H2_RANGE[0] <= len(h2) <= CONTENT_H2_RANGE[1]:
        failures.append(f"{len(h2)} H2s; use {CONTENT_H2_RANGE[0]}-{CONTENT_H2_RANGE[1]}")
    for h in h2:
        if h.lower() in ("overview", "final thought") or not 3 <= len(h.split()) <= 5:
            failures.append(f"H2 '{h}': Title Case, three to five words, never 'Overview' or 'Final Thought'")
    if sum(k in h.lower() for h in h2) < 2:
        failures.append("At least two H2s must carry the keyphrase")
    if not h2 or h2[-1] != CLOSING_H2:
        failures.append(f"The last H2 must be '{CLOSING_H2}'")

    paragraphs = [f for t, f in blocks if t == "p"]
    if not paragraphs or not text(paragraphs[-1]).startswith("Get started today:") or "<a " not in paragraphs[-1]:
        failures.append("The post must end with a '<strong>Get started today:</strong>' paragraph that links to devdocs or the user guide")

    for alt in re.findall(r"<img\b[^>]*\balt=\"([^\"]*)\"", content, flags=re.I):
        if k not in alt.lower():
            failures.append(f"Image alt must carry the keyphrase: {alt[:70]}")

    codes = code_blocks(content)
    if not CODE_BLOCKS_RANGE[0] <= len(codes) <= CODE_BLOCKS_RANGE[1]:
        failures.append(f"{len(codes)} code block(s); use {CODE_BLOCKS_RANGE[0]}-{CODE_BLOCKS_RANGE[1]}")
    for n, code in enumerate(codes, 1):
        lines = [line for line in code.split("\n") if line.strip()]
        if not CODE_LINES_RANGE[0] <= len(lines) <= CODE_LINES_RANGE[1]:
            failures.append(f"Code block {n} has {len(lines)} lines; keep each to {CODE_LINES_RANGE[0]}-{CODE_LINES_RANGE[1]}")
        if PLUMBING.search(re.sub(r"(//|#)[^\n]*", "", code)):
            failures.append(f"Code block {n} shows plumbing (a class, function signature, extends or return view)")
    if not any(k in c.lower() for code in codes for c in re.findall(r"(?://|#)([^\n]*)", code)):
        failures.append("The keyphrase must appear once in a // or # comment inside a code block")

    body = re.sub(r"<(pre|style)\b.*?</\1>", "", content, flags=re.S | re.I)
    prose_words = len(words(text(body)))
    if prose_words < PROSE_WORDS_MIN:
        failures.append(f"{prose_words} prose words; at least {PROSE_WORDS_MIN} needed")
    alts = " ".join(re.findall(r"\balt=\"([^\"]*)\"", content))
    everything = text(body) + " " + " ".join(codes) + " " + alts
    density = 100 * everything.lower().count(k) / max(1, len(words(everything)))
    if not DENSITY_RANGE[0] <= density <= DENSITY_RANGE[1]:
        failures.append(f"Keyphrase density {density:.2f}%; aim for {DENSITY_RANGE[0]}-{DENSITY_RANGE[1]}%")
    print(f"Keyphrase density {density:.2f}%, {prose_words} prose words, {len(codes)} code blocks")
    return failures


def check(page, md):
    content = open(page, encoding="utf-8").read()
    title, fields, entries, has_parts = read_md(md)
    texts, links = html_texts(content), html_links(content)
    failures = [f"Paragraph of {len(t)} characters (limit {PARAGRAPH_LIMIT}): {t[:80]}..." for t in texts if len(t) > PARAGRAPH_LIMIT]
    internal = internal_links(links)
    if len(internal) < INTERNAL_LINKS_MIN:
        failures.append(f"{len(internal)} internal link(s); at least {INTERNAL_LINKS_MIN} distinct bagisto.com pages needed (devdocs counts)")
    if len(outbound_links(links)) < OUTBOUND_LINKS_MIN:
        failures.append(f"Fewer than {OUTBOUND_LINKS_MIN} outbound links to authoritative docs")
    failures += passive_failures(texts)
    failures += hygiene_failures(content)
    failures += structure_failures(content, fields.get("Focus keyphrase", ""))
    failures += md_failures(title, fields, entries, has_parts, code_blocks(content))
    return failures, internal, title, fields, entries


def report(failures, internal):
    print(f"\nInternal links ({len(internal)}): " + (", ".join(internal) or "none"))
    if failures:
        print(f"{len(failures)} publishing check(s) failed:")
        for f in failures:
            print("  - " + f)
    else:
        print("All publishing checks passed.")
    return not failures
