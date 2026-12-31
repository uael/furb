"""rules: the AGENTS.md and CLAUDE.md of your folder and those above, and what others change in files that you read. What a person says for later work too you write at once into the nearest, or into ~/.agents/AGENTS.md when it is about himself. What holds for one model alone goes into AGENTS.opus.md or AGENTS.gpt.md beside it."""
import hashlib, posixpath, shlex
def FIRST(): return _reads(True)  # the files of rules that hold in all folders
def HERE(): return _reads(False)  # those of this folder and the ones above
async def _reads(his):
  await _rules()
  whole, heads, odd = [], [], []
  for path, (text, _, parts) in me.read_rules.items():
    if line(_short(path), text) in [t[1] for t in transcript if not sets_up(t)]: continue  # it came behind the cut
    for file, lines in parts.values():
      if file and (at := _short(_full(file))).startswith("~/.") == his: (whole if not lines else heads if lines > 0 else odd).append(at)
  shows = lambda why, of, how="span()": f"# {why}\nfor text in await asyncio.gather(*map(read, {of})): print(text.show({how}))"
  if whole: yield shows(f"The rules {'of all my work' if his else 'of this folder'}", whole)
  if heads: yield shows("These hold for some paths alone, so I see their heads now, and read one whole before I work there", heads, "lambda rows: range(1, [row.rstrip() for row in rows].index('---', 1) + 2)")
  if odd: yield f"# read() takes UTF-8 alone, and these hold other letters\nprint(await bash({'cat ' + shlex.join(map(_full, odd))!r}))"

vars(me).update({"read_rules": {}, "files": {}, "near": {}, "unread": {}, "places": ["~", "."], "checked": 0, "ran": 0} | vars(me))
_one, _count, _names = asyncio.Lock(), itertools.count(), {}

async def rules():
  """The rules of me.cwd. Those of another folder come with your first write there, which waits."""
  await _rules()
  for path, (text, *_) in me.read_rules.items(): print(f"{_short(path)}\n{text}")

async def _rules():
  me.near = dict([*me.near.items()][-2:])  # their rules come with these after a cut
  me.read_rules = {path: (text, 0, parts) for path, (text, _, parts) in (await _look({}))[0].items()}

async def _look(rules):
  files = {path: hashlib.sha256(text.strip().encode()).hexdigest() for path, (text, _) in me.files.items()}
  new, changed, near, *me.places = await call("look", "rules", "now", [me.cwd, [*me.near], settings["files"], {path: parts for path, (*_, parts) in rules.items()}, files, await _own(me.model)])
  me.near.update(near)
  return new, changed

async def _own(model):
  """The names of a model without its effort, as -codex-gpt-6-sol-, and of a short one what it stands for, as -opus- -claude-opus-5-6-."""
  if model not in _names:
    try: rows = {one["name"]: one["version"] for one in await call("furb", {"do": "models"})}
    except Refused: rows = {}
    name, own = model, ""
    while name:
      name = max((one for one in rows if f"{name}/".startswith(one + "/")), key=len, default=name)
      own += f" -{name.replace('/', '-')}-"
      name = rows.pop(name, "")
    _names[model] = own
  return _names[model]

def _full(path): return posixpath.normpath(posixpath.join(me.places[1], me.cwd, re.sub("^~(?=/)", me.places[0], path)))
def _short(path): return path.replace(_full(".") + "/", "./", 1).replace(me.places[0] + "/", "~/", 1)
def _says(text): return {row for row in text.split("\n") if row.strip() and row[0] != "#"}
def _rows(old, new, twin=""):
  """What changed, and of a long line only the sentences that did."""
  rows = [*difflib.unified_diff(old.split("\n"), new.split("\n"), lineterm="", n=0)][2:]
  parts = {row: re.split("(?<=[.:;|]) ", row[1:]) for row in rows if row[300:]}
  both = set.intersection(*({one for row in parts if row[0] == sign for one in parts[row]} for sign in "-+"))
  rows = [row[0] + " ".join(one for one, _ in itertools.groupby("[..]" if one in both else one for one in parts[row])) if row in parts else row for row in rows]
  return "\n".join([f"As {_short(twin)}, but for this:" if twin else "It changed:", *(row for row in rows if row[1:] != "[..]")])

def write(path, text=None):
  a, at = below["write"](path, text), posixpath.dirname(_full(getattr(path, "path", path)))
  if program.get()[:5] == "reply":
    me.near[at] = me.near.pop(at, None)  # the folder of the last write stands last, with None before a look
    if me.near[at] is None or not _knows(_newest(at), program.get()):
      pause(a.id)
      start(_after, a.id, at, program.get())
  return a

