# Usage: python3 validate.py [file]
# The publishing gate. Checks a post's md or its WordPress HTML before it is handed over:
#   - every paragraph and list item is at most 150 characters, spaces included;
#   - at least two distinct internal links point at bagisto.com itself (docs., devdocs.,
#     demo., forums. and other subdomains do not count);
#   - passive voice in at most 10% of sentences;
#   - every code line is at most 60 characters, so the site's code box never scrolls sideways;
#   - the focus keyphrase stays within Yoast's density range (0.5% to 3% of the words, code
#     included, with buy_now counted as "buy now"), and sits in 30% to 75% of the H2 and H3 subheadings;
#   - every Bagisto version carries its v prefix: Bagisto v2.5.1, since v2.5.1;
#   - for the md, one Explain Code sentence per code block in the header, each within 150 characters,
#     and the light featured image as the first image in the post, with the featured alt;
#   - for HTML, no data: image URI, no {{IMG:...}} placeholder, every image centred
#     (class="aligncenter") with no caption, no inline <code> (inline code is <em><strong>), and no
#     Explain Code box. The keyphrase comes from the *-bagisto.md beside it.
# With no argument it checks the *-bagisto-wordpress.html in the current folder, else the md.
# Exits 1 when a check fails. Run it again on any HTML edited by hand before pasting it.
import glob
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blogmd import (  # noqa: E402
    code_width_failures, find_post_md, header_fields, html_codes, html_image_failures, html_keyphrase_text,
    html_links, html_markup_failures, html_prose, html_subheadings, html_texts, keyphrase_check, md_checks, parse,
    read_post, report, validate, version_failures,
)

if len(sys.argv) > 1:
    target = sys.argv[1]
else:
    wp = sorted(glob.glob("*-bagisto-wordpress.html"))
    target = wp[0] if len(wp) == 1 else find_post_md("validate.py")

print("Checking", os.path.abspath(target))

if target.endswith(".md"):
    header, body = read_post(target)
    failures, internal, summary = md_checks(header, parse(body))
else:
    content = open(target, encoding="utf-8").read()
    failures, internal = validate(html_texts(content), html_links(content))
    failures += html_image_failures(content)
    failures += html_markup_failures(content)
    failures += code_width_failures(html_codes(content))
    failures += version_failures(html_prose(content))
    inline_images = len(re.findall(r"src=[\"']data:", content))
    placeholders = len(re.findall(r"\{\{IMG:", content))
    if inline_images:
        failures.append(f"{inline_images} image(s) inlined as data: URIs; upload them to the Media Library and use their URLs")
    if placeholders:
        failures.append(f"{placeholders} {{{{IMG:...}}}} placeholder(s) left; add the Media Library URLs to media-urls.json")
    mds = sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(target)), "*-bagisto.md")))
    keyphrase = header_fields(read_post(mds[0])[0]).get("Focus keyphrase") if len(mds) == 1 else None
    keyphrase_failures, summary = keyphrase_check(keyphrase, html_keyphrase_text(content), html_subheadings(content))
    failures += keyphrase_failures

sys.exit(0 if report(failures, internal, summary) else 1)
