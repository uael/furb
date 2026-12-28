"""skills in the window: what $ offers, and /skills."""
def known(): return look("skills", "skills", view.talk.state.get("cwd", me.folder)) or {}
def on_(): return [name[:-6] for name in view.talk.state.get("held", []) if name.endswith(" skill")]
def sizes(): return {m[1]: part_["size"] / 4 for part_ in given("context", 5) or [] if (m := re.search(r"""["']The skill ([\w:.-]+), """, part_.get("head", "")))}  # once a model read it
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
  empty, over, hint = "Looking for skills", True, "Search skills by name or by what they are for"
  tells = property(lambda self: 3 if me.width >= 90 else 5)
  def counts(self): return [(f"{n} on", "dim")] if (n := len(on_())) else []
  def rows(self):
    reads, tokens, made, group, long_ = on_(), sizes(), [], None, sorted(map(len, known())) or [0]
    wide = min(long_[-1 if me.width >= 90 else len(long_) * 3 // 4], (within() - 4) // 2)
    if look("skills", "skills", view.talk.state.get("cwd", me.folder)) is None: return made
    for name, (path, about, _) in sorted(known().items(), key=lambda one: (one[0] not in reads, one[0])):
      now_, about = name in reads, re.sub("^Use (.)", lambda m: m[1].upper(), about)
      if now_ != group: group = now_; made.append(item("", ("On" if now_ else "Off until a task needs one", "dim")))
      made.append(item(name, [(f"{short(name, wide):<{wide}}  ", ""), (about, "dim" if now_ else "faint")], (f"{size(tokens[name])} tokens", "dim") if now_ and name in tokens else "",
        [("enter", "turn off" if now_ else "turn on", lambda name=name, now_=now_: run("await skill({name}, {on})", name=name, on=not now_)), ("ctrl+s", "open its file", lambda path=path: do("open", path))], said=about))
    return [*made, item("", ("Add one", "dim")), item("new", [("Let the agent write one", ""), ("  say what it is for", "dim")], does=[("enter", "begin the message", lambda: (self.ends(), emit("edited", "Write a skill in .agents/skills of this project that ")))]),
      item("", ("Or write .agents/skills/<name>/SKILL.md, here or in your home", "dim"))]
@command
def skills(words_=""):
  """See what each skill is for, and turn it on or off."""
  show_view("Skills", sought=words_)
