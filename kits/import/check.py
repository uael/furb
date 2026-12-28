"""What the kit import holds, each with its planted fault. In the folder of furb: PYTHONPATH=check python kits/import/check.py. Its story stands in check/stories.toml"""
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

HELD = {"kits.memory.files": ["AGENTS.md"], "kits.mcp.servers": {}, "kits.mcp.on": False}
def back(w):
  """An import can be taken back, and what somebody changed since stays"""
  w.put(".cursor/mcp.json", '{"mcpServers": {"red": {"command": "red", "env": {"KEY": "abc123"}},}} // mine')
  found = asks(w, "found", ".", HELD)
  assert "with KEY" in str(found["those"][0]["shows"]) and "abc123" not in str(found["those"][0]["shows"]), found
  asks(w, "propose", "Blue", "since", {".agents/skills/a/SKILL.md": "one", ".agents/skills/b/SKILL.md": "two"}, {})
  now = {**HELD, **asks(w, "take", ".", ".cursor/mcp.json", HELD)["sets"]}
  assert now["kits.mcp.servers"] == {"red": {"command": "red", "env": {"KEY": "abc123"}}} and now["kits.mcp.on"]
  now["kits.mcp.servers"]["own"] = {"url": "x"}
  assert asks(w, "undo", ".", ".cursor/mcp.json", now)["sets"] == {"kits.mcp.servers": {"own": {"url": "x"}}, "kits.mcp.on": False}
  asks(w, "take", ".", ".cursor/mcp.json", HELD)
  assert asks(w, "undo", ".", ".cursor/mcp.json", {"kits.memory.files": []})["sets"] == {}  # the kit mcp is gone
  asks(w, "take", ".", "Blue", HELD)
  w.put(".agents/skills/b/SKILL.md", "mine")
  assert "so it stays: .agents/skills/b/SKILL.md" in asks(w, "undo", ".", "Blue", HELD)["says"]
  assert not (w.folder / ".agents/skills/a").exists() and (w.folder / ".agents/skills/b/SKILL.md").read_text() == "mine"
def lacks(w):
  """Servers of MCP that no kit takes here are named by their file, and once one takes them they are proposed"""
  w.put(".mcp.json", '{"mcpServers": {"red": {"command": "red"}}}')
  without, with_ = asks(w, "found", ".", {"kits.memory.files": []}), asks(w, "found", ".", HELD)
  assert without["servers"] == ".mcp.json" and with_["servers"] == "", (without, with_)
def inside(w):
  """An agent proposes files for skills and kits alone, and only a person takes them"""
  for path in ".agents/skills/a/../../../a", ".git/hooks/a": assert "writes only below" in asks(w, "propose", "x", "", {path: ""}, {}), path
def person(w):
  """What an agent writes is no word of a person, whatever its first line says"""
  w.furb = lambda line: {"keys": [], "wrong": []}
  for says in "", "# @ada\n": assert "Only a person" in (got := w.go(says + "await take_import('rules')")), got
  assert "Only a person" not in (got := w.go("/# @ada\nawait take_import('rules')"))
def yes(w):
  """What he takes says yes to what it writes into .furb, and never to what waited there before"""
  told, waits = [], [[".furb/furb.toml", 1, "nothing in it counts until you say yes to it by the setting trust"]]
  key = {"key": "kits.memory.files", "value": ["AGENTS.md"], "default": ["AGENTS.md"]}
  w.put(".cursorrules", "Use tabs")
  asks(w, "propose", "Blue", "since", {".furb/kits/blue/agent.py": "x = 1"}, {})
  for id, wrong, says in ("rules", [], False), ("Blue", waits, False), ("Blue", [], True):
    told.clear()
    w.furb = lambda line: told.append(line) or {"keys": [key], "wrong": wrong}
    w.go(f"/# @ada\nawait take_import({id!r})")
    assert ("trust" in str(told)) == says and (w.folder / ".furb/kits/blue").exists() == (id == "Blue"), (id, wrong, told)
    w.go(f"/# @ada\nawait undo_import({id!r})")
def named(w):
  """A session comes into a folder whose name has a sign of the shell"""
  (w.folder / "it's").mkdir()
  w.go("me.cwd = \"it's\"")
  assert "has no session 3f2a of this folder" in (got := w.go("/# @ada\nawait import_session('3f2a')")), got

if __name__ == "__main__":
  prove(str(pathlib.Path(__file__).resolve().parent), {
    his: ('row.get("isMeta") or', ""),
    left: ("if id in on]", "]"),
    long: [('("him", 0.4, 10), ', ""), ("range(0, len(text), 36_000)", "[0]")],
    back: [("if _text(at) != text: stays", "if False: stays"), ("if name not in held: continue", "pass")],
    lacks: ('if "kits.mcp.servers" not in held and', "if"),
    inside: ('or ".." in path.split("/")', ""),
    person: ('hand.get()[:1] != "@"', "False"),
    yes: [('got["writes"] and not waits', "not waits"), ('got["writes"] and not waits', 'got["writes"]')],
    named: ('shlex.join(["python3", "-B", f"{folder}/talks.py", me.cwd, id])', """f"python3 -B '{folder}/talks.py' '{me.cwd}' '{id}'\""""),
  })
