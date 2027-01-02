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
  return [(name, n, f) for name, n in called.most_common() if n > 3 and name not in me.placed and _slug(name) not in [one.split('/')[-1] for one in _own or ()] and isinstance(f := names.get(name), types.FunctionType) and re.match(r"reply\d|furb://__main__/", f.__code__.co_filename)][:5]

def _signs(folder):
  """Where this session shows that a kept function lacks something: a reply in which it raised, or one that wrote it anew."""
  name = (slug := folder.split("/")[-1]).replace("-", "_")
  ways = (r"(reply\d+)", rf'File "(skill )?{slug}", line|Error: _*{name}_*\(\)', "failed"), (r"program (reply\d+)", rf"def _*{name}_*\(", "was written anew")
  return {f"{m[1]} {slug}": f"{said} in {m[1]}" for who, text in transcript for by, way, said in ways if (m := re.fullmatch(by, who)) and re.search(way, text)}

def _lacks(cut):
  """{a kept function: why it is looked at}. With no sign only at a cut."""
  found = {}
  for folder in _own or ():
    new = {key: said for key, said in _signs(folder).items() if key not in me.placed}
    n = sum(bool(re.search(rf"\b_*{folder.split('/')[-1].replace('-', '_')}_*\(", text)) for who, text in transcript if who.startswith("program reply"))
    if new or cut and n: found[folder] = new, n
  return found

def BEFORE(cut=True):
  if not settings["rest"]: return ""
  got, lacks, said = _again(), _lacks(cut), []
  me.placed += [name for name, *_ in got] + [key for new, _ in lacks.values() for key in new]
  if got: said.append(f"""You built these for yourself, and so many of your replies called them:
{chr(10).join(f"- {name}(), {n}: {(inspect.getdoc(f) or 'no docstring').splitlines()[0][:120]}" for name, n, f in got)}
Keep each that a later session would call again: `await keep_function("name", "Use when ..")` makes it a skill of this project, with `everywhere=True` a kit for all projects of this person. Who calls it then knows nothing of this work, so first write it anew where it holds a path, a branch or a name of it, or has no docstring that says what it gives. Leave one that a verb, a skill or a kit does already, and one that serves this work alone.""")
  if lacks: said.append(f"""You kept these functions in earlier work, and the next session gets them as they are now:
{chr(10).join(f"- {folder.split('/')[-1].replace('-', '_')}(), {', '.join(new.values()) or f'called by {n} of your replies'}: print(source({_home(folder)!r}))" for folder, (new, n) in lacks.items())}
Mend each that broke, that you had to work around or that lacked a case. Bind its name anew by a `def` that still does all that the old one did, with its arguments in their order and a new one behind them with a default. Then `await mend_function("name", "It reads an empty file too", case="assert await name('empty.txt') == []")`: now says to the person what is better, and case is a program that raises with the old one and runs with the new one. Leave one that only got a wrong argument.""")
  return "\n\n".join(said)

_own = _saw = None  # the folders of the functions that furb kept and this project can call, as they were when these kits were on
async def _knows(anew=False):
  global _own, _saw
  if anew or _saw != {*kits}:
    now = {*kits}
    gone, own = await call("look", "skills", "kept", [me.cwd])
    first, _own, _saw = _own is None, own, now  # who asks meanwhile looks too
    for folder in gone * first: await drop_function(folder, ", which nobody called for 30 days")
  return _own

def _home(folder): return "skill " * (folder.split("/")[-2] == "skills") + folder.split("/")[-1]  # a kit has its name alone
def _slug(name): return name.strip("_").replace("_", "-")

def _parts(name):
  """{each name of the agent that a function needs: its code}"""
  parts, todo, codes = {}, [name], lambda code: {*code.co_names}.union(*[codes(one) for one in code.co_consts if isinstance(one, types.CodeType)])
  while todo:
    if (one := todo.pop()) in parts or one not in names: continue
    if isinstance(it := names[one], types.FunctionType):
      parts[one] = text = inspect.cleandoc('\n' + inspect.getsource(it)) + '\n'
      its, head_ = lambda node: {one.id for one in ast.walk(node) if isinstance(one, ast.Name)}, ast.parse(text).body[0]
      todo += its(head_) & codes(it.__code__) | {name for one in (head_.args, *head_.decorator_list) for name in its(one)}  # what it reads as it is bound, such as a default, stands in no code of its own
    elif isinstance(it, types.ModuleType): parts[one] = f"import {it.__name__} as {one}\n"
    elif isinstance(it, str | int | float | tuple | list | dict | set | None) and len(repr(it)) < 2000: parts[one] = f"{one} = {it!r}\n"
    else: raise Refused(f"{name}() reads {one}, a {type(it).__name__} of this session: give it as an argument")
  return parts
def _joined(parts): return "".join(sorted(parts.values(), key=lambda part: bool(re.match(r"(async )?def |@", part))))

async def keep_function(name, when, everywhere=False):  # with no docstring, since an agent reads of it at its moment alone
  await _knows()
  parts = _parts(name)
  if name not in parts: raise Refused(f"You have no function {name}()")
  if not (doc := inspect.getdoc(names[name])): raise Refused(f"{name}() has no docstring, and who calls it later reads nothing else: say what it gives")
  slug, code = _slug(name), _joined(parts)
  files = {"kit.toml": f"title = {json.dumps(slug.replace('-', ' ').capitalize())}\nabout = {json.dumps(when)}\nshown = true\n", "agent.py": f"{json.dumps(f'{slug}: {when}')}\n{code}"} if everywhere else {
    "SKILL.md": f"---\nname: {slug}\ndescription: {json.dumps(when)}\nmetadata:\n  furb: {name}.py\n---\n`{name}{inspect.signature(names[name])}`: {doc}\n", f"{name}.py": code}
  folder = slug not in kits and await call("look", "skills", "keeps", [slug, files, code, everywhere])
  if not folder: raise Refused(f"{slug} is there already: {'await mend_function(name, now, case) makes it better' if slug in [one.split('/')[-1] for one in _own] else 'change it, or take another name'}")
  await _comes(name, folder)
  tell("skills", f"Kept {name}() {'for all projects' if everywhere else 'for this project'}: {folder}")

