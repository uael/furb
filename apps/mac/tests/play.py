"""What a person does in the real app, behind all windows: python3 -B apps/mac/tests/play.py [--built APP] [FURB [NAME ..]]

With no FURB it is target/debug/furb. Each play says steps of Try.swift, and holds the app to what a reader of the screen then finds in it.
check/door.py shuts the windows of a Mac, so only its furb stands behind it."""
import os, pathlib, re, subprocess, sys, tempfile, time

ROOT, words = pathlib.Path(__file__).resolve().parents[3], sys.argv[1:]
KEPT = tempfile.TemporaryDirectory()
AT = pathlib.Path(words.pop(0) if words[:1] == ["--built"] and words.pop(0) else KEPT.name)
FURB, NAMES = ROOT / (words[0] if words else "target/debug/furb"), words[1:]
if AT == pathlib.Path(KEPT.name): subprocess.run([sys.executable, "-B", ROOT / "release/make.py", "app", AT, "-Onone", "-D", "TRY"], check=True)
APP = AT / "furb.app/Contents/MacOS/furb-macos"
HOME = f"""mkdir $HOME/h $HOME/shop; cd $HOME/shop
printf 'model = "scripted/echo"\nkits.scripted.from = "{ROOT}/check/scripted"\n' > $HOME/h/furb.toml
printf '#!/bin/sh\nexport FURB_ROOT={ROOT} FURB_HOME=%s/h FURB_INTERPRETER=%s/.cache/furb/interpreter; exec {FURB} "$@"\n' $HOME $HOME > $HOME/furb; chmod +x $HOME/furb
(for one in one two long; do $HOME/furb begin $one; done; for n in $(seq 90); do $HOME/furb run long "say('row $n ' + 'of a long talk ' * 20)"; done) > /dev/null && echo $HOME && cat"""

red = []
def plays(what, session, *steps, wants=(), lacks=(), holds=None, furb=None, kills=False, bars="WhenScrolling"):
  if NAMES and not any(name in what for name in NAMES): return
  does = pathlib.Path(KEPT.name, "does"); does.write_text("\n".join(["size 1100 800", *["until say('row 90"] * (session == "long"), *steps, "tells", "quit", ""]))
  app = subprocess.Popen([APP, "-ApplePersistenceIgnoreState", "YES", "-AppleShowScrollBars", bars, "-last", session], env={**os.environ, "FURB": furb or f"{home}/furb", "TRY_DOES": str(does)}, stdout=subprocess.PIPE, text=True)
  told = ""
  if kills:
    while "does tells" not in (line := app.stdout.readline()) and line: told += line
    subprocess.run(["pkill", "-9", "-P", str(app.pid)])
  try: told += app.communicate(timeout=90)[0]
  except subprocess.TimeoutExpired: app.kill(); told += "it never ended"
  end = told.rpartition("does tells")[2]
  wrong = [f"no {one}" for one in wants if one not in end] + [f"still {one}" for one in lacks if one in end] + [f"its end was {app.returncode}"] * (app.returncode != 0)
  if holds and not wrong and (why := holds(told)): wrong.append(f"wrong is {why}")
  if wrong: red.append(f"1 client app.{what}: {wrong}")  # so check/reds.py knows whose it is
  print("RED:" if wrong else "holds:", what, *[f"\n{wrong}, and there stood\n{told}"] * bool(wrong), flush=True)

