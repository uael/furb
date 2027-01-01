"""docs/check: each link, heading, path, command and setting that a page names stands in the furb of now, what agents work by says a thing once, and the README says how safe it is.

python3 -B docs/check.py    what is wrong, a line each. It first finds one planted fault of each kind, so silence means something."""
import collections, pathlib, re, subprocess, sys

root = pathlib.Path(__file__).resolve().parents[1]
held = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=root, capture_output=True, text=True, check=True).stdout.split("\n")
here = {root / one for path in held if (root / path).is_file() for one in (pathlib.Path(path), *pathlib.Path(path).parents)}  # what git ignores stands on this machine alone
code = "\n".join((root / path).read_text(errors="ignore") for path in held if re.match(r"(crates|kits)/.*\.(py|rs|toml)$", path) and (root / path).is_file())
skills = {path.parent.name for path in here if path.name == "SKILL.md"}
said = {*re.findall(r"[\"'/](\w+)", code), *re.findall(r"\b(\w+)=\"[a-z]+\"", code)}  # once, since a search for each command took 15 s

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
  "link": (r"(?<!\")\]\((?!https?:|#)([^)#\s]+)|(?:src|srcset)=\"(?!https?:)([^\"]+)", lambda page, word: (page.parent / word).resolve() in here),
  "heading": (r"\]\((?!https?:)([^)\s]*#[^)\s]+)", anchored),
  "path": (r"`(?!kits/watch/)((?:crates|kits|check|docs|\.agents|\.github)/[\w./-]+)(?: [^`\n]*)?`", lambda page, word: (root / word).resolve() in here),
  "name": (r"`(?:\w+::)*([A-Z][\w ,]+|\w+)(?:\(\))?` (?:in|of) `((?:crates|kits|check|docs|release)/[\w./-]+)`", lambda page, word: not (at := root / word.rpartition(" in ")[2]).is_file() or re.search(rf"\b{re.escape(word.rpartition(' in ')[0])}(?!\w)", at.read_text())),  # a law too
  "command": (r"`/([a-z]+)`", lambda page, word: word in said or re.search(rf"(?m)^\| \[.*/uael/furb-.*`/{word}`", page.read_text())),  # or one of the kit outside whose row it is
  "program": (r"(?:`|\w \| )furb ([a-z]+)\b", lambda page, word: re.search(rf"(?m)^  {word.capitalize()}\b", (root / "crates/furb/src/main.rs").read_text())),
  "skill": (r"(?:[Ss]kills?|[Ll]oad) `([a-z][a-z-]+)`|(?m:^\| [^|\n]+ \| `([a-z-]+)`[^|\n]* \|$)", lambda page, word: {word, f"role-{word}"} & skills or "/skills/" not in str(page)),  # what this machine alone has stands in a SKILL.local.md
  "setting": (r"`kits\.(\w+\.\w+)`", lambda page, word: word.endswith((".on", ".from", ".shown")) or f"[settings.{word.split('.')[1]}]" in ((root / "kits" / word.split(".")[0] / "kit.toml").read_text() if (root / "kits" / word.split(".")[0] / "kit.toml").exists() else "")),
}

def faults(page, text):
  said = re.sub(r"`[^`\n]+`", lambda one: " " * len(one[0]), text)  # a link in code is an example
  for kind, (names, there) in KINDS.items():
    for found in re.finditer(names, said if kind in ("link", "heading") else text):
      word = " in ".join(filter(None, found.groups()))
      if not there(page, word): yield f"{page.relative_to(root)}:{text.count(chr(10), 0, found.start()) + 1}: no such {kind}: {word}"

