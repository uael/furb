"""skills: texts for tasks. Turn one on before the work that it fits."""
COMMANDS = {"skills": "What each skill is for, and which are on"}
async def HERE(): yield "(known_skills := await skills())"
async def MINE():  # each skill that was on, the smallest first, up to some 18,000 tokens
  found = me.skills and await call("look", "skills", "letters", [me.cwd])
  sizes = sorted((found.get(one, 0), one) for one in me.skills)
  off = [name for size, name in sizes if name not in found or sum(one for one, _ in sizes if one <= size) > 45000]  # letters, 18,000 tokens
  if off: yield f"# No file holds these by now, or all that were on have over 18,000 tokens\nfor name in {off}: await skill(name, False)"
  if here := [name for _, name in sizes if name not in off]: yield f"for name in {here}: await skill(name)"
vars(me).update({"skills": [], "placed": []} | vars(me))  # placed: the functions of which the agent was asked where they belong
_one, _kept = asyncio.Lock(), asyncio.Lock()

def _found(): return call("look", "skills", "skills", [me.cwd])

async def skills(find=""):
  """What each skill is for, or those with one of these words."""
  rows, room, more, found, hidden = [], 9000, collections.Counter(), await _found(), [] if find else await call("look", "skills", "hidden", [me.cwd])
  fits = {name: n for name in found if (n := sum(word in f"{name} {found[name][1]}".lower() for word in find.lower().split())) or not find and name not in hidden}
  for name in sorted(fits, key=fits.get, reverse=True):
    row = f"{name}{' (on)' * (name in me.skills and program.get()[:5] != 'first')}: {found[name][1]}"
    if (room := room - len(row)) > 0: rows.append(row)
    else: more[not find and name[:name.find(":") + 1] or name] += 1
  if more: rows.append("More, by skills('a word'): " + ", ".join(one + f"* ({n})" * (one[-1] == ":") for one, n in more.items()))
  return "\n".join(rows) or f"No skill is about {find!r}"

async def skill(name: "skill", on=True):
  """You read a skill, and its code runs: the file that its head names under metadata: as furb: x.py. It stays until on=False, also through a compact."""
  if not on:
    if name in me.skills: me.skills.remove(name)
    held.discard(f"{name} skill")
    if f"skill {name}" in kits: load(f"skill {name}")
    return f"{name} is off"
  found = await _found()
  if name not in found: raise Refused(f"No skill {name}. Near: {difflib.get_close_matches(name, found, 5, 0.4)}")
  path, _, foreign = found[name]
  async with _kept: text, code, allowed, wrong = await call("look", "skills", "text", [path])
  if code and foreign and not allowed:  # his own word is his yes, and no start waits for one
    if hand.get()[:1] == "@" or program.get()[:5] not in ("", "first") and await ask(bool, f"The skill {name} came with this project and brings code. May it run here from now on?\n{path}", "@people"): await call("look", "skills", "allow", ["", code])
    else: text, code = f"{text}\nIts code did not run, since no person said yes to it: await skill({name!r}) asks for that", ""
  if code: load(f"skill {name}", code, settings={"shown": True})
  if name not in me.skills: me.skills.append(name)
  await call("look", "skills", "used", [path])
  held.add(f"{name} skill")  # each window reads it there. A digit at its end would be a paused call
  said = f"The skill {name}, {path}{f', is broken: {wrong}' * bool(wrong)}\n{text}"
  tell(program.get() or f"skill {name}", said)  # or a loop swallows it
  return f"{name} is on"

@on("call")
async def _writes(kind, path="", text="", cwd="", old="", *_):
  if kind == "write" and "/skills/" in join(cwd, path) and path[-3:] == ".py":
    async with _kept: await call("look", "skills", "allow", [old, text])  # each session reads it there

@on("say")
async def _named(who, text, *_):
  named = re.findall(r"(?:^|\s)[$/]([\w:-]+(?:\.[\w-]+)*)(?![\w/])", text)
  if who[0] != "@" or not named: return
  async with _one:
    running["first skills"] = asyncio.current_task()  # no model is asked before that
    try:
      found = await _found()
      for name in named:
        if name in found and name not in me.skills: await skill(name)
    finally: del running["first skills"]

def _again():
  """The functions of this agent that more than three of its replies called, and of which nobody asked it yet."""
  called = collections.Counter(name for _, name in {(who, name) for who, text in transcript if who.startswith("program reply") for name in re.findall(r"(?<!def )\b(\w+)\(", text)})
  return [(name, n, f) for name, n in called.most_common() if n > 3 and name not in me.placed and isinstance(f := names.get(name), types.FunctionType) and re.match(r"reply\d|furb://__main__/", f.__code__.co_filename)][:5]

