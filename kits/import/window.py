"""import in the window: /import shows what other programs hold in this project, imports it and undoes that."""

def here(): return view.talk.state.get("cwd") or me.folder
def turns_on(key):
  """Where he has it off, and never in the file that his project shares: there it is on for him alone."""
  file = next((k["file"][0] for k in me.settings if k["key"] == key and k.get("file")), "")
  send("set", name=key, value=True, place="private") if "/.furb/furb.toml" in file else presses(f"sets {key} yes")
class Import(Sheet):
  goes = None  # what he takes or takes back just now, and how it stands then
  def rows(self):
    got = me.settings and look("import", "found", here(), {k["key"]: k["value"] for k in me.settings if k["key"] in ("kits.rules.files", "kits.mcp.servers")})
    talks_ = look("import", "sessions", here(), every=60)
    if not got or talks_ is None: return [item("no", "Nothing comes while this session can't go on", below=[text((knows("why"), "dim"))]) if knows("does") == "halted" else item("", shine("Looking for what other programs left here"))]
    made = []
    for p in got["those"]:
      if self.goes == (p["id"], p["taken"]): self.goes = None
      does, so = (("enter", "undo" if p["taken"] else "import", lambda p=p: self.changes(p)), ("imported", "accent") if p["taken"] else "") if not self.goes or self.goes[0] != p["id"] else (("enter", "", lambda: None), ("importing" if self.goes[1] else "undoing", "dim"))
      made.append(item(p["id"], p["title"], so, [does], [text((p["why"], "dim")), text(*code("\n".join(p["shows"]), "diff"))]))
    if got["servers"]:
      mcp = me.kits.get("mcp"); on = mcp and setting("kits.mcp.on")  # here, since a kit is on in the window while one session has it
      said, *does = (("in use here", "accent"), ("enter", "see them", lambda: show_view("Servers"))) if on else (("off", "dim"), ("enter", "turn the kit mcp on", lambda: turns_on("kits.mcp.on"))) if mcp else (("add", "accent"), ("enter", "add the kit mcp", lambda: presses("takes mcp"))) if setting("kits.store.on") else (("needs the kit mcp", "dim"), ("enter", "turn the kit store on, which adds it", lambda: turns_on("kits.store.on")))
      made.append(item("servers", "MCP servers in " + got["servers"], said, does, [text(("The kit mcp reads them where they stand, so what you change there holds here too." if on else "Agents can use them once the kit mcp is on.", "dim"))]))
    made.append(item("ready", "Set up this project for furb", ("the agent suggests skills, you choose", "dim"), [("enter", "begin", lambda: (self.ends(), send("say", text="Set up this project for furb, with $import-project")))], [text((f"It reads documents, scripts, build and tests{', and what is here for other tools: ' * bool(got['judge'])}{got['judge']}. Then it makes the skills that you choose.", "dim"))]))
    if talks_: made.append(item("", ("Claude Code sessions", "bold")))
    for id, title, last, at in talks_:
      to = (me.notes.get("import.from") or {}).get(id)
      does = [("enter", "open", lambda to=to: (setattr(keys, "on", ""), goes_to(to))), ("d", "remove it", lambda to=to, title=title: self.asks(f"Remove {title}, with all that was said there? Its files go to the trash", lambda _: send("remove", to)))] if to in stands else [("enter", "continue it here", lambda id=id, title=title: self.brings(id, title))]
      made.append(item(id, title, ("imported", "accent") if to in stands else (clock(at), "dim"), does, [text((last, "dim"))], last))
    return made
  def changes(self, p):
    self.goes = p["id"], not p["taken"]  # a second enter would ask for the same again
    def comes(got, why):
      me.did = me.now
      if why: self.goes = None; notice(why, "bad", 30)
    run("await undo_import({id})" if p["taken"] else "await take_import({id})", then=comes, id=p["id"])
  def brings(self, id, title):
    def begun(got, why):
      if why: return notice(why, "bad", 30)
      me.notes["import.from"] = now_ = {**(me.notes.get("import.from") or {}), id: got["id"]}
      send("note", "", name="import.from", value=now_)
      goes_to(got["id"])
      run("await import_session({id})", to=got["id"], id=id)
    keys.on = ""
    send("begin", "", then=begun, folder=here(), name=f"{short(title, 40).replace('@', ' ')}@{(stands.get(view.id) or {}).get('at', '')}".removesuffix("@"))
@command
def import_():
  """Import your setup from Claude Code, Cursor and others, and set up this project for furb."""
  show_view("Import")
