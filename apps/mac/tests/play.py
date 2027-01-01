"""What a person does in the real app, behind all windows: python3 -B apps/mac/tests/play.py APP [FURB [NAME ..]], with the APP of `release/make.py app APP -Onone -D TRY`

Only its furb stands behind check/door.py, which shuts windows."""
import concurrent.futures, os, pathlib, re, subprocess, sys, tempfile

ROOT, words = pathlib.Path(__file__).resolve().parents[3], sys.argv[1:]
APP, FURB, NAMES = pathlib.Path(words[0], "furb.app/Contents/MacOS/furb-macos").resolve(), ROOT / (words[1:] or ["target/debug/furb"])[0], words[2:]
KEPT = tempfile.TemporaryDirectory()
HOME = f"""mkdir $HOME/h $HOME/shop; cd $HOME/shop
printf 'model = "scripted/echo"\nkits.scripted.from = "{ROOT}/check/scripted"\n' > $HOME/h/furb.toml
echo > $HOME/open; printf '#!/bin/sh\nexport PATH=%s:$PATH FURB_ROOT={ROOT} FURB_HOME=%s/h FURB_INTERPRETER=%s/.cache/furb/interpreter; exec {FURB} "$@"\n' $HOME $HOME $HOME > $HOME/furb; chmod +x $HOME/furb $HOME/open  # no try opens a program of this Mac
(for one in one two empty long wide tall; do $HOME/furb begin $one; done; for one in long wide tall; do $HOME/furb run $one "for n in range(1, 91): say(f'row {{n}} ' + 'of a long talk ' * 20)" & done; wait) > /dev/null && echo $HOME && cat"""

red, lines = [], {}
def runs(*code): return "type ```", *(step for one in code for step in ("key shift+enter", "type " + one)), "key shift+enter", "type ```", "key enter"
def later(what, session, *steps, **how):
  """Goes on from the play before it in its session, beside other sessions."""
  lines.setdefault(session, []).append(lambda: plays(what, session, *steps, **how))
def plays(what, session, *steps, wants=(), lacks=(), holds=None, furb=None, kills=False, bars="WhenScrolling"):
  if NAMES and not any(name in what for name in NAMES): return
  does = pathlib.Path(KEPT.name, str(id(steps))); does.write_text("\n".join(["size 1100 800", *["until row 90"] * (session in ("long", "wide", "tall")), *steps, "tells", "quit", ""]))
  # all apps share the setting of the side
  app = subprocess.Popen([APP, "-ApplePersistenceIgnoreState", "YES", "-AppleShowScrollBars", bars, "-last", session, *["-beside", "YES"] * ("key ctrl+cmd+i" not in steps)], env={**os.environ, "FURB": furb or f"{home}/furb", "TRY_DOES": str(does)}, stdout=subprocess.PIPE, text=True)
  told = ""
  if kills:
    while "does tells" not in (line := app.stdout.readline()) and line: told += line
    subprocess.run(["pkill", "-9", "-P", str(app.pid)])
  try: told += app.communicate(timeout=90)[0]
  except subprocess.TimeoutExpired: app.kill(); told += "it never ended"
  end = told.rpartition("does tells")[2]
  wrong = [f"no {one}" for one in wants if one not in end] + [f"still {one}" for one in lacks if one in end] + [f"its end was {app.returncode}"] * (app.returncode != 0)
  if holds and not wrong and (why := holds(told)): wrong.append(f"wrong is {why}")
  if wrong: red.append(f"1 client app.{what}: {wrong}")  # as check/reds.py reads it
  print("RED:" if wrong else "holds:", what, *[f"\n{wrong}, and there stood\n{told}"] * bool(wrong), flush=True)

def stands(told, words, nth=0):
  """Where these words stand at each look: x, y, width, height."""
  return [[*map(int, at)] for look in told.split("does tells")[1:] for at in re.findall(rf'"{words}.*" @(\S+) (\S+) (\S+) (\S+)', look)[nth:nth + 1]]
def read_best(told):
  row, said, sends, answer = (stands(told, it, n) for it, n in (("row 90", 0), ("Paint the café", 0), ("Send", 0), ("Paint the café", 1)))
  wrong = [any(not (one[2] < 620 if n == 0 else 660 < one[2] < 680) for n, one in enumerate(row)), any(abs(his[0] + his[2] - at[0] - at[2] - 2) > 3 for his, at in zip(said, sends)), any(not (0 < at[1] - his[1] - his[3] < 50 and 0 < at[1] < 800) for his, at in zip(said, answer))]
  return any(wrong) and [wrong, row, said, sends, answer]
