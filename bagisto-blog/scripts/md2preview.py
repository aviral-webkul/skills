# Usage: python3 md2preview.py [post.md] [out.html]
# Renders the post to one self-contained HTML page (images inlined as data URIs) for the
# user to open in a browser. A local file only: never publish it as a Claude artifact.
# Run from the post folder; with no argument it picks the *-bagisto.md there.
# Default output: <post>.html next to the md, plus <post>-details.md with the SEO fields and code
# explanations. Reports the publishing checks without blocking. Each code block shows its explanation
# under it, as the site's Explain Code plugin does; the WordPress HTML carries no explanation boxes.
import base64
import html
import mimetypes
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blogmd import (  # noqa: E402
    code_explanations, find_post_md, inline, md_checks, parse, read_post, report, write_details,
)

SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else find_post_md("md2preview.py"))
BASE = os.path.dirname(SRC)
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(SRC)[0] + ".html"

header, body = read_post(SRC)
blocks = parse(body)
explanations = code_explanations(header)
code_index = []
title = next((b[2] for b in blocks if b[0] == "heading" and b[1] == 1), os.path.basename(SRC))


def img_tag(alt, path):
    full = os.path.join(BASE, path)
    if not os.path.exists(full):
        return f'<figure class="missing"><div class="ph">{html.escape(path)}: pending capture</div></figure>'
    mime = mimetypes.guess_type(full)[0] or "image/png"
    data = base64.b64encode(open(full, "rb").read()).decode()
    return f'<figure><img class="aligncenter" src="data:{mime};base64,{data}" alt="{html.escape(alt)}"></figure>'


def render(b):
    kind = b[0]
    if kind == "code":
        code_index.append(1)
        n = len(code_index) - 1
        text = explanations[n] if n < len(explanations) else "Missing: add this block's line under Code explanations in the header."
        return f'<pre><code>{html.escape(b[2])}</code></pre><div class="explain"><b>Explain Code</b> {html.escape(text)}</div>'
    if kind == "heading":
        return f"<h{b[1]}>{inline(b[2], heading=True)}</h{b[1]}>"
    if kind == "image":
        return img_tag(b[1], b[2])
    if kind == "table":
        thead = "".join(f"<th>{inline(c)}</th>" for c in b[1])
        tbody = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in b[2])
        return f'<div class="tw"><table><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table></div>'
    if kind in ("ol", "ul"):
        return f"<{kind}>" + "".join(f"<li>{inline(x)}</li>" for x in b[1]) + f"</{kind}>"
    if kind == "quote":
        return f"<blockquote><p>{inline(b[1])}</p></blockquote>"
    return f"<p>{inline(b[1])}</p>"


page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} (Blog Draft)</title>
<style>
  body {{ font-family: -apple-system, 'Segoe UI', sans-serif; line-height: 1.7; color: #1e293b; background: #fff; max-width: 860px; margin: 0 auto; padding: 40px 24px 80px; }}
  h1 {{ font-size: 2.1rem; line-height: 1.2; letter-spacing: -.02em; }}
  h2 {{ margin-top: 2.4em; font-size: 1.5rem; letter-spacing: -.01em; border-bottom: 1px solid #e2e8f0; padding-bottom: .3em; }}
  h3 {{ margin-top: 1.8em; }}
  a {{ color: #0041ff; }}
  code {{ background: #f1f5f9; padding: .15em .4em; border-radius: 4px; font-size: .9em; }}
  pre {{ background: #0f172a; color: #e2e8f0; padding: 18px 20px; border-radius: 10px; overflow-x: auto; }}
  pre code {{ background: none; padding: 0; color: inherit; }}
  pre:has(+ .explain) {{ margin-bottom: 0; border-radius: 10px 10px 0 0; }}
  .explain {{ margin-bottom: 1.2em; padding: 12px 20px; border-radius: 0 0 10px 10px; background: #181d22; color: #e2e8f0; font-size: .92rem; }}
  .explain b {{ display: inline-block; margin-right: 10px; padding: 2px 10px; border-radius: 6px; background: #1f2934; color: #fff; font-size: .8rem; }}
  blockquote {{ margin: 1.5em 0; padding: .2em 1.2em; border-left: 4px solid #0041ff; color: #334155; }}
  figure {{ margin: 2em 0; text-align: center; }}
  figure img {{ display: block; margin: 0 auto; max-width: 100%; border-radius: 10px; box-shadow: 0 8px 30px rgba(15,23,42,.12); }}
  .missing .ph {{ border: 2px dashed #cbd5e1; border-radius: 10px; padding: 48px 20px; text-align: center; color: #94a3b8; background: #f8fafc; }}
  .tw {{ overflow-x: auto; }}
  table {{ border-collapse: collapse; width: 100%; }}
  th, td {{ border: 1px solid #e2e8f0; padding: 9px 13px; text-align: left; font-size: .93rem; }}
  th {{ background: #f8fafc; }}
  @media (max-width: 600px) {{ body {{ padding: 24px 16px 60px; }} }}
</style>
</head>
<body>
{chr(10).join(render(b) for b in blocks)}
</body>
</html>
"""

open(OUT, "w", encoding="utf-8").write(page)
print(OUT, len(page) // 1024, "KB")
print(write_details(SRC, header, blocks))
failures, internal, summary = md_checks(header, blocks)
report(failures, internal, summary)