def doubles(texts):
  """Two sentences of eleven words and more, code aside, that share half of their rare words and much of the others: one of both goes, or names the other."""
  said, holds = [], collections.defaultdict(list)
  for page, text in texts.items():
    prose = re.sub(r"(?ms)^ *```.*?^ *```|^description:.*?$", lambda one: "\n" * one[0].count("\n"), text)
    for n, line in enumerate(prose.split("\n"), 1):
      for one in re.split(r"(?<=[.!?])\s+|\s\|\s", line):
        said.append((frozenset(re.findall(r"\w+", re.sub(r"`[^`]*`|\(http[^)]*\)", " ", one).lower())), f"{page}:{n}", one.strip()))
  many = collections.Counter(word for one in said for word in one[0])
  for words, place, one in said:
    if len(words) < 11: continue
    rare = frozenset(word for word in words if many[word] <= max(2, len(said) // 104))  # a share, or each cut of the pages makes more words rare
    for theirs, few, where in {two for word in rare for two in holds[word]}:
      if where != place and len(rare & few) >= max(3, len(rare | few) / 2) and len(words & theirs) >= .4 * len(words | theirs): yield f"{place}: {where} says it already: {one[:90]}"
    for word in rare: holds[word].append((words, rare, place))

names = {other: word for word, others in re.findall(r"(?m)^\| [^|\n]+ \| ([^|\n]+) \| ([^|\n]+) \|$", (root / ".agents/skills/window/SKILL.md").read_text().split("Word | Not |")[1].split("\n\n")[0]) for other in others.split(", ")}
def misnamed(page, text):
  """A label calls each part of furb by its one word. A sentence may explain it by another, and none binds furb to the terminal."""
  shown = re.sub(r"(?ms)^ *```.*?^ *```|<(script|style|svg)\b.*?</\1>|<a[^>]*/pull/.*?</a>", lambda one: "\n" * one[0].count("\n"), text)
  for one in re.finditer(r'(?ms)<(a|h\d|button|summary|title)\b[^>]*>(.*?)</\1>|^#{1,6} ([^\n]+)|\[([^\]\n]+)\]\(|^title = "([^"\n]+)"', shown):
    for other in re.findall(rf"(?i)\b({'|'.join(names)})s?\b", re.sub(r"<[^>]*>", "", one[one.lastindex])):
      yield f"{page}:{shown.count(chr(10), 0, one.start()) + 1}: a label says {other}, and furb calls it {names[other.lower()]}"
  for one in re.finditer(r"(?i)agent\s+for\s+(the|your)\s+terminal|terminal\s+(coding\s+)?agent", text):
    yield f"{page}:{text.count(chr(10), 0, one.start()) + 1}: the terminal is only the first face of furb"

def unlisted(page):
  """Each kit that comes with furb has its row, by the name that /kits gives it, which leads to its folder."""
  for path in held:
    if re.fullmatch(r"kits/\w+/kit\.toml", path) and (root / path).is_file():
      title = re.search(r'(?m)^title = "(.*)"', (root / path).read_text())[1]
      row = f"| [{title}](../{path.removesuffix('/kit.toml')}) | "
      if row not in page: yield f"docs/kits.md: no row begins with {row}"

if __name__ == "__main__":
  planted = "[x](.git) [y](#nosuchheading) `docs/none.md` `/nosuchword`\n`furb nosuchword` `kits.none.word` `nosuchname` in `docs/start.md` the skill `nosuchskill`"
  if len(seen := [*faults(root / ".agents/skills/AGENTS.md", planted)]) != len(KINDS): sys.exit(f"the check is blind: of {len(KINDS)} planted faults it sees {seen}")
  twin = "Each door that a kit can use stands in one page, and nowhere else in this repository"
  if len([*doubles({"one": twin, "other": "Remember: " + twin.lower()})]) != 1: sys.exit("the check is blind to a sentence that stands twice")
  if len([*misnamed("one", '[Extensions](a) <a>Plugins</a>\n# Kits\nKits are extensions, an agent for\nyour terminal')]) != 3: sys.exit("the check is blind to a second name")
  if not [*unlisted("")]: sys.exit("the check is blind to a kit that no row names")
  pages = [root / path for path in held if (root / path).is_file() and re.search(r"^(README|docs/.*|.*AGENTS|kits/[A-Z]+|\.agents/.*)\.md$", path)]
  bad = [one for page in pages for one in faults(page, page.read_text())]
  bad += doubles({str(page.relative_to(root)): page.read_text() for page in pages if re.search(r"AGENTS\.md$|/\.agents/|/kits/[A-Z]+\.md$", str(page))})
  bad += [one for path in held if re.fullmatch(r"README\.md|docs/[a-z-]+\.md|docs/site/.*\.html|kits/\w+/kit\.toml", path) and (root / path).is_file() for one in misnamed(path, (root / path).read_text())]
  bad += unlisted((root / "docs/kits.md").read_text())
  readme = (root / "README.md").read_text()
  bad += [f"README.md: it says no more: {word}" for word in ("runs commands without asking you first", "container", "Claude or ChatGPT subscription", "https://github.com/uael/furb-claude-cli") if word not in readme]
  bad += [f"README.md: a project speaks here, and no person: {one}" for one in re.findall(r"\b(?:I|[Mm]y|[Ww]e|[Oo]ur)\b[^.\n]*", re.sub(r"```.*?```|`[^`]*`", "", readme, flags=re.S))]
  print(f"{len(pages)} pages, {len(bad)} faults", *bad, sep="\n")
  sys.exit(bool(bad))
