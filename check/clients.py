"""clients: does the client of each language in clients/ do what docs/drive.md shows?

uv run -q --no-project -p 3.14 python -B check/clients.py [python ts rust]    and how each planted fault shows

A person copies one file beside his program. So this takes the example out of the page, puts that file beside it, and plays it on a session whose model is a script. A second program says each other word of the client. All languages print the same, and each planted fault is a client that lacks one part."""
import os, pathlib, re, shutil, subprocess, sys, threading, time
import play

root, KEEPS = play.root, "/usr/bin/python3" if pathlib.Path("/usr/bin/python3").exists() else sys.executable  # 3.9 on a Mac, the oldest that the client names
MODEL = r"""
import re, time
def reply(ask):
  turns = [n for n, (name, _) in enumerate(ask["history"]) if name == "turn"]
  for name, text in ask["history"][turns[-2] if turns[1:] else 0:]:
    if name[:1] == "@" and "ask" not in name: yield f"work = bash('sleep 600')\nsay({'Done: ' + text!r})\nawait work\n"
    elif found := re.search(r"(?s)^(.*)\n\[.* waits for (.*)\]$", text):
      yield f"answer({dict(str=found[1], int=time.time_ns()).get(found[2], ['test_kill', 'test_walk'])!r}, {name!r})\n"
"""
FALL = """kill -9 $(lsof -t "$FURB_HOME/socket")\n"""
EXAMPLE = "test_kill\ntest_walk\nDone: Make the first one faster, and say when it is done\n"
OTHER = """beside
--key "é"
  and a second line
same newer
{refused}
first, then furb.Refused: the door is shut
look
lives
Ready?
Done: Hi
each row once, and none is missed
"""
PROGRAMS = {  # each other word of a client. With no furb it says so and ends
  "python": ("py", r"""
import os, sys, time
from furb import Fault, Session, sessions
try: sessions()
except OSError: sys.exit(print("told"))
one = Session.begin("other", "beside")
print(*[row["name"][:6] for row in sessions("other") if row["id"] == one.id])
print(one.ask('--key "é"\n  and a second line'))
first, same, other = (one.ask("How far?", "int", key) for key in "kkl")
print("same" if first == same else "another", "newer" if other > first else "older")
try: Session("nobody").say("x")
except Fault as why: print(why)
try: one.run("print('first'); raise Refused('the door is shut')")
except Fault as why: print(f"{why.printed.strip()}, then {str(why).splitlines()[-1]}")
one.watch().close()
print("look")
while not os.path.exists("looked"): time.sleep(0.05)
news, rows = one.watch(1), []
print(one.run("fell = await bash('sh ../fall.sh', ok=None); print('lives')").strip())
print(one.ask("Ready?"))
one.say("Hi")
for row in news:
  rows.append((row["row"], row.get("text", "")))
  if row.get("kind") == "say": break
print(row["words"][2])
print("each row once, and none is missed" if len({*rows}) == len(rows) and any(text[:6] == "Ready?" for _, text in rows) else rows)
"""),
  "ts": ("ts", r"""
import { existsSync } from "node:fs";
import { Session, sessions } from "./furb.ts";
await sessions().catch(() => { console.log("told"); process.exit(0); });
const one = await Session.begin("other", "beside");
console.log(...(await sessions("other")).filter((row) => row.id === one.id).map((row) => row.name.slice(0, 6)));
console.log(await one.ask('--key "é"\n  and a second line'));
const [first, same, other] = [await one.ask<number>("How far?", "int", "k"), await one.ask<number>("How far?", "int", "k"), await one.ask<number>("How far?", "int", "l")];
console.log(first === same ? "same" : "another", other > first ? "newer" : "older");
await new Session("nobody").say("x").catch((why) => console.log(why.message));
await one.run("print('first'); raise Refused('the door is shut')").catch((why) => console.log(`${why.printed.trim()}, then ${why.message.trim().split("\n").at(-1)}`));
await (await one.watch()).return(undefined);
console.log("look");
while (!existsSync("looked")) await new Promise((goes) => setTimeout(goes, 50));
const [news, rows] = [await one.watch(1), [] as string[]];
console.log((await one.run("fell = await bash('sh ../fall.sh', ok=None); print('lives')")).trim());
console.log(await one.ask("Ready?"));
await one.say("Hi");
for await (const row of news) {
  rows.push(`${row.row} ${row.text ?? ""}`);
  if (row.kind !== "say") continue;
  console.log(row.words[2]);
  break;
}
console.log(new Set(rows).size === rows.length && rows.some((row) => / Ready[?]/.test(row)) ? "each row once, and none is missed" : rows);
"""),
  "rust": ("rs", r"""
mod furb;
use furb::{Session, sessions};
use std::{path::Path, thread, time::Duration};
fn main() -> std::io::Result<()> {
  if sessions(None).is_err() { println!("told"); return Ok(()); }
  let one = Session::begin("other", "beside")?;
  for row in sessions(Some(Path::new("other")))? { if row["id"] == one.id.as_str() { println!("{}", &row["name"].as_str().unwrap()[..6]); } }
  println!("{}", one.ask::<String>("--key \"é\"\n  and a second line", "str", None)?);
  let how = |key| one.ask::<i64>("How far?", "int", Some(key));
  let (first, same, other) = (how("k")?, how("k")?, how("l")?);
  println!("{} {}", if first == same { "same" } else { "another" }, if other > first { "newer" } else { "older" });
  if let Err(why) = (Session { id: "nobody".into() }).say("x", None) { println!("{why}"); }
  if let Err(why) = one.run("print('first'); raise Refused('the door is shut')") {
    let fault = why.get_ref().and_then(|one| one.downcast_ref::<furb::Fault>()).unwrap();
    println!("{}, then {}", fault.printed.trim(), fault.why.lines().last().unwrap());
  }
  drop(one.watch(0)?);
  println!("look");
  while !Path::new("looked").exists() { thread::sleep(Duration::from_millis(50)); }
  let (news, mut rows) = (one.watch(1)?, Vec::new());
  println!("{}", one.run("fell = await bash('sh ../fall.sh', ok=None); print('lives')")?.trim());
  println!("{}", one.ask::<String>("Ready?", "str", None)?);
  one.say("Hi", None)?;
  for row in news {
    let row = row?;
    rows.push((row["row"].as_i64(), row["text"].as_str().is_some_and(|text| text.starts_with("Ready?"))));
    if row["kind"] == "say" { println!("{}", row["words"][2].as_str().unwrap()); break; }
  }
  let all = rows.len();
  rows.dedup();
  println!("{}", if rows.len() == all && rows.iter().any(|row| row.1) { "each row once, and none is missed" } else { "a row came twice, or never" });
  Ok(())
}
"""),
}
PLANTS = {  # what each client says in place of what, and which program shows it
  "a stop stops nothing": ("example", {"python": ('self.run("stop()")', "pass"), "ts": ('await this.run("stop()");', ""), "rust": ('self.run("stop()").map(drop)', "Ok(())")}),
  "the type is not said": ("other", {"python": ("type=type))", 'type="str"))'), "ts": ("{ text, type }", '{ text, type: "str" }'), "rust": ('"type": kind', '"type": kind.get(..0).map_or("str", |_| "str")')}),
  "a key is not said": ("other", {"python": ('"ask", self.id, key', '"ask", self.id, ""'), "ts": ('"ask", this.id, key', '"ask", this.id, ""'), "rust": ('given("ask", &self.id, key', 'given("ask", &self.id, key.filter(|_| false)')}),
  "a refusal is no error": ("other", {"python": ('raise Fault(what["why"], what.get("printed") or "")', 'kind = "kept"'), "ts": ('throw Object.assign(new Fault(what.why), { printed: what.printed ?? "" });', 'yield ["kept", what];'), "rust": ('return Err(io::Error::other(Fault { why: text("why"), printed: text("printed") }));', 'return Ok(json!(text("why")));')}),
  "what a program printed before it failed is lost": ("other", {"python": (', what.get("printed") or ""', ""), "ts": ('what.printed ?? ""', '""'), "rust": ('text("printed") }', 'String::new() }')}),
  "a watch that is closed goes on": ("other", {"python": ("finally: furb.kill()", "finally: globals()[id(furb)] = furb.stdin, furb.stdout; furb.stdin = furb.stdout = None; furb.wait = int"), "ts": ("furb.kill();", "furb.unref(); (furb.stdout as any).unref(); (furb.stdin as any).unref();"), "rust": ("drop(self.furb.kill().and_then(|()| self.furb.wait()));", "std::mem::forget(self.furb.stdin.take());")}),
  "a daemon that falls ends it": ("other", {"python": ("if furb.wait():", "if True:"), "ts": ("if (code) throw", "if (code !== 1) throw"), "rust": ("if !self.furb.wait()?.success()", "if self.furb.wait().is_ok()")}),
  "a watch begins again from now": ("other", {"python": ('line["after"] = row["row"]', "pass"), "ts": ("open.after = row.row;", ""), "rust": ('self.link.line["after"] = row["row"].clone();', "")}),
}
CARGO = "[package]\nname = \"clients\"\nversion = \"0.0.0\"\nedition = \"2024\"\n" + "".join(f"[[bin]]\nname = \"{name}\"\npath = \"{name}.rs\"\n" for name in ("example", "other")) + "[dependencies]\nserde = \"1\"\nserde_json = \"1\"\n[workspace]\n"

