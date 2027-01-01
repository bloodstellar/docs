"""Checks the pages of this repository.

usage: python3 tools/check.py            links, characters, and code against the other repositories
       python3 tools/check.py project DIR    compares the files of the first page with those in DIR,
                                             which `contract new` has made

Code below a comment such as `<!-- sdk/examples/counter/main.blood -->` has to be in that file. The
repositories are expected next to this one, or in the folder that REPOS names.
"""

import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPOS = pathlib.Path(os.environ.get("REPOS", ROOT.parent))
OURS = re.compile(r"https://github\.com/bloodstellar/(core|sdk|docs)/(?:blob|tree)/(main|v[\d.]+)/([^#]+)")
CODE = re.compile(r"<!-- (\S+)(?: (\S+))? -->\n```\w*\n(.*?)```", re.S)


def anchors(text):
  titles = re.findall(r"^#+ (.*)$", re.sub(r"```.*?```", "", text, flags=re.S), re.M)
  return {re.sub(r"[^\w\- ]", "", t.lower()).replace(" ", "-") for t in titles}


def links(page, text):
  plain = re.sub(r"```.*?```", "", text, flags=re.S)
  for link in re.findall(r"\]\(([^)\s]+)\)", plain):
    if ours := OURS.match(link):
      repo, _, path = ours.groups()
      target = (ROOT if repo == "docs" else REPOS / repo) / path
      if not target.exists():
        yield f"{link} is not there"
    elif not link.startswith(("http:", "https:")):
      path, _, anchor = link.partition("#")
      target = (page.parent / path).resolve() if path else page
      if not target.exists():
        yield f"{link} is not there"
      elif anchor and anchor not in anchors(target.read_text()):
        yield f"{link} names a part that is not there"


def code(text):
  for place, name, block in CODE.findall(text):
    if place != "project" and block not in (REPOS / place).read_text():
      yield f"code from {place} is not the same there"
    if place == "project" and not name:
      yield "a file of a project has no name"


def check():
  wrong = 0
  pages = sorted(p for p in ROOT.rglob("*.md") if "out" not in p.relative_to(ROOT).parts)
  for page in pages:
    text = page.read_text()
    problems = [*links(page, text), *code(text)]
    problems += [f"line {i}: not ASCII" for i, l in enumerate(text.splitlines(), 1) if not l.isascii()]
    for problem in problems:
      print(f"{page.relative_to(ROOT)}: {problem}")
    wrong += len(problems)
  print(f"{len(pages)} pages, {wrong} problems")
  return wrong > 0


def project(folder):
  files = [(n, b) for p, n, b in CODE.findall((ROOT / "sdk/first-contract.md").read_text()) if p == "project"]
  wrong = [name for name, block in files if (pathlib.Path(folder) / name).read_text() != block]
  for name in wrong:
    print(f"sdk/first-contract.md: {name} is not the same in {folder}")
  print(f"{len(files)} files, {len(wrong)} problems")
  return bool(wrong) or not files


if __name__ == "__main__":
  if sys.argv[1:2] == ["project"]:
    sys.exit(project(sys.argv[2]))
  else:
    sys.exit(check())