door = subprocess.Popen([sys.executable, "-B", ROOT / "check/door.py", "sh", "-c", HOME], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
home = door.stdout.readline().strip() or sys.exit("no furb began behind the door")
plays("he types, and the answer stands there, for his ears too", "one", "until What should we", "type Paint the café", "key enter", 'until "Paint the café" @2', 'until AXTextArea "Message one')
plays("what an input method composes is his once it is whole, and cmd+q keeps it", "one", "until Message one", "marks にほ", "puts 日本", "wait 0.5", "tells", "draws", "type  and more", "until and more", "menu Quit furb", wants=['"日本"'], lacks=["にほ"])
plays("the next start shows it, cmd+z brings it back once he wrote over it, and leaves it alone in another session", "one", "until and more", "key cmd+a", "type Else", 'until "Else', "key cmd+z", "until and more", "key cmd+z", "wait 0.5", "until 日本 and more", "type , too", "click 60 118", "until What should we", "key cmd+z", "wait 0.5", lacks=["and more"])
plays("a file that he drops stands in his message, though he types", "two", "until What should we", f"board {ROOT}/README.md", "strikes z", "drop 700 300", "until README.md")
plays("a question in a notice is answered there, and the field is as high as his words", "two", "until README.md", "focus ", "press key ctrl+y", "key cmd+a", 'type print(await ask(bool, "Ship it?", "@people"))', "key enter", "until two asks you", "answers Ship it?|Yes", "until Done", "type a", *["key shift+enter"] * 4, "key cmd+a", "type b", "wait 0.5", lacks=["asks you"], holds=lambda told: None if 'Ship it? | ["Yes", "No"]' in told and re.search('AXTextArea "b".* [12]\\d\n', told) else told)
plays("a newer furb keeps what he reads and what he writes", "long", "type half a word", "wheel 2500", "wait 1", "press key f7", "watch 6", "until half a word", wants=["half a word"], holds=lambda told: None if re.search("reads moved [0-2] points", told) else re.findall("reads moved.*", told))
plays("a window whose furb was killed says so, and enter begins it again", "one", "until , too", "tells", "until furb ended", "key enter", "until , too", kills=True)
def stands(told, words, nth=0):
  """Where these words stand in the window at each look, as x, y, width and height."""
  return [[*map(int, at)] for look in told.split("does tells")[1:] for at in re.findall(rf'"{words}.*" @(\S+) (\S+) (\S+) (\S+)', look)[nth:nth + 1]]
def read_best(told):
  row, said, sends, answer = (stands(told, words, nth) for words, nth in (("row 90", 0), ("Paint the café", 0), ("Send", 0), ("Paint the café", 1)))
  if not all(one[2] < 620 if n == 0 else 620 < one[2] < 640 for n, one in enumerate(row)): return f"how wide lines are: {row}"
  if any(abs(his[0] + his[2] + 14 - at[0] - at[2] - 16) > 3 for his, at in zip(said, sends)): return f"the edge of what he said beside that of the input: {said} {sends}"
  if any(not (0 < at[1] - his[1] - his[3] < 50 and 0 < at[1] < 800) for his, at in zip(said, answer)): return f"how far the answer stands from his words: {said} {answer}"
def keeps(told):
  looks = [{n: at for n in range(1, 91) for at in stands("does tells" + look, f"row {n} ")} for look in told.split("does tells")[1:]]
  first = min((n for n, at in looks[0].items() if at[1] + at[3] > 56), default=0)
  if not first: return "that no row stands in sight"
  tops = [max(look[first][1], 50) for look in looks]
  if max(tops) - min(tops) > 25 or tops[0] > 300: return f"where row {first} went: {[look[first] for look in looks]}"
sizes = [step for wide in (640, 1400, 2200) for step in (f"size {wide} 800", "wait 1", "tells")]
for bars in "WhenScrolling", "Always":
  plays(f"a new size keeps the line that he reads, with bars {bars}", "long", "wheel 3000", "wait 1", "tells", *sizes, holds=keeps, bars=bars)
plays("he comes back to where he read, and it stands still", "long", "press key ctrl+end", "wait 0.5", "wheel 2000", "wait 0.5", "tells", "click 60 118", "until Ship it?", "press back", "until say('row 74", "tells", "wait 1", holds=keeps)
plays("his lines are as wide as they are read best", "long", "key cmd+a", "type Paint the café", "key enter", "until Done", "wait 1", *sizes, holds=read_best)
plays("he goes up by a line while words come, and is not brought back", "long", "press key ctrl+y", "key cmd+a", 'type say("more 2"); [bash("sleep 2") for _ in "abcd"]; await bash("sleep 4"); say(f"more {6}"); await bash("sleep 2")', "key enter", "until more 2", "wait 1", "wheel 60", "wait 0.2", "tells", "until more 6", "tells", "press key ctrl+y", holds=keeps)
plays("he turns a page up, and a press leads back to what came below", "long", "press key ctrl+y", "key cmd+a", 'type for n in range(60): await bash("sleep 1"); say(f"word{n}")', "key enter", "until word3", "key pageup", "until New below", "click New below", "wait 1", lacks=["New below", "To the end"])
plays("ctrl+cmd+i takes away what stands beside the talk and brings it back, and a row that a search moved shows what changes in it", "one", "until % of 200k", "key ctrl+cmd+i", "wait 1", "tells", "key ctrl+cmd+i", 'until "Context"', "press orders /config", "until Motion", "wait 1", "type agent", "wait 1", "press key tab", "until kits.agents.deep", "until kits.compact.shown", "press key esc", "press key esc", holds=lambda told: told if '"Context"' in told.split("does tells")[1].split("\ndoes ")[0] else None)
plays("a session that is gone gives the one in which he spoke last", "gone", "until lost furb", "key enter", "until Paint the café", lacks=["lost furb"])
plays("with no furb it says which one is not there", "one", "until /nowhere/furb", furb="/nowhere/furb")
door.stdin.close()
door.wait()
print(*red, sep="\n")
sys.exit(bool(red))
