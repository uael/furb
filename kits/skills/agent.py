"""skills: texts for tasks. Turn one on before the work that it fits."""
COMMANDS = {"skills": "What each skill is for, and which are on"}
async def HERE(): yield "(known_skills := await skills())"
async def MINE():  # each skill that was on, the smallest first, up to some 18,000 tokens
  found = me.skills and await call("look", "skills", "letters", [me.cwd])
  sizes = sorted((found.get(one, 0), one) for one in me.skills)
  off = [name for size, name in sizes if name not in found or sum(one for one, _ in sizes if one <= size) > 45000]  # letters, 18,000 tokens
  if off: yield f"# No file holds these by now, or all that were on have over 18,000 tokens\nfor name in {off}: await skill(name, False)"
  if here := [name for _, name in sizes if name not in off]: yield f"for name in {here}: await skill(name)"
vars(me).update({"skills": []} | vars(me))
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
