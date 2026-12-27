"""What a person does in the real app, with no window in front of his own.

python3 -B crates/furb-macos/tests/hands/play.py [FURB [HANDS]]    with none target/debug/furb and what `cargo test --no-run -p furb-macos` built last

check/door.py shuts the windows of a Mac, so only its furb stands behind it."""
import os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
FURB, HANDS = *sys.argv[1:], *["target/debug/furb", max((one for one in ROOT.glob("target/debug/build/furb-macos/*/out/hands-*") if not one.suffix), key=os.path.getmtime, default="")][len(sys.argv) - 1:]
HOME = f"""mkdir $HOME/h $HOME/shop; cd $HOME/shop
printf 'model = "scripted/echo"\\nkits.scripted.from = "{ROOT}/check/scripted"\\n' > $HOME/h/furb.toml
printf '#!/bin/sh\\nexport FURB_ROOT={ROOT} FURB_HOME=%s/h FURB_INTERPRETER=%s/.cache/furb/interpreter; exec {ROOT / FURB} "$@"\\n' $HOME $HOME > $HOME/furb; chmod +x $HOME/furb
($HOME/furb begin one && $HOME/furb begin two && $HOME/furb begin long && $HOME/furb run long "say('''$(seq 40)''')") > /dev/null && echo $HOME && cat"""

red = []
def plays(what, session, *steps, wants=(), furb=None, kills=False):
  """Plays these steps on the app, and holds it to what a reader of the screen then finds."""
  app = subprocess.Popen([HANDS, session, *steps, "tells"], env={**os.environ, "FURB": furb or f"{home}/furb", "FURB_QUIET": "1"}, stdout=subprocess.PIPE, text=True)
  if kills:
    while "AXTextArea" not in (line := app.stdout.readline()) and line: pass
    subprocess.run(["pkill", "-9", "-P", str(app.pid)])
  try: told = app.communicate(timeout=120)[0]
  except subprocess.TimeoutExpired: app.kill(); told = f"it never ended: {steps}"
  at = [*map(float, re.findall(r'"3[45]" (\S+)', told))] or [0] * 5  # the fonts of a Mac say how high a row is
  lacks = [one for one in wants if one not in told] + ["34 by 14, then at 35"] * ("glide 14" in steps and (at[0] - at[2], at[4]) != (14, at[1])) + [f"its end was {app.returncode}"] * (app.returncode != 0)
  red.extend(lacks)
  print("RED:" if lacks else "holds:", what, *[f"\nwanted {lacks}, and there stood\n{told}"] * bool(lacks), flush=True)

door = subprocess.Popen([sys.executable, "-B", ROOT / "check/door.py", "sh", "-c", HOME], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
home = door.stdout.readline().strip() or sys.exit("no furb began behind the door")
plays("he types, and the answer stands there, for his ears too", "one", "until Describe a task", "type Paint the café", "key enter", "until Done", wants=['"AXStaticText" "Paint the café"', '"AXTextArea" "Message one"', '"AXButton" "/ commands"'])
plays("what an input method composes is his once it is whole", "one", "until Message one", "marks にほ", "type 日本", "until 日本", wants=['"AXTextArea" "日本"'])
plays("cmd+q keeps what he wrote", "one", "until 日本", "type  and more", "until and more", "menu q")
plays("the next start shows it, and cmd+z brings it back once he wrote over it", "one", "until and more", "menu a", "type Else", "until \"Else", "menu z", "until and more", wants=['"AXTextArea" "日本 and more"'])
plays("the talk goes with two fingers by the point, and rests on a whole row", "long", "until Done", "tells", "glide 14", "tells", "glide 0", "wait 1")
plays("a file that he drops stands in his message", "two", "until Describe a task", f"drop {ROOT}/README.md", "until README", wants=["README.md"])
plays("a window whose furb was killed says so, and enter begins it again", "one", "until and more", "tells", "until Press enter or click", "key enter", "until and more", kills=True)
plays("a session that is gone gives the one in which he spoke last", "gone", "until and more")
plays("with no furb it says which one is not there", "one", "until Press enter or click", wants=["/nowhere/furb"], furb="/nowhere/furb")
door.stdin.close()
door.wait()
sys.exit(bool(red))
