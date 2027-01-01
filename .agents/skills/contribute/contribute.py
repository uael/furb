"""contribute: a change of this repository beside the open work of others."""
import fnmatch, json, shlex

async def land(title: str, *paths: str):
  """Commit these open paths and push them, within seconds: `docs/a.md`, or your part alone of a file where others have open lines, `check/play.py:120-140`, `check/play.py:page` or `check/stories.toml:never-lost.gone`. A reader and all plays begin behind the push, and you hear what they find, so go on. What refuses it raises, such as a bound: settle it and call this again."""
  top = 'cd "$(git rev-parse --show-toplevel)" && '
  places = shlex.join(re.sub(r":[\w.-]+$", "", path) for path in paths)
  rows, _, open_ = (await bash(f"{top}{{ cat .agents/skills/contribute/crafts.local.md 2>/dev/null; echo ==; git diff --name-only HEAD -- {places}; git ls-files -o --exclude-standard -- {places}; }} 2>/dev/null", ok=None)).partition("==\n")
  lacks = {name: hit for name, _, globs in (row.partition(": ") for row in rows.splitlines()) if name not in me.skills and (hit := [one for one in open_.splitlines() if any(fnmatch.fnmatch(one, glob) for glob in globs.split())])}
  if lacks: raise Refused(f"Not committed: {', '.join(sorted({one for hit in lacks.values() for one in hit}))} needs the skill of its craft, which is not on. In a reply of its own: {'; '.join(f'await skill({name!r})' for name in lacks)}. Then hold your change against what you read, and call land() again")
  said = await bash(f"{top}python3 -B .agents/skills/contribute/commit.py {shlex.join([title, *paths])} 2>&1", ok=None, timeout=1800)
  if said.code: raise Refused(shorten(said, 6000))
  await bash(f"{top}{{ git push -q 2>&1 || {{ sleep 2; git push -q 2>&1; }} || {{ sleep 5; git push -q 2>&1; }}; }}")
  return next(row for row in reversed(said.lines) if re.match("[0-9a-f]{7,} ", row))  # as commit.py names it: the newest commit can be of another by now, and git joins the rows of a title

async def swaps(path: str, *pairs: tuple):
  """Put each new text in the place of the old one, which stands there once, in a file of a clone or a copy: `await swaps(f"{at}/a.py", (old, new), (old2, new2))`. It shows nothing, waits for no rules, and changes nothing when one old text stands there never or twice. In the tree of all it is write()."""
  code = "import fcntl, json, os, shutil, sys, tempfile; at, pairs = json.load(sys.stdin); at = os.path.realpath(at); fcntl.flock(os.open(os.path.dirname(at), 0), 2); text = open(at, newline='').read()\\nfor old, new in pairs:\\n  if (n := text.count(old)) != 1: sys.exit(f'{at} holds this {n} times: {old[:200]!r}')\\n  text = text.replace(old, new)\\nfile, new = tempfile.mkstemp(dir=os.path.dirname(at))\\ntry: open(file, 'w', newline='').write(text); shutil.copymode(at, new); os.replace(new, at)\\nfinally: os.path.exists(new) and os.remove(new)  # one at a time, or of two at once one is lost. A shell reads its script as it goes, and a text that grew below it made one run a line twice"
  await bash(f"python3 -c $'{code.replace(chr(39), chr(92) + chr(39))}'", stdin=json.dumps([path, pairs]))
