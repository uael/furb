"""What the kit import holds, each with its planted fault"""
import json, os, pathlib, subprocess, sys
from kit import prove

ASKS = "import json, sys\nsys.path.insert(0, sys.argv[1])\nimport look, talks\nprint(json.dumps({**vars(look), **vars(talks)}[sys.argv[2]](*json.loads(sys.argv[3]))))"
def asks(w, name, *words):
  """What a function of this kit gives, on the Python of a Mac."""
  python = "/usr/bin/python3" if os.path.exists("/usr/bin/python3") else sys.executable
  got = subprocess.run([python, "-B", "-c", ASKS, w.kits["import"], name, json.dumps(words)], cwd=w.folder, env=w.env | {"HOME": str(w.folder / "home")}, capture_output=True, text=True)
  return json.loads(got.stdout) if got.returncode == 0 else got.stderr.splitlines()[-1]
def rows(*said):
  """A session as Claude Code writes it: each row as (type, content, what else it has)."""
  return "".join(json.dumps({"type": kind, "uuid": f"u{n}", "parentUuid": f"u{n - 1}" if n else None, "timestamp": f"2026-12-20T10:{n:02}:00Z", "message": {"role": kind, "id": more.get("reply", f"m{n}"), "content": content}, **more}) + "\n" for n, (kind, content, more) in enumerate((*one, {})[:3] for one in said))
def uses(id, name, **given): return "assistant", [{"type": "tool_use", "id": id, "name": name, "input": given}]
def gives(id, text, wrong=False): return "user", [{"type": "tool_result", "tool_use_id": id, "content": text, "is_error": wrong}]
def says(text): return "assistant", [{"type": "text", "text": text}]
def talk(w, *said):
  folder = str(w.folder.resolve())
  w.put("home/.claude/projects/" + "".join(one if one.isalnum() else "-" for one in folder) + "/3f2a.jsonl", rows(*said))
  return asks(w, "talk", folder, "3f2a")

def his(w):
  """What the person said stands in his name, and what a program wrote under it does not"""
  got = talk(w, ("user", "Add up <system-reminder>secretly</system-reminder>"), ("user", "Caveat of a program", {"isMeta": True}), ("user", "<command-name>/clear</command-name>"), uses("a", "Edit", file_path="/x/sum.py"), gives("a", "The user does not want this. the user said:\nNot this file", True), ("attachment", "", {"attachment": {"type": "queued_command", "prompt": "And March too"}}), says("Done"))
  text = "\n".join(got["parts"])
  assert text.count("## him") == 4 and "Add up" in text and "/clear" in text and "Not this file" in text and "And March too" in text, text
  assert "secretly" not in text and "Caveat" not in text and "changed /x" not in text, text
def left(w):
  """What he left by going back is not in it, and what ran side by side is"""
  got = talk(w, ("user", "First"), says("I go left"), ("user", "Go right", {"parentUuid": "u0"}), (*uses("a", "Bash", command="one"), {"reply": "m"}), (*uses("b", "Bash", command="two"), {"reply": "m"}), (*gives("a", "1"), {"parentUuid": "u3"}), (*gives("b", "2"), {"parentUuid": "u4"}), says("Right"))
  assert "I go left" not in str(got["parts"]) and "the last `two`" in str(got["parts"])
def long(w):
  """Of a long one his words come first, the newest summary stands whole, and lines name the rest"""
  got = talk(w, ("user", "Long ago"), says("old " * 9000), ("user", "It was about a door", {"isCompactSummary": True}), *[one for n in range(20) for one in (("user", f"Wish {n}"), says("word " * 1500))], ("user", "Go on"))
  text = "\n".join(got["parts"])
  assert all(f"Wish {n}\n" in text for n in range(20)) and "It was about a door" in text and "more in the lines" in text and len(text) < 105_000 and max(map(len, got["parts"])) < 40_000, len(text)
  assert "no answer yet" in got["parts"][-1], got["parts"][-1]
  assert "old " * 8999 in (w.folder / "home/project/from/3f2a.md").read_text()
  parts = talk(w, ("user", "word " * 12_000))["parts"]
  assert "".join(parts).count("word") >= 12_000 and max(map(len, parts)) < 40_000, [*map(len, parts)]

