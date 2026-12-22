from furb.engine import HIDDEN, ROOT, Refused, Text, json, module, program, read, say, scope, transcript, write


def enabled() -> list[str]:
  return list(dict.fromkeys(str(x[3]) for x in transcript(scope(ROOT)) if x[0] == "enable"))


def bound_by(on: str = "") -> dict[str, str]:
  found = {}
  for by, text in program(on).items():
    for line in text.splitlines():
      left, eq, right = line.partition("=")
      name = left.split(":")[0].strip() if eq and not right.startswith("=") else ""
      if line.startswith("<s:"):
        name = line[3:].split(">")[0]
      elif line.removeprefix("async ").startswith(("def ", "class ")):
        name = line.removeprefix("async ").split(None, 2)[1].split("(")[0].split(":")[0]
      if line[:1].strip() and name.isidentifier():
        found[name] = by
  return found


def extend(name: str, *rungs: str, session: bool = False, view: str = "") -> Text:
  words, folder = program(), f".furb/skills/{name}"
  if session:
    held = next((str(x[4]) for x in reversed(transcript(scope(ROOT))) if x[0] == "enable" and x[3] == name), "")
    word = "\n\n".join([held.strip("\n"), *(words[one] for one in rungs)]).strip("\n") + "\n"
    say("enable", ROOT, name, word, "", "", "", "", "", view)
    return Text(f"session://{name}/{name}.py", word)
  try:
    held = read(f"{folder}/{name}.py", HIDDEN).content
  except Refused:
    held = ""
  try:
    manifest = read(f"{folder}/furb.toml", HIDDEN).content
  except Refused:
    manifest = f'name = "{name}"\ndescription = "The kit {name} of this project."\n'
  kept = [x for x in manifest.splitlines() if x.split("=")[0].strip() != "word"]
  at = next((n + 1 for n, x in enumerate(kept) if x.split("=")[0].strip() == "name"), 0)
  kept[at:at] = [f'word = "{name}.py"']
  write(Text(f"{folder}/furb.toml", "\n".join(kept) + "\n"))
  landed = write(
    Text(f"{folder}/{name}.py", "\n\n".join([held.strip("\n"), *(words[one] for one in rungs)]).strip("\n") + "\n")
  )
  try:
    config = json.loads(read(".furb/config.json", HIDDEN).content)
  except Refused:
    config = {}
  config.setdefault("skills", {})[name] = f"skills/{name}"
  write(Text(".furb/config.json", json.dumps(config, indent=2) + "\n"))
  return landed


def dump(*names: str, on: str = "") -> str:
  def plain(value: object) -> bool:
    if type(value) is float:
      return value - value == 0
    if value is None or type(value) in (bool, int, str):
      return True
    if isinstance(value, (list, tuple, set)) and type(value) in (list, tuple, set):
      return all(plain(x) for x in value)
    return type(value) is dict and all(plain(k) and plain(v) for k, v in value.items())

  def definition(word: str, of: str) -> str:
    lines, start = word.splitlines(), -1
    for i, line in enumerate(lines):
      if line.removeprefix("async ").split("(")[0].split(":")[0].split("[")[0].split(" ") in (
        ["def", of],
        ["class", of],
      ):
        start = i
    if start < 0:
      return ""
    first, end = start, start + 1
    while first and lines[first - 1].startswith("@"):
      first -= 1
    while end < len(lines) and (not lines[end][:1].strip() or lines[end][:1] in ")]}"):
      end += 1
    return "\n".join(lines[first:end]).rstrip()

  here, out = module(on), {}
  for name in names:
    held = here.get(name)
    if name not in here:
      text = ""
    elif callable(held) and getattr(held, "__name__", name) == name:
      for one in reversed(program(on).values()):
        if text := definition(one, name):
          break
    else:
      text = plain(held) and f"{name} = {held!r}"
    if not text:
      raise Refused("no dump of " + name)
    out[text] = name
  return "\n\n".join(out)
