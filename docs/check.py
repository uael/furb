"""docs/check: each link, heading, path, command and setting that a page names stands in the furb of now, and the README says how safe it is.

python3 -B docs/check.py    what is wrong, a line each. It first finds one planted fault of each kind, so silence means something."""
import pathlib, re, subprocess, sys

root = pathlib.Path(__file__).resolve().parents[1]
held = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=root, capture_output=True, text=True, check=True).stdout.split("\n")
here = {root / one for path in held if (root / path).is_file() for one in (pathlib.Path(path), *pathlib.Path(path).parents)}  # what git ignores stands on this machine alone
code = "\n".join((root / path).read_text(errors="ignore") for path in held if re.match(r"(crates|kits)/.*\.(py|rs|toml)$", path) and (root / path).is_file())

def headings(page):
  """The anchors that GitHub gives the headings of a page."""
  seen, found = {}, set()
  for title in re.findall(r"(?m)^#{1,6} +(.*)", re.sub(r"(?ms)^ *(`{3,}|~{3,}).*?^ *\1", "", page.read_text())):
    slug = re.sub(r"[^\w\- ]", "", re.sub(r"<[^>]*>|\]\([^)]*\)", "", title.rstrip(" #")).lower()).replace(" ", "-")
    found.add(f"{slug}-{seen[slug]}" if slug in seen else slug)
    seen[slug] = seen.get(slug, 0) + 1
  return found

def anchored(page, word):
  path, anchor = word.split("#", 1)
  target = page.parent / path if path else page
  return not (target.suffix == ".md" and target.is_file()) or anchor in headings(target)  # a missing file is a fault of its link

KINDS = {  # what a page names, and whether it is there
  "link": (r"(?<!\")\]\((?!https?:|#)([^)#\s]+)|(?:src|srcset)=\"([^\"]+)", lambda page, word: (page.parent / word).resolve() in here),
  "heading": (r"\]\((?!https?:)([^)\s]*#[^)\s]+)", anchored),
  "path": (r"`(?!kits/watch/)((?:crates|kits|check|docs|\.agents|\.github)/[\w./-]+)`", lambda page, word: (root / word).resolve() in here),
  "name": (r"`([\w:]+)(?:\(\))?` (?:in|of) `((?:crates|kits|check|docs|release)/[\w./-]+)`", lambda page, word: (at := root / word.split(" in ")[1]) not in here or at.is_dir() or re.search(rf"\b{re.split('::| ', word.split(' in ')[0])[-1]}\b", at.read_text())),  # a missing file is a fault of its path
  "command": (r"`/([a-z]+)`", lambda page, word: re.search(rf"[\"'/]{word}\b", code)),
  "program": (r"(?:`|\w \| )furb ([a-z]+)\b", lambda page, word: re.search(rf"(?m)^  {word.capitalize()}\b", (root / "crates/furb/src/main.rs").read_text())),
  "setting": (r"`kits\.(\w+\.\w+)`", lambda page, word: word.endswith((".on", ".from", ".shown")) or f"[settings.{word.split('.')[1]}]" in ((root / "kits" / word.split(".")[0] / "kit.toml").read_text() if (root / "kits" / word.split(".")[0] / "kit.toml").exists() else "")),
}

def faults(page, text):
  said = re.sub(r"`[^`\n]+`", lambda one: " " * len(one[0]), text)  # a link in code is an example
  for kind, (names, there) in KINDS.items():
    for found in re.finditer(names, said if kind in ("link", "heading") else text):
      word = " in ".join(filter(None, found.groups()))
      if not there(page, word): yield f"{page.relative_to(root)}:{text.count(chr(10), 0, found.start()) + 1}: no such {kind}: {word}"

if __name__ == "__main__":
  planted = "[x](.git) [y](#nosuchheading) `docs/none.md` `/nosuchword`\n`furb nosuchword` `kits.none.word` `nosuchname` in `docs/start.md`"
  if len(seen := [*faults(root / "README.md", planted)]) != len(KINDS): sys.exit(f"the check is blind: of {len(KINDS)} planted faults it sees {seen}")
  pages = [root / path for path in held if re.search(r"^(README|docs/.*|.*AGENTS|kits/[A-Z]+|\.agents/.*)\.md$", path)]
  bad = [one for page in pages for one in faults(page, page.read_text())]
  readme = (root / "README.md").read_text()
  bad += [f"README.md: it says no more: {word}" for word in ("asks for no approval", "container") if word not in readme]
  print(f"{len(pages)} pages, {len(bad)} faults", *bad, sep="\n")
  sys.exit(bool(bad))