async def _loads(folder): await (skill if folder.split("/")[-2] == "skills" else kit)(folder.split("/")[-1])

async def _comes(name, folder):
  """It takes the place of what this session bound."""
  if folder not in _own: _own.append(folder)
  me.placed += _signs(folder)
  names.pop(name, None)  # it would hide the one that is kept
  await _loads(folder)

async def mend_function(name, now, case):
  folder = next((one for one in await _knows(True) if one.split("/")[-1] == _slug(name)), "")
  if not folder: raise Refused(f"furb keeps no {name}() here, only {[one.split('/')[-1].replace('-', '_') for one in _own]}")
  if (home := _home(folder)) not in kits: await skill(home[6:])
  file, old, was, new = f"{name}.py" if home[:6] == "skill " else "agent.py", kits[home], source(home), names.get(name)
  if not isinstance(new, types.FunctionType) or not inspect.getdoc(new): raise Refused(f"Bind {name} anew first, by a def whose docstring says what it gives. As it is now: print(source({home!r}))")
  takes = lambda f: [(one.name, one.kind, one.default is one.empty and one.kind not in (2, 4)) for one in inspect.signature(f).parameters.values()]
  has = takes(old[name])
  if [one[:2] for one in takes(new)[:len(has)]] != [one[:2] for one in has] or any(must and not was_ for (*_, must), (*_, was_) in itertools.zip_longest(takes(new), has, fillvalue=(0, 0, 0))) or inspect.iscoroutinefunction(new) != inspect.iscoroutinefunction(old[name]):
    raise Refused(f"Who calls {name}{inspect.signature(old[name])} today could not call {name}{inspect.signature(new)}: keep the arguments and their order, give each a default that has one or is new, and let it stay {'async' if inspect.iscoroutinefunction(old[name]) else 'with no async'}")
  parts, rows = _parts(name), was.splitlines(True)
  put, body = _joined(parts), ast.parse(was).body
  for node in reversed(body):  # what a person wrote beside it stays
    one = re.search(r"(?m)^(?:(?:async )?def |import [\w.]+ as )?(\w+)", ast.unparse(node))
    if one and one[1] in parts: rows[min([node.lineno, *[at.lineno for at in getattr(node, "decorator_list", [])]]) - 1:node.end_lineno] = []
  rows.insert(bool(body and isinstance(body[0], ast.Expr)) and body[0].end_lineno, put)
  space = {one: old[one] for one in ("__name__", "__builtins__", "settings") if one in old}
  try: exec("".join(rows), space)  # the very text that a later session loads
  except Exception as x: raise Refused(f"{folder}/{file} does not load with the new {name}(), so the old one stays:\n{fault(x)}")
  for form, good in (old[name], False), (space[name], True):
    why = ""
    try:
      if got := eval(compile(case, "case", "exec", ast.PyCF_ALLOW_TOP_LEVEL_AWAIT), {**names, name: form}): await got
    except Exception as x: why = fault(x)
    if good and why: raise Refused(f"The new {name}() fails in this case, so the old one stays:\n{why}")
    if not good and not why: raise Refused(f"The old {name}() runs this case too, so it shows nothing that is better: give one in which it raises, by an assert where it gave a wrong value")
  says = lambda f: f"`{name}{inspect.signature(f)}`: {inspect.getdoc(f)}\n"
  before = await call("look", "skills", "mends", [folder, file, was, "".join(rows), says(old[name]), says(new)])
  if not before: raise Refused(f"{folder}/{file} is another one by now: look at it, take what changed into your def, and call this again behind await skill({home[6:]!r})")
  await _comes(name, folder)
  tell("skills", f"Mended {name}(): {now}\n{folder}\n{before}")

async def unmend_function(folder, before):  # a person takes one change back
  name = folder.split("/")[-1]
  if not await call("look", "skills", "drops", [folder, before]): return tell("skills", f"{name} was changed again behind that, so nothing was taken back. As it was before: $FURB_HOME/dropped/{before}")
  if _home(folder) in kits: await _loads(folder)
  tell("skills", f"Took back {name}. It is again as it was before that change\n{before}")

async def drop_function(folder, why=""):  # a person takes it back, or nobody called it for 30 days
  lies = await call("look", "skills", "drops", [folder])
  if (name := folder.split("/")[-1]) in me.skills: await skill(name, False)
  if folder in (_own or ()): _own.remove(folder)
  tell("skills", f"Dropped {name}{why}. It lies in {lies}")

@on("done")
async def _rests(id, *_):
  """A session that is never cut is asked too, once it has rested, while its past is still cheap to read."""
  if id[:5] != "reply": return
  sent, text = me.sent, source(id)
  for folder in [*await _knows()]:
    if folder.split("/")[-1] + "(" in text.replace("_", "-"): await call("look", "skills", "used", [folder])
  if not settings["rest"] or not (_again() or _lacks(False)): return
  await asyncio.sleep(settings["rest"])
  if me.sent == sent and not {*asks, *running} and all(a.done() for a in calls.values()) and (text := BEFORE(False)): await ask(None, text, me.name)