class Program:
  """A folder with a session, in which a person writes programs in one language."""
  def __init__(self, language):
    self.language, (self.end, other) = language, PROGRAMS[language]
    shown = re.findall(rf"(?ms)^```{language}\n(.*?)^```$", (root / "docs/drive.md").read_text())
    if len(shown) != 1: sys.exit(f"docs/drive.md shows {len(shown)} examples in {language}, and not 1")
    self.world = play.World()
    (self.world.model / "model.py").write_text(MODEL)
    self.at = self.world.folder
    (self.at / "other").mkdir()
    (self.at / "fall.sh").write_text(FALL)
    self.code = root / f"target/clients/{os.getpid()}" if language == "rust" else self.at  # beside the others, so what they need is built once
    self.code.mkdir(parents=True, exist_ok=True)
    for name, text in (("example", shown[0]), ("other", other)): (self.code / f"{name}.{self.end}").write_text(text)
    if language == "rust":
      (self.code / "Cargo.toml").write_text(CARGO)
      shutil.copy(root / "Cargo.lock", self.code)
  def runs(self, name, client, want, furb=play.FURB):
    """What is wrong with a program beside this text of the client: it stops at the first line that is not as it should be."""
    (self.code / f"furb.{self.end}").write_text(client)
    if self.language == "rust":
      built = subprocess.run(["cargo", "build", "-q", "--offline", "--target-dir", root / "target/clients/built", "--bin", name], cwd=self.code, capture_output=True, text=True)
      if built.returncode: return f"it does not build: {built.stderr[-1500:]}"
    words = {"python": [KEEPS, "-u", f"{name}.py"], "ts": ["node", f"{name}.ts"], "rust": [root / "target/clients/built/debug" / name]}[self.language]
    self.open, out = None, ""
    with open(self.at / "why", "w+") as why, subprocess.Popen(words, cwd=self.at, env={**self.world.env, "FURB": str(furb)}, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=why, text=True) as ran:
      (late := threading.Timer(30 * self.world.pace, ran.kill)).start()
      for text in ran.stdout:
        if text == "look\n":  # it closed a watch and waits, so no link of it is open
          time.sleep(0.3)
          rows = [row.split() for row in subprocess.run(["ps", "-axo", "ppid=,args="], capture_output=True, text=True).stdout.splitlines()]
          self.open = sum(row[0] == str(ran.pid) and row[-1] == "link" for row in rows)
          (self.at / "looked").touch()
        out += text
        if self.open or not want.startswith(out): ran.kill()
      late.cancel()
      ended = ran.wait()
      (self.at / "looked").unlink(missing_ok=True)
      why.seek(0)
      if self.open: return "a watch that was closed goes on"
      return "" if out == want and not ended else f"it prints {out!r} and not {want!r}, exit {ended} {why.read()[-900:]}"
  def furb(self, *words): return subprocess.run([play.FURB, *words], cwd=self.at, env=self.world.env, capture_output=True, text=True)
  def example(self, client):
    """What is wrong with the example of the page beside this client."""
    if wrong := self.runs("example", client, EXAMPLE): return wrong
    end = time.monotonic() + 5
    while (left := "sleep 600" in self.furb("sessions", "--json", "--in", ".").stdout) and time.monotonic() < end: time.sleep(0.1)
    return left and "after its stop a command goes on"
  def other(self, client): return self.runs("other", client, OTHER.format(refused=self.furb("say", "nobody", "x").stderr.strip().removeprefix("furb: ")))
  def gone(self, client): return self.runs("other", client, "told\n", "/no/such/furb")

def judge(language):
  """What is wrong with one language, each in a sentence."""
  place, client = Program(language), (root / f"clients/furb.{PROGRAMS[language][0]}").read_text()
  try:
    if wrong := [told for told in (place.example(client), place.other(client), place.gone(client)) if told]: return wrong
    for name, (program, words) in PLANTS.items():
      old, new = words[language]
      if client.count(old) != 1: wrong.append(f"a planted fault finds its words {client.count(old)} times: {name}")
      elif not (seen := getattr(place, program)(client.replace(old, new))): wrong.append(f"a planted fault is not seen: {name}")
      elif "does not build" in seen: wrong.append(f"{name}: {seen}")
      else: print(f"{language}: {name}: {' '.join(seen.split())[:240]}")
    return wrong
  finally:
    place.world.end()
    if language == "rust": shutil.rmtree(place.code)

if __name__ == "__main__":
  faults = [f"{language}: {told}" for language in sys.argv[1:] or PROGRAMS for told in judge(language)]
  print(*[f"FAULT {told}" for told in faults] or [f"{' '.join(sys.argv[1:] or PROGRAMS)}: it does what the page shows, and each planted fault is seen"], sep="\n")
  sys.exit(bool(faults))
