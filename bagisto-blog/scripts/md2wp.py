# Usage: python3 md2wp.py [post.md] [out.html] [--force]
# Renders the post as classic-editor HTML for bagisto.com, the format its posts are stored in,
# for the user to paste into the editor's Text tab. The H1 is left out, because the title goes
# in the title field. Run from the post folder; with no argument it picks the *-bagisto.md there.
# Default output: <post>-wordpress.html next to the md.
#
# Writes nothing while a publishing check fails (see validate.py), and never overwrites an
# existing output, which may carry hand edits, unless --force is given.
#
# The format matches what the user pastes (see references/wordpress-html.md): bare paragraphs split by
# blank lines, block elements on their own lines, every image centred in a <figure> with no caption,
# tables in <div class="tw">, inline code in bold and italic (<em><strong>), and each code block as
# <pre class="lang:php decode:true"> (language from the fence). Code explanations stay out of the
# content: the user enters them in the site's Explain Code plugin from the details file.
#
# Images: once the user has uploaded them and shared their Media Library URLs, list the URLs in
# media-urls.json beside the md, e.g. {"omnibus-product-page-bagisto.png": "https://bagisto.com/wp-content/uploads/..."}.
# An image without a URL stays as {{IMG:<file>}} and is reported. Data URIs are refused.
# It also prints the header's Code explanations and rewrites <post>-details.md with the SEO fields
# and those explanations.
import html
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blogmd import (  # noqa: E402
    code_explanations, code_language, find_post_md, header_fields, inline, md_checks, parse, read_post, report,
    write_details,
)

FORCE = "--force" in sys.argv
ARGS = [a for a in sys.argv[1:] if a != "--force"]

SRC = os.path.abspath(ARGS[0] if ARGS else find_post_md("md2wp.py"))
BASE = os.path.dirname(SRC)
OUT = ARGS[1] if len(ARGS) > 1 else os.path.splitext(SRC)[0] + "-wordpress.html"
URLS = os.path.join(BASE, "media-urls.json")

header, body = read_post(SRC)
blocks = parse(body)
urls = json.load(open(URLS, encoding="utf-8")) if os.path.exists(URLS) else {}

explanations = code_explanations(header)
failures, internal, summary = md_checks(header, blocks)

if not report(failures, internal, summary):
    sys.exit("\nNothing written. Fix the md and run again.")

if any(str(u).startswith("data:") for u in urls.values()):
    sys.exit("media-urls.json holds a data: URI. Upload the image to the Media Library and use its URL.")

if os.path.exists(OUT) and not FORCE:
    sys.exit(f"\n{OUT} already exists and may hold hand edits. Bring them into the md, then rerun with --force.")

missing = []


def image(alt, path):
    """Centred and without a caption, the way the user places every image."""
    name = os.path.basename(path)
    src = urls.get(name)
    if not src:
        missing.append(name)
        src = "{{IMG:" + name + "}}"
    return f'<figure><img class="aligncenter" src="{html.escape(src)}" alt="{html.escape(alt)}" /></figure>'


def table(head, rows):
    out = ['<div class="tw">', "<table>", "<thead>", "<tr>"] + [f"<th>{inline(c)}</th>" for c in head]
    out += ["</tr>", "</thead>", "<tbody>"]
    for r in rows:
        out += ["<tr>"] + [f"<td>{inline(c)}</td>" for c in r] + ["</tr>"]
    return "\n".join(out + ["</tbody>", "</table>", "</div>"])


def code(fence, text):
    """The highlighted block alone; its explanation goes in the site's Explain Code plugin."""
    return f'<pre class="{code_language(fence)} decode:true">{html.escape(text, quote=False)}</pre>'


def render(b):
    kind = b[0]
    if kind == "heading":
        return None if b[1] == 1 else f"<h{b[1]}>{inline(b[2], heading=True)}</h{b[1]}>"
    if kind == "code":
        return code(b[1], b[2])
    if kind == "image":
        return image(b[1], b[2])
    if kind == "table":
        return table(b[1], b[2])
    if kind in ("ol", "ul"):
        return f"<{kind}>\n" + "\n".join(f"<li>{inline(x)}</li>" for x in b[1]) + f"\n</{kind}>"
    if kind == "quote":
        return f"<blockquote>{inline(b[1])}</blockquote>"
    return inline(b[1])


def join(rendered):
    """A blank line between two paragraphs, a single line break around block elements, as the editor shows them."""
    out = []
    for kind, text in rendered:
        if out:
            out.append("\n\n" if kind == "p" and out[-1][0] == "p" else "\n")
        out.append((kind, text))
    return "".join(x if isinstance(x, str) else x[1] for x in out)


content = join([(b[0], r) for b in blocks if (r := render(b))]) + "\n"
open(OUT, "w", encoding="utf-8").write(content)
print("\n" + OUT, len(content) // 1024, "KB")
print(write_details(SRC, header, blocks))

fields = header_fields(header)
print("\nFor the WordPress sidebar and SEO box:")
for key in ("Post title", "Slug", "Category", "Tags", "Featured image", "Featured image alt", "Focus keyphrase", "SEO title", "Meta description"):
    value = next((v for k, v in fields.items() if k == key or k.startswith(key + " (")), None)
    print(f"  {key}: {value or '(missing from the md header)'}")

if explanations:
    print("\nExplain Code plugin entries, one per code block in this order:")
    for i, e in enumerate(explanations, 1):
        print(f"  {i}. {e}")

if missing:
    print(f"\n{len(missing)} image(s) still need a Media Library URL in media-urls.json: " + ", ".join(missing))
    print("Run validate.py on the output once they are filled in; it fails while any placeholder remains.")
