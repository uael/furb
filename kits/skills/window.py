"""skills in the window: what $ offers, and /skills."""
def known(): return look("skills", "skills", view.talk.state.get("cwd", me.folder)) or {}
def on_(): return [name[:-6] for name in view.talk.state.get("held", []) if name.endswith(" skill")]
def sizes(): return {m[1]: part_["size"] / 4 for part_ in given("context", 5) or [] if (m := re.search(r"""["']The skill ([\w:.-]+), """, part_.get("head", "")))}  # once a model read it
@draws("skills")
@completes("skill")
def _(word): return [[name, about] for name, (_, about, _) in known().items()]
@draws("brings")
def _(below, name): return [f"/{name} is a skill, written ", f"${name}"] if name in known() else below()

class Skills(Sheet):
  empty, hint = "Looking for skills", "Search skills by name or by what they are for"
  tells = 4
  def counts(self): return [(f"{n} on", "dim")] if (n := len(on_())) else []
  def rows(self):
    reads, tokens, made, group, long_ = on_(), sizes(), [], None, max(map(len, known()), default=0)
    wide = min(long_, 26, me.width // 3)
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

@draws("talk")
def _(below, s):
  """The question which functions it keeps shows while the agent looks, and then what it kept stands alone."""
  a = s.to == "itself" and s.talk.acts.get(s.of)
  if not a or not a.words[2].startswith(("You built these for yourself, ", "You kept these functions ")): return below()
  return None if s.own or a.end else column("", text(*shine("Looking at which of its functions to keep or to mend"), left=2, inset=2, cut=True))
@draws("told")
def _(below, s):
  """What an agent kept by itself, with the way back until it is dropped."""
  if s.who != "skills": return below()
  if s.text[:5] in ("Mende", "Took ") and not s.of: s.text, _, s.of = s.text.rpartition("\n")  # where its form before lies
  s.sign, kept, folder = "done", s.text[:5] == "Kept ", re.split(": |\n", s.text)[-1]
  gone = not (kept or s.of) or any(getattr(one, "sort", "") == "told" and one.row > s.row and (one.text.startswith(f"Dropped {folder.split('/')[-1]}") or not kept and one.text[:5] == "Took " and one.of == s.of) for one in s.talk.log)
  return show("note", s) if gone else column(show("note", s), text((" undo ", "accent", f"unkeep {folder}" if kept else f"unmend {folder} < {s.of}"), left=4))
press("unkeep", tip="it goes out of use, and lies in the folder dropped of furb", acts=True)(lambda folder: run("await drop_function({folder})", folder=folder, says="Drop that function"))
press("unmend", tip="it is again as it was before this change", acts=True)(lambda both: run("await unmend_function({folder}, {before})", folder=(at := both.split(" < "))[0], before=at[1], says="Take that change back"))
