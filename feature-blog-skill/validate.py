# Usage: python3 validate.py [<slug>.html]
# The publishing gate. Checks the article in <slug>.html against the SEO fields and Code part
# explanations in <slug>.md beside it, before the HTML is pasted into WordPress:
#   - every paragraph and list item is at most 160 characters; passive voice in at most 10% of sentences;
#   - at least three distinct bagisto.com pages (devdocs. and other subdomains count) and two outbound links;
#   - the house structure: intro with the bold keyphrase, hero image, 4-6 H2s, "Go Ahead with Bagisto"
#     and the "Get started today:" line;
#   - the keyphrase in two H2s, every image alt, one code comment, and a 0.8-1.5% density;
#   - 3-5 code blocks of 2-8 lines with no plumbing, each one <pre class="lang:default decode:true">;
#   - the paste hygiene: <p class="">, target="_blank" rel="noopener", no inline <code>, uploaded image URLs;
#   - the md: keyphrase, slug, SEO title, meta description, featured alt, and one Code part entry per
#     code block, byte-identical, with its Explain Code line.
# With no argument it checks the one <slug>.html in the current folder. Exits 1 when a check fails.
# It prints the five handover details on success.
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blogmd import check, find_post, report  # noqa: E402

page, md = find_post("validate.py")
print("Checking", os.path.abspath(page), "with", os.path.basename(md))

failures, internal, title, fields, entries = check(page, md)
ok = report(failures, internal)

print("\nFocus keyphrase: " + fields.get("Focus keyphrase", "(missing)"))
print("SEO title: " + fields.get("SEO title", "(missing)"))
print("Slug: " + fields.get("Slug", "(missing)"))
print("Meta description: " + fields.get("Meta description", "(missing)"))
print("Code blocks explanation:")
for n, (_, explain) in enumerate(entries, 1):
    print(f"{n}. {explain or '(missing)'}")

sys.exit(0 if ok else 1)