def ask(answer_type, message, to=""):
  a = below["ask"](answer_type, message, to)
  if program.get()[:5] == "reply" and to[:1] not in "@":
    pause(a.id)
    start(_before, a.id, to, program.get())
  return a

async def _before(id, to, reply):
  """Who asks an agent of another model first reads what stands for that."""
  row = 0
  try:
    model = {one["name"]: one["model"] for one in await call("furb", {"do": "sessions", "folder": me.cwd})}.get(to, me.model)
    own, his = await _own(me.model), await _own(model)
    for path, (text, *_) in (await call("look", "rules", "now", [me.cwd, [], [], {}, {}, his]))[0].items() if his != own else ():
      if (name := f"-{posixpath.basename(path)[7:-3]}-") in his and name not in own:
        one = _short(path), shorten(f"For the model that you ask, and not for you:\n{text}")
        if (had := [one[0], line(*one)]) not in transcript: tell(*one)
        if had not in transcript[:me.sent]: row = loop.row
  finally: _holds(id, row, reply, f"you to read what stands for {to}")

def _knows(row, reply): return row <= max(me.ran, int(reply[5:]))  # and all before a later reply that ran

def _newest(at): return max((me.read_rules.get(one, ("", 0))[1] for one in me.near.get(at) or ()), default=0)

def _holds(id, row, reply, what):
  if _knows(row, reply): return id in held and resume(id)
  me.unread[id] = row
  tell("rules", f"{id} waits for {what}. It goes once your next reply has run, unless that says stop({id!r})", "reply")

async def _after(id, at, reply):
  try: await _changed(at)
  finally: _holds(id, _newest(at), reply, "the rules of its folder")

@on("done")
async def _ended(id, value, error, *_):
  a = calls.get(id)
  if value and getattr(a, "made", 0) is Text and a.show and a.program not in ("first-first", "first-here"):
    me.files.pop(path := _full(value[0]), None)
    me.files = dict([*me.files.items(), (path, (value[-1], a.program or id))][-50:])
    if value[2:]: start(_changed)  # somebody else wrote there too
  if loop.time() - me.checked > 60: start(_tells)
  if id[:5] == "reply" and not error:
    if id in running and me.unread: await asyncio.wait([running[id]], timeout=5)
    me.ran = max(me.ran, int(id[5:]))
    for one in [one for one, row in me.unread.items() if row <= me.ran]:
      del me.unread[one]
      if one in held: resume(one)

on("say")(lambda *_: _changed())

async def _changed(at=""):
  """No model is asked before what is new stands there."""
  running[own := f"first memory{next(_count)}"] = asyncio.current_task()
  try: await _tells(at)
  finally: running.pop(own, None)

async def _tells(at=""):
  if "first" in running: return  # it reads all rules
  asked = loop.time()
  async with _one:  # of two looks at once the older one would have the last word
    if me.near.get(at) is not None or me.checked > asked: return  # a later look did it
    me.checked = loop.time()
    there = {who.split()[-1] for who, _ in transcript}
    me.files = {path: one for path, one in me.files.items() if one[1] in there}  # what a cut took away is no news
    had = {**me.files}
    new, changed = await _look(me.read_rules)
    for path, (text, own, parts) in new.items():
      known = own if path in me.read_rules else any(text in said for _, said in transcript[:me.sent])
      twin = next((one for one, (had, *_) in me.read_rules.items() if path not in me.read_rules and len(_says(had) & _says(text)) * 2 > max(len(_says(had)), len(_says(text)))), "")  # of a copy he reads what is other there
      old, row, _ = me.read_rules.get(twin or path, ("", 0 if known else loop.row, ()))
      me.read_rules[path] = text, loop.row if twin and _says(text) - _says(old) else row, parts
      if not known: tell(_short(path), _rows(old, text, twin) if old and text else text or "Gone or like another now: its own words hold no more")
    rest, room = [], 4000 - sum(len(text) for _, text in transcript[me.sent:] if "It changed:\n" in text)  # letters for one turn
    for rows, path in sorted(((_rows(had[path][0], text), path) for path, text in changed.items() if me.files.get(path) is had[path]), key=lambda one: len(one[0])):
      room -= len(rows)
      if room < 0: rest.append(_short(path))
      else: tell(_short(path), rows)
      me.files[path] = changed[path], had[path][1]
    if rest: tell("rules", f"Changed too, so read one again before you build on it: {', '.join(rest)}")
