"""import in the window: /import shows what other programs hold in this project, and takes it over and back."""

def here(): return view.talk.state.get("cwd") or me.folder
class Import(Sheet):
  empty = "No other program holds something in this folder"
  def rows(self):
    got = look("import", "found", here(), {k["key"]: k["value"] for k in me.settings if k["key"] in ("kits.memory.files", "kits.mcp.servers")})
    talks_ = look("import", "sessions", here(), every=60)
    if got is None or talks_ is None: return [item("", shine("Looking at what other programs hold here"))]
    made, ask_ = [], f"This project holds for other programs: {got['judge']}. Propose what furb should do in their place, as $import-project says."
    for p in got["those"]: made.append(item(p["id"], p["title"], ("taken", "accent") if p["taken"] else "", [("enter", "take it back" if p["taken"] else "take it", lambda p=p: self.changes(p))], [text((p["why"], "dim")), text(*code("\n".join(p["shows"]), "diff"))]))
    if got["servers"]: made.append(item("servers", "Servers of MCP in " + got["servers"], ("the kit mcp takes them", "dim"), [("enter", "write its install", lambda: (self.ends(), emit("edited", "/install uael/furb-mcp")))]))
    if got["judge"]: made.append(item("judge", got["judge"].capitalize(), ("an agent judges them", "dim"), [("enter", "write to it", lambda: (self.ends(), emit("edited", ask_)))]))
    if talks_: made.append(item("", ("Sessions of Claude Code", "bold")))
    for id, title, last, at in talks_:
      to = (me.notes.get("import.from") or {}).get(id)
      does = [("enter", "go there", lambda to=to: (setattr(keys, "on", ""), goes_to(to))), ("d", "take it back", lambda to=to: send("remove", to))] if to in stands else [("enter", "go on with it here", lambda id=id, title=title: self.brings(id, title))]
      made.append(item(id, title, ("taken", "accent") if to in stands else (clock(at), "dim"), does, [text((last, "dim"))], last))
    return made
  def changes(self, p):
    def comes(got, why):
      me.did = me.now
      if why: notice(why, "bad", 30)
    run("await undo_import({id})" if p["taken"] else "await take_import({id})", then=comes, id=p["id"])
  def brings(self, id, title):
    def begun(got, why):
      if why: return notice(why, "bad", 30)
      me.notes["import.from"] = now_ = {**(me.notes.get("import.from") or {}), id: got["id"]}
      send("note", "", name="import.from", value=now_)
      goes_to(got["id"])
      run("await import_session({id})", to=got["id"], id=id)
    keys.on = ""
    send("begin", "", then=begun, folder=here(), name=short(title, 40))
@command
def import_():
  """Take over what another program holds in this project, a session of Claude Code too, and take it back."""
  show_view("Import")