HELD = {"kits.rules.files": ["AGENTS.md"], "kits.mcp.servers": {}, "kits.mcp.on": False, "kits.rules.on": True}
def back(w):
  """An import can be taken back, one of 0.5.0 too, and what somebody changed since stays"""
  w.put(".cursor/mcp.json", '{"mcpServers": {"red": {"command": "red", "env": {"KEY": "abc123"}}, "two": {"command": ["two", "x"]},}} // mine')
  found = asks(w, "found", ".", HELD)
  assert "with KEY" in str(found["those"][0]["shows"]) and "abc123" not in str(found["those"][0]["shows"]), found
  now = {**HELD, **asks(w, "take", ".", ".cursor/mcp.json", HELD, [])["sets"]}
  assert now["kits.mcp.servers"] == {"red": {"command": "red", "env": {"KEY": "abc123"}}, "two": {"command": "two", "args": ["x"]}} and now["kits.mcp.on"]
  now["kits.mcp.servers"]["own"] = {"url": "x"}
  assert (got := asks(w, "undo", ".", ".cursor/mcp.json", now, [*now])["sets"]) == {"kits.mcp.servers": {"own": {"url": "x"}}, "kits.mcp.on": None}, got
  asks(w, "take", ".", ".cursor/mcp.json", HELD, [])
  assert asks(w, "undo", ".", ".cursor/mcp.json", {"kits.rules.files": []}, [])["sets"] == {}  # the kit mcp is gone
  w.put("home/project/import.json", json.dumps({"taken": {"rules": {"title": "Rules", "sets": {"kits.memory.files": [".cursorrules"]}, "had": {"kits.memory.files": ["AGENTS.md"]}}}}))
  assert (got := asks(w, "undo", ".", "rules", {**HELD, "kits.rules.files": ["AGENTS.md", ".cursorrules", "HOUSE.md"]}, [*HELD]))["sets"] == {"kits.rules.files": ["AGENTS.md", "HOUSE.md"]}, got
def lines(w):
  """An import turns on the kit that it needs, where he has it off too, and copies nothing that another file says. Taken back, his file for the folder is as it was"""
  his, own = {"kits.mcp.on": False, "kits.rules.on": False, "kits.mcp.servers": {"red": {"command": "red"}}}, {}
  def stands(key):
    said = [file[key] for file in (HELD, his, own) if key in file]
    return {name: one for each in said for name, one in each.items()} if key == "kits.mcp.servers" else said[-1]
  def furb(line):
    if line["do"] != "set": return {"keys": [{"key": key, "value": stands(key), "file": ["/h/projects/2d4010cf0a42/furb.toml" if key in own else "/h/furb.toml", 1]} for key in HELD]}
    own.update({line["name"]: line["value"]})
    if line["value"] is None: del own[line["name"]]
    return {"value": stands(line["name"])}
  w.furb = furb
  for path, key in ("cursor", "mcpServers"), ("vscode", "servers"): w.put(f".{path}/mcp.json", json.dumps({key: {path: {"command": path}}}))
  w.put(".cursorrules", "Be kind")
  for had, undone in ({}, ("rules", ".vscode/mcp.json", ".cursor/mcp.json")), ({"kits.rules.files": ["HOUSE.md"], "kits.mcp.servers": {"blue": {"url": "b"}}, "kits.rules.on": False}, (".cursor/mcp.json", ".vscode/mcp.json", "rules")):
    own.update(had)
    for id in ".cursor/mcp.json", ".vscode/mcp.json", "rules": w.go(f"/# @ada\nawait take_import({id!r})")
    assert own == {"kits.mcp.servers": {**had.get("kits.mcp.servers", {}), **{path: {"command": path} for path in ("cursor", "vscode")}}, "kits.mcp.on": True, "kits.rules.files": [*had.get("kits.rules.files", ["AGENTS.md"]), ".cursorrules"], **{key: True for key in ["kits.rules.on"] if key in his}}, own
    his["kits.rules.files"] = ["AGENTS.md", "docs/rules.md"]  # what the project says from now on
    for n, id in enumerate(undone):
      w.go(f"/# @ada\nawait undo_import({id!r})")
      assert own.get("kits.mcp.on") == ("mcp" in str(undone[n + 1:]) or None), (id, own)
    assert own == had, (undone, own)
    del his["kits.rules.files"]
    his.pop("kits.rules.on", 0)  # then it is on for him, and off in this folder alone