def keeps(told):
  looks = [{n: at for n in range(1, 91) for at in stands("does tells" + look, f"row {n} ")} for look in told.split("does tells")[1:]]
  first = min((n for n, at in looks[0].items() if at[1] + at[3] > 56), default=0)
  if not first: return "no row in sight"
  looks = [look.get(first, [0, 0]) for look in looks]; tops = [max(at[1], 50) for at in looks]
  if max(tops) - min(tops) > 25 or tops[0] > 300: return f"where row {first} went: {looks}"
def reads_card(told):
  asks, old, none = (stands(told, *it) for it in (("Which way\\? word", 1), ("old, ",), ("none, ",)))
  return not (asks[0][1] - asks[1][1] > 200 and old[0] == old[1] and none[0][1] > 550 > none[2][1] + none[2][3]) and [asks, old, none]
sizes = [step for wide in (640, 1400, 2200) for step in (f"size {wide} 800", "wait 1", "tells")]
door = subprocess.Popen([sys.executable, "-B", ROOT / "check/door.py", "sh", "-c", HOME], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
home = door.stdout.readline().strip() or sys.exit("no furb began behind the door")
plays("he types, and the answer stands there, for his ears too", "one", "until What should we", "type Paint the café", "key enter", 'until "Paint the café" @2', 'until AXTextArea "Message one', 'until "Context"', holds=lambda told: stands(told, "Paint the café")[0][1] > 200)
later("ctrl+cmd+i or a narrow window takes the side away and back, a row that a search moved can change, and esc says no", "one", 'until "Context"', "key ctrl+cmd+i", 'gone "Context"', "key ctrl+cmd+i", 'until "Context"', "size 700 640", 'gone "Context"', 'gone "empty"', "key ctrl+cmd+i", 'until "Context"', "key ctrl+cmd+s", 'until "empty"', "key ctrl+cmd+s", 'gone "empty"', "size 1100 800", 'until "Context"', 'until "empty"', "press orders /config", "until Animations", "type agent", "wait 1", "press key tab", "until kits.agents.deep", "until kits.compact.shown", "press key esc", "press key esc", "press view sessions", "key ctrl+x", "until Remove ", "key esc", "gone Remove ", "press key esc", "key cmd+shift+d", "until Changes", "key cmd+shift+d", "gone Changes")
later("a session that is gone gives his last one", "gone", "until lost furb", "key enter", "until Paint the café", lacks=["lost furb"])
later("what an input method composes is his once it is whole, and cmd+q keeps it", "one", "until Message one", "marks にほ", "puts 日本", "wait 0.5", "tells", "draws", "type  and more", "until and more", "key cmd+q", wants=['"日本"'], lacks=["にほ"])
later("the next start shows it, and cmd+z brings back what he wrote over, in its session alone", "one", "until and more", "key cmd+a", "type Else", 'until "Else', "key cmd+z", "until and more", "key cmd+z", "wait 0.5", "until 日本 and more", "type , too", "click empty", "until What should we", "key cmd+z", "wait 0.5", lacks=["and more"])
later("a killed furb is told, and enter begins it again", "one", "until , too", "tells", "until furb ended", "key enter", "until , too", kills=True)
later("a file that he drops comes in, though he types", "two", "until What should we", f"board {ROOT}/README.md", "strikes z", "drop 700 300", "until README.md")
later("a question in a notice is answered there, and the field is as high as his words", "two", "until README.md", "focus ", "press key ctrl+y", "key cmd+a", 'type print(await ask(bool, "Ship it?", "@people"))', "key enter", "until two asks you", "answers Ship it?|Yes", "until Done", "type a", *["key shift+enter"] * 4, "key cmd+a", "type b", "wait 0.5", lacks=["asks you"], holds=lambda told: None if 'Ship it? | ["Yes", "No"]' in told and re.search('AXTextArea "b".* [12]\\d\n', told) else told)
later("with no furb it says which one is not there", "one", "until /nowhere/furb", furb="/nowhere/furb")
# As furb says it of a session that takes three seconds to come.
late = pathlib.Path(KEPT.name, "late"); late.write_text(f"""#!/bin/sh
{home}/furb "$@" | awk '{{ print }} /^."form/ && n++ {{ print "{{\\"act\\":{{\\"parts\\":{{\\"head\\":{{\\"away\\":1}},\\"talk\\":{{}}}}}}}}"; fflush(); system("sleep 3") }} {{ fflush() }}'"""); late.chmod(0o755)
later("a newer furb keeps what he reads and what he writes", "long", "type half a word", "wheel 2500", "until To the end", "wait 1", "press key f7", "watch", "until half a word", "press orders /config", "until Animations", "press key esc", wants=["half a word"], holds=lambda told: None if re.search("moved [0-2] points", told) else re.findall("moved.*", told), furb=late)
for bars, at in ("WhenScrolling", "long"), ("Always", "tall"): later(f"a new size keeps the line that he reads, with bars {bars}", at, "wheel 3000", "wait 1", "tells", *sizes, holds=keeps, bars=bars)
later("he comes back to where he read, and it stands still beside the side", "wide", "size 1100 640", "press key ctrl+end", "wait 0.5", "wheel 2000", "wait 0.5", "tells", "click empty", "until What should we", "size 1100 800", "press back", "until row 74", "tells", "wait 1", holds=lambda told: keeps(told) or stands(told, "row 74")[0][2] > 600)
later("his lines are as wide as they are read best", "wide", "key cmd+a", "type Paint the café", "key enter", "until Done", "wait 1", *sizes, holds=read_best)
later("he goes up a line while words come, and a press leads to what is new", "tall", *runs('say("more 2"); [bash("sleep 2") for _ in "abcd"]; await bash("sleep 4"); say(f"more {6}"); await bash("sleep 2")'), 'until more 2" @', "wait 1", "wheel 300", "wait 0.2", "tells", "until New below", "tells", "click New below", "gone New below", "key pageup", "until To the end", holds=lambda told: keeps(told.rpartition("does tells")[0]))
later("a long answer rests at its first line, a press leads to its end, and cmd+f keeps each letter", "tall", "key cmd+a", "puts " + "word. " * 900 + "Ship it now", "key enter", "until more lines, Ship it now", "tells", "press key ctrl+end", "gone more lines", "key cmd+f", "until What you wrote", "type row", "wait 0.4", "type s", 'until AXTextField "rows"', "click Done", holds=lambda told: not 90 < stands(told, "word", 1)[0][1] < 180)
later("a long row that he opens shows its head, closed it is where it was, and esc leaves a view", "tall", "key cmd+a", *runs('await bash("seq 60"); say("One\\nTwo")'), "until folded, Ran seq", "wait 1", "tells", "click folded, Ran seq", "until open, Ran seq", "wait 1", "tells", "click open, Ran seq", "until folded, Ran seq", "wait 1", "tells", "press orders /context", "until Everything of", "key esc", "gone Everything of", "wait 1", holds=lambda told: (at := stands(told, r"\w+, Ran seq"))[0] != at[2] or not 60 < at[1][1] < 100 or not stands(told, "began after")[0][3] < 20 or not re.search(r'Two" @\S+ \S+ \S+ [34]\d\n', told))
later("a line that he opens stays under his pointer", "tall", *runs('await bash("echo It")', 'await bash("seq 60; echo OK"); say("So")'), "until folded, Ran seq,", "wait 1", "click folded, Ran seq,", "until open, Ran", "tells", "click OK", "wait 1", "tells", holds=lambda told: (at := stands(told, "It"))[0] != at[1])
with concurrent.futures.ThreadPoolExecutor() as pool: [*pool.map(lambda line: [one() for one in line], lines.values())]
# A question stands in the window of each session, so it comes last.
plays("a long question scrolls beside its answers, and the answer that a key marks comes into sight", "empty", "size 1100 640", "until What should we", "press key ctrl+y", 'type await choose("Which way? " + "word " * 900, {n: [w, "why " * 90, "row" + chr(10) * 60] for n, w in (("old", 60), ("new", 50), ("both", 40), ("none", 30))})', "key enter", "until Which way? word", "press key ctrl+y", "wait 1", "tells", "turn -9000 Which way? word", "wait 0.5", "tells", *["key down"] * 3, "wait 0.5", holds=reads_card)
(kit := pathlib.Path(home, "kit")).mkdir(); (kit / "kit.toml").write_text('title = "Kit"')
(kit / "window.py").write_text('@draws("frame")\ndef _(below): return {"page": ["bar", "input"], "beside": ["context"], "bar": ["used", "", "model"], "goes": ["model"]}')
with open(f"{home}/h/furb.toml", "a") as f: f.write(f'kits.kit.from = "{kit}"')
plays("one kit moves what stands where, and says what goes first", "one", "size 660 640", 'until "scripted/echo" @4', "key cmd+a", "type /model scripted/" + "long" * 30, "key enter", 'gone "scripted/echo"', "wait 1", wants=['"3%"'], lacks=['AXButton "scripted/'], holds=lambda told: stands(told, "3%")[0][0] > 400)
door.stdin.close(); door.wait()
print(*red, sep="\n")
sys.exit(bool(red))
