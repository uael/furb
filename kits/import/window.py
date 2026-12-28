"""import in the window: /import shows what other programs hold in this project, imports it and undoes that."""

def here(): return view.talk.state.get("cwd") or me.folder
class Import(Sheet):
  empty = "Nothing to import from other programs in this folder"
  def rows(self):
    got = look("import", "found", here(), {k["key"]: k["value"] for k in me.settings if k["key"] in ("kits.memory.files", "kits.mcp.servers")})
    talks_ = look("import", "sessions", here(), every=60)
    if got is None or talks_ is None: return [item("", shine("Looking for what other programs left here"))]
    made, ask_ = [], f"This project has {got['judge']} for other programs. Propose what furb should do in their place, with $import-project."
    for p in got["those"]: made.append(item(p["id"], p["title"], ("imported", "accent") if p["taken"] else "", [("enter", "undo" if p["taken"] else "import", lambda p=p: self.changes(p))], [text((p["why"], "dim")), text(*code("\n".join(p["shows"]), "diff"))]))
    if got["servers"]: made.append(item("servers", "MCP servers in " + got["servers"], ("needs the kit mcp", "dim"), [("enter", "put its install command into the input", lambda: (self.ends(), emit("edited", "/install uael/furb-mcp")))]))
    if got["judge"]: made.append(item("judge", got["judge"].capitalize(), ("the agent can look at these", "dim"), [("enter", "put a message to the agent into the input", lambda: (self.ends(), emit("edited", ask_)))]))
    if talks_: made.append(item("", ("Claude Code sessions", "bold")))
    for id, title, last, at in talks_:
      to = (me.notes.get("import.from") or {}).get(id)
      does = [("enter", "open", lambda to=to: (setattr(keys, "on", ""), goes_to(to))), ("d", "remove it", lambda to=to, title=title: self.asks(f"Remove {title}, with all that was said there? Its files go to the trash", lambda _: send("remove", to)))] if to in stands else [("enter", "continue it here", lambda id=id, title=title: self.brings(id, title))]
      made.append(item(id, title, ("imported", "accent") if to in stands else (clock(at), "dim"), does, [text((last, "dim"))], last))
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
  """Import your setup from Claude Code, Cursor and others: rules, MCP servers and sessions."""
  show_view("Import")