def lacks(w):
  """Servers of MCP that no kit takes here are named by their file, those that another tool keeps at home too, for this folder or for all, and once a kit takes them they are proposed"""
  has = lambda: asks(w, "found", ".", {"kits.rules.files": []})["servers"]
  here = str(w.folder.resolve())
  one = {"red": {"command": "red"}}
  assert has() == "", has()
  for path, text in {"~/.codex/config.toml": '[projects."/x"]\ntrust_level = "trusted"\n[mcp_servers.red]\ncommand = "red"\n', "~/.claude.json": json.dumps({"projects": {here: {"mcpServers": one}}}), "~/.pi/agent/mcp.json": json.dumps({"mcpServers": one}), "~/.config/opencode/opencode.json": json.dumps({"mcp": one})}.items():
    at = path.replace("~", "home")
    w.put(at, text)
    assert has() == path, (path, has())
    (w.folder / at).unlink()
  for form in 'mcp_servers.red.command = "red"\n', 'mcp_servers = { red = { command = "red" } }\n', '[mcp_servers]\n# mine\nred.command = "red"\n', 'a = [\n  ["x"],\n  ["y"]\n]\nmcp_servers.red.command = "red"\n', "mcp_servers = {}\n", '[mcp_servers]\n\n[projects."/x"]\n', 'a = """\nmcp_servers.blue.command = "x"\n"""\n', '[x]\nmcp_servers.blue.command = "x"\n':
    w.put("home/.codex/config.toml", form)
    assert has() == "~/.codex/config.toml" * ("red" in form), (form, has())
  w.put("home/.claude.json", json.dumps({"projects": {"/other": {"mcpServers": one}}}))
  w.put("home/.config/opencode/opencode.json", '{"projects": ["a"]}')
  assert has() == "", has()
  w.put(".mcp.json", '{"mcpServers": {"red": {"command": "red"}}}')
  without, with_ = asks(w, "found", ".", {"kits.rules.files": []}), asks(w, "found", ".", HELD)
  assert without["servers"] == with_["servers"] == ".mcp.json", (without, with_)
  w.put(".cursor/mcp.json", json.dumps({"mcpServers": one}))
  without, with_ = asks(w, "found", ".", {"kits.rules.files": []}), asks(w, "found", ".", HELD)
  assert (without["servers"], len(without["those"])) == (".mcp.json, .cursor/mcp.json", 0) and (with_["servers"], len(with_["those"])) == (".mcp.json", 1), (without, with_)
def person(w):
  """What an agent writes is no word of a person, whatever its first line says. His own brings a session into a folder with a quote in its name"""
  (w.folder / "it's").mkdir()
  w.go("me.cwd = \"it's\"")
  for says in "", "# @ada\n": assert "Only a person" in (got := w.go(says + "await take_import('rules')")), got
  assert "has no session 3f2a of this folder" in (got := w.go("/# @ada\nawait import_session('3f2a')")), got

if __name__ == "__main__":
  prove(str(pathlib.Path(__file__).resolve().parent), {
    his: ('row.get("isMeta") or', ""),
    left: ("if id in on]", "]"),
    long: [('("him", 0.4, 10), ', ""), ("|[\\s\\S]{1,36000}", "|[\\s\\S]+")],
    back: [("if value != new.get(key)", "if False"), ("if name not in held: continue", "pass"), ("kits.memory.", "-"), ('one.get("had", {})', "{}"), ('m[1] or ""', "m[0]")],
    lines: [(', "kits.rules.on": True', ""), ("if rest.get(name) != one", ""), ("not in (None, rest)", "is not None"), ("elif name not in others:", "else:"), ("left if his or left != was else None", "left"), ("name in own])", "False])")],
    lacks: [('{} if "kits.mcp.servers" in held else', ""), ("os.path.expanduser(path)", "path"), ("each.get(os.path.realpath(folder))", "[*each.values()][0]"), ("isinstance(each, dict)", "each"), ("return tomllib.loads(text)", "return {}")],
    person: [('hand.get()[:1] != "@"', "False"), ('shlex.join(["python3", "-B", f"{folder}/talks.py", me.cwd, id])', """f"python3 -B '{folder}/talks.py' '{me.cwd}' '{id}'\"""")],
  })
