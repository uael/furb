"""The rule files of a folder, and which known files changed."""
import hashlib, os, re, time

def read(path):
  try:
    with open(os.path.expanduser(path), encoding="utf-8", errors="replace") as file: return file.read()
  except OSError: return ""

def digest(text): return hashlib.sha256(text.strip().encode()).hexdigest()

def whole(path, seen):
  """A rule file with what it imports as @path. Each text comes once, and seen holds them with their digests."""
  text = read(path).strip()
  if not text or text in seen: return ""
  seen[text] = digest(text)
  names = re.findall(r"(?m)(?:^|\s)@([\w~./-]*\w)", re.sub(r"(?s)```.*?```|`[^`\n]*`", "", text))
  more = [whole(one if one[0] in "~/" else os.path.join(os.path.dirname(path), one), seen) for one in names]
  return "\n\n".join(filter(None, [text if re.sub(r"@\S+|\s", "", text) else "", *more]))

def up(folder): return [folder, *(up(above) if (above := os.path.dirname(folder)) != folder else [])]

def now(cwd, wrote, names, rules, files):
  """What is new to an agent that has these digests: {path: [text, whether it knows what is new there, the digests of its files]} of the rules here, of the nearest to each folder in wrote and of before, {path: text} of its files, then {folder: its nearest rules}, and where home and the session stand."""
  full, place = lambda path: os.path.abspath(os.path.expanduser(path)), lambda path: os.path.realpath(os.path.expanduser(path))
  there = lambda folder: [path for name in names if os.path.isfile(path := os.path.join(folder, name))]
  if any(not read(path) for path, had in {**files, **rules}.items() if had not in ([], digest("")) and (path in rules or os.path.isfile(full(path)))): time.sleep(0.3)  # one that is written anew is empty for a moment
  above, seen = up(full(cwd)), {}
  near = {one: next(filter(None, map(there, up(one))), []) for one in [*wrote, above[0]]}  # only the folders above each one are asked, and never those below
  at, had = {}, {}  # each file once, whatever names it has
  for path in ["~/.agents/AGENTS.md", "~/.claude/CLAUDE.md", "~/.codex/AGENTS.md", *sum(map(there, above[::-1]), []), *sum(near.values(), []), *rules]: at.setdefault(place(path), full(path))
  for path in files: had.setdefault(place(path), []).append(path)
  new, known = {}, {full(path): one for path, one in rules.items()}
  for path in at.values():
    before, start = known.get(path, []), len(seen)
    parts = [*seen.values()][start:] if (text := whole(path, seen)) else before * (os.path.isfile(path) and {*before} <= {*seen.values()})
    if parts != before: new[path] = [text, bool(more := {*parts} - {*before}) and more <= {*files.values()}, parts]
  now = {those[-1]: (read(one), {files[name] for name in those}) for one, those in had.items() if one not in at and os.path.isfile(one)}
  return new, {path: text for path, (text, those) in now.items() if digest(text) not in those}, {one: [at[place(path)] for path in found] for one, found in near.items()}, os.path.expanduser("~"), os.getcwd()
