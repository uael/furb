"""skills in the window: what $ offers, and /skills."""
def known(): return look("skills", "skills", view.talk.state.get("cwd", me.folder)) or {}
def on_():
  """Each skill that is on, with its tokens: what the model read last says so, and then what came since."""
  s, reads = view.talk.state, {}
  came = [getattr(one, "printed", "") or getattr(one, "text", "") for one in view.talk.log if one.row > s.get("read", 0)]
  for said, tokens in [*[(part_.get("head", ""), part_["size"] / 4) for part_ in given("context", 5) or []], *[(said, len(said) / 4) for said in came]]:
    if m := re.search(r"""(?:^|: |["'])The skill ([\w:.-]+), """, said): reads[m[1]] = tokens
    elif m := re.match(r"([\w:.-]+) is off$", said.strip()): reads.pop(m[1], None)
  return reads
@draws("skills")
@completes("skill")
def _(word): return [[name, about] for name, (_, about, _) in known().items()]
@draws("input")
def _(below):
  if state("draft").text[:1] == "/": known()  # so they are here when he sends it
  return below()
@on("says")
def _(said):
  """/tone turns that skill on, as $tone does, with the words behind it, unless a command has that name."""
  if (m := re.match(r"/([\w:.-]+)(?!\S)", said)) and m[1] in known() and ("command", m[1]) not in doors: send("say", text=said); return True

class Skills(Sheet):
  empty = "Looking for skills"
  def rows(self):
    reads, made, group = on_(), [], None
    if look("skills", "skills", view.talk.state.get("cwd", me.folder)) is None: return made
    for name, (path, about, _) in sorted(known().items(), key=lambda one: (one[0] not in reads, one[0])):
      now_ = name in reads
      if now_ != group: group = now_; made.append(item("", ("On" if now_ else "Off", "dim")))
      made.append(item(name, [(f"{name:<20}", "" if now_ else "dim"), (f"  {re.sub('^Use (.)', lambda m: m[1].upper(), about)}", "dim")], (f"{size(reads[name])} tokens", "accent") if now_ else "",
        [("enter", "turn off" if now_ else "turn on", lambda name=name, now_=now_: run("await skill({name}, {on})", name=name, on=not now_)), ("ctrl+s", "open it", lambda path=path: do("open", path))]))
    return [*made, item("", ("Add one", "dim")), item("new", [("Let the agent write one", ""), ("  say what it is for", "dim")], does=[("enter", "begin the message", lambda: (self.ends(), emit("edited", "Write a skill in .agents/skills of this project that ")))]),
      item("", ("Or put a folder with a SKILL.md into .agents/skills, here or in your home", "faint"))]
@command
def skills(words_=""):
  """See what each skill is for, and turn it on or off."""
  show_view("Skills", sought=words_)
