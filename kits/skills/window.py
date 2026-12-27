"""skills in the window: what $ offers, and /skills."""
def known(): return look("skills", "skills", view.talk.state.get("cwd", me.folder), me.kits["skills"]["folder"]) or {}
def on_():
  """Each skill that is on, with its tokens: what the model read last says so, and then what came since."""
  s, reads = view.talk.state, {}
  came = [getattr(one, "printed", "") or getattr(one, "text", "") for one in view.talk.log if one.row > s.get("read", 0)]
  for said, tokens in [*[(part_.get("head", ""), part_["size"] / 4) for part_ in given("context", 5) or []], *[(said, len(said) / 4) for said in came]]:
    if m := re.search(r"""(?:^|: |["'])The skill ([\w:.-]+), """, said): reads[m[1]] = tokens
    elif m := re.match(r"([\w:.-]+) is off$", said.strip()): reads.pop(m[1], None)
  return reads
draws("skills")(lambda below: [[name, about] for name, (_, about, _) in known().items()])
completes("skill")(lambda word: [[name, about] for name, (_, about, _) in known().items()])
@draws("input")
def _(below):
  if state("draft").text[:1] == "/": known()  # so they are here when he sends it
  return below()
@on("says")
def _(said):
  """/tone turns that skill on, as $tone does, with the words behind it, unless a command has that name."""
  if (m := re.match(r"/([\w:.-]+)(?!\S)", said)) and m[1] in known() and ("command", m[1]) not in doors: send("say", text=said); return True

class Skills(Sheet):
  empty = "No skill is here: one is a folder in .agents/skills with a SKILL.md, for this project or in your home"
  def rows(self):
    reads, made, group = on_(), [], None
    for name, (path, about, _) in sorted(known().items(), key=lambda one: (one[0] not in reads, one[0])):
      now_ = name in reads
      if now_ != group: group = now_; made.append(item("", ("On" if now_ else "Off", "dim")))
      made.append(item(name, [(f"{name:<20}", "" if now_ else "dim"), (f"  {about}", "dim")], (f"{size(reads[name])} tokens", "accent") if now_ else ("off" * bool(self.sought), "faint"),
        [("enter", "turn off" if now_ else "turn on", lambda name=name, now_=now_: run("await skill({name}, {on})", name=name, on=not now_)), ("ctrl+s", "open it", lambda path=path: do("open", path))]))
    return made
@command
def skills(words_=""):
  """See what each skill is for, and turn it on or off."""
  show_view("Skills", sought=words_)