def BEFORE():
  if not settings["rest"] or not (got := _again()): return ""
  me.placed += [name for name, *_ in got]
  return f"""You built these for yourself, and so many of your replies called them:
{chr(10).join(f"- {name}(), {n}: {(inspect.getdoc(f) or 'no docstring').splitlines()[0][:120]}" for name, n, f in got)}
Keep each that a later session would call again: `await keep_function("name", "Use when ..")` makes it a skill of this project, with `everywhere=True` a kit for all projects of this person. Who calls it then knows nothing of this work, so first write it anew where it holds a path, a branch or a name of it, or has no docstring that says what it gives. Leave one that a verb, a skill or a kit does already, and one that serves this work alone."""

async def keep_function(name, when, everywhere=False):  # with no docstring, since an agent reads of it at its moment alone
  parts, todo, codes = {}, [name], lambda code: {*code.co_names}.union(*[codes(one) for one in code.co_consts if isinstance(one, types.CodeType)])
  while todo:
    if (one := todo.pop()) in parts or one not in names: continue
    if isinstance(it := names[one], types.FunctionType):
      parts[one] = text = inspect.cleandoc('\n' + inspect.getsource(it)) + '\n'
      todo += {node.id for node in ast.walk(ast.parse(text)) if isinstance(node, ast.Name)} & codes(it.__code__)
    elif isinstance(it, types.ModuleType): parts[one] = f"import {it.__name__} as {one}\n"
    elif isinstance(it, str | int | float | tuple | list | dict | set | None) and len(repr(it)) < 2000: parts[one] = f"{one} = {it!r}\n"
    else: raise Refused(f"{name}() reads {one}, a {type(it).__name__} of this session: give it as an argument")
  if name not in parts: raise Refused(f"You have no function {name}()")
  if not (doc := inspect.getdoc(names[name])): raise Refused(f"{name}() has no docstring, and who calls it later reads nothing else: say what it gives")
  slug, code = name.strip("_").replace("_", "-"), "".join(sorted(parts.values(), key=lambda part: bool(re.match(r"(async )?def |@", part))))
  top = "$FURB_HOME/kits" if everywhere else str(await bash("git rev-parse --show-toplevel 2>/dev/null || pwd")).strip() + "/.agents/skills"
  files = {"kit.toml": f"title = {json.dumps(slug.replace('-', ' ').capitalize())}\nabout = {json.dumps(when)}\nshown = true\n", "agent.py": f"{json.dumps(f'{slug}: {when}')}\n{code}"} if everywhere else {
    "SKILL.md": f"---\nname: {slug}\ndescription: {json.dumps(when)}\nmetadata:\n  furb: {name}.py\n---\n`{name}{inspect.signature(names[name])}`: {doc}\n", f"{name}.py": code}
  folder = str(await bash(f'cd "{top}" 2>/dev/null || mkdir -p "{top}" && cd "{top}" && [ ! -e {slug} ] && mkdir {slug} && cd {slug} && pwd', ok=(0, 1))).strip()
  if not folder: raise Refused(f"{top}/{slug} is there already: change it, or take another name")
  for path, text in files.items(): await bash(f"cat > '{folder}/{path}'", text)
  await call("look", "skills", "keeps", [folder, code])
  if everywhere:
    for _ in range(40):
      if slug in kits: break
      await asyncio.sleep(0.5)
  names.pop(name)  # it would hide the one that is kept
  if not everywhere: await skill(slug)
  tell("skills", f"Kept {name}() {'for all projects' if everywhere else 'for this project'}: {folder}")

async def drop_function(folder, why=""):  # a person takes it back, or nobody called it for 30 days
  await bash(f"mkdir -p \"$FURB_HOME/dropped\" && rm -rf \"$FURB_HOME/dropped/$(basename '{folder}')\" && mv '{folder}' \"$FURB_HOME/dropped/\"")
  if (name := folder.split("/")[-1]) in me.skills: await skill(name, False)
  tell("skills", f"Dropped {name}{why}. It lies in $FURB_HOME/dropped")

_own = []  # the names of the kits that hold such a function, once the first reply of this memory looked
@on("done")
async def _rests(id, *_):
  """A session that is never cut is asked too, once it has rested, while its past is still cheap to read."""
  if id[:5] != "reply": return
  if not _own:
    gone, own = await call("look", "skills", "kept", [])
    _own[:] = [own]
    for folder in gone: await drop_function(folder, ", which nobody called for 30 days")
  sent, text = me.sent, source(id)
  for name in _own[0]:
    if name + "(" in text.replace("_", "-"): await call("look", "skills", "used", [f"/kits/{name}"])
  if not settings["rest"] or not _again(): return
  await asyncio.sleep(settings["rest"])
  if me.sent == sent and not {*asks, *running} and all(a.done() for a in calls.values()) and (text := BEFORE()): await ask(None, text, me.name)
