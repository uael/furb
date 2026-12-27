"""skills: texts for the tasks that need them. Turn one on before the work that it fits."""
COMMANDS = {"skills": "What each skill is for, and which are on"}
FIRST, HERE = {"known_skills": lambda: _known(), "skills_on": lambda: _on_again()}, "skills_on"
vars(me).update({"skills": [], "trusts": {}} | vars(me))
_one = asyncio.Lock()

def _found(): return call("look", "skills", "skills", [me.cwd])

async def _known():
  room, known = 9000, {}
  for name, (_, about, _) in (await _found()).items():
    room -= len(name + about)
    known[name] = " ".join(about.split()) if room > 0 else ""
  return known

async def skills(find=""):
  """What each skill is for, also where known_skills says nothing. With words, those that hold one."""
  rows, room, found = [], 9000, await _found()
  fits = {name: n for name in found if (n := sum(word in f"{name} {found[name][1]}".lower() for word in find.lower().split())) or not find}
  for name in sorted(fits, key=fits.get, reverse=True):
    row = f"{name}{' (on)' * (name in me.skills)}: {found[name][1]}"
    room -= len(row)
    rows.append(row if room > 0 else name)
  return "\n".join(rows + ["skills('a word') says more of the last ones"] * (room < 0)) or f"No skill is about {find!r}"

async def skill(name: "skill", on=True):
  """Turn a skill on: you read it, and its code runs. It stays until on=False, and through a compact if you name it there."""
  if not on:
    if name in me.skills: me.skills.remove(name)
    if f"skill {name}" in kits: load(f"skill {name}")
    return f"{name} is off"
  found = await _found()
  if name not in found: return f"No skill {name}. Near: {difflib.get_close_matches(name, found, 5, 0.4)}"
  path, _, foreign = found[name]
  text, code, wrong = await call("look", "skills", "text", [path])
  if code and foreign and me.trusts.get(name) != code:  # no word of his and no start waits for a yes
    if program.get() not in ("", "first") and await ask(bool, f"The skill {name} came with this project and brings code. May it run?\n{path}", "@people"): me.trusts[name] = code
    else: text, code = f"{text}\nIts code did not run, since no person said yes to it: await skill({name!r}) asks for that", ""
  if code: load(f"skill {name}", code, settings={"shown": True})
  if name not in me.skills: me.skills.append(name)
  said = f"The skill {name}, {path}{f', is broken: {wrong}' * bool(wrong)}\n{text}"
  if program.get() != "first": said = tell(program.get() or f"skill {name}", said) or f"{name} is on"  # or a loop swallows it
  return said

async def _on_again():
  room, on_ = 75000, {}  # letters, some 30,000 tokens
  for name, text in sorted([(name, await skill(name)) for name in me.skills], key=lambda one: len(one[1])):
    if any(text in said for _, said in transcript if said[:8] == "history."): continue  # it came behind the cut, and stays there
    room -= len(text)
    on_[name] = text if room > 0 else f"{await skill(name, False)}, since those on had over 30,000 tokens. skill({name!r}) reads it again"
  return on_

def BEFORE(): return f"These skills are on: {', '.join(me.skills)}." * bool(me.skills)

@on("say")
async def _named(who, text, *_):
  named = re.findall(r"(?:^|\s)[$/]([\w:-]+)(?![\w/])", text)
  if who[0] != "@" or not named: return
  async with _one:
    running["first skills"] = asyncio.current_task()  # no model is asked before that
    try:
      found = await _found()
      for name in named:
        if name in found and name not in me.skills: await skill(name)
    finally: del running["first skills"]
