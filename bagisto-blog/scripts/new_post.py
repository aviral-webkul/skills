# Usage: python3 new_post.py <blog-title>
# Creates the folder a new post lives in, under the current working directory:
#   artifacts/                        created when missing, with a .gitignore holding "*" so git ignores every draft
#   artifacts/blogs/<blog-title>/     with images/, featured-images/ and raw/ inside
# <blog-title> becomes kebab-case ("EU Omnibus Directive" -> eu-omnibus-directive). Run it from the folder the
# session works in, never from inside the skill. It creates only what is missing and never overwrites a file.
import os
import re
import sys

sys.dont_write_bytecode = True

if len(sys.argv) != 2:
    sys.exit("Usage: python3 new_post.py <blog-title>")

TITLE = re.sub(r"[^a-z0-9]+", "-", sys.argv[1].lower()).strip("-")

if not TITLE:
    sys.exit("The blog title needs at least one letter or digit.")

SKILL = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
CWD = os.path.realpath(os.getcwd())
ARTIFACTS = os.path.join(os.getcwd(), "artifacts")
IGNORE = os.path.join(ARTIFACTS, ".gitignore")
POST = os.path.join(ARTIFACTS, "blogs", TITLE)

if CWD == SKILL or CWD.startswith(SKILL + os.sep):
    sys.exit("Run this from the session's working directory, not from inside the skill.")

os.makedirs(ARTIFACTS, exist_ok=True)

if not os.path.exists(IGNORE):
    open(IGNORE, "w", encoding="utf-8").write("*\n")
    print("created", IGNORE)
elif "*" not in [line.strip() for line in open(IGNORE, encoding="utf-8")]:
    print(f"warning: {IGNORE} has no '*' line, so git may pick up the drafts. Add one if they should stay out of git.")

existed = os.path.isdir(POST)

for sub in ("images", "featured-images", "raw"):
    os.makedirs(os.path.join(POST, sub), exist_ok=True)

print(("exists " if existed else "created ") + POST)
