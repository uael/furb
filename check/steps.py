"""steps.py: the steps of a play in check/stories.toml, for who plays them and for who asks whether they changed. The python3 of a Mac reads it too."""
import re

LONG = {  # what several stories say in the same words
  "$TOML": "../h/furb.toml",
  "$MUTE": "> /dev/null 2>&1",
  "$DOES": 'await call("furb", {"do":',
  "$HALVES": '{"red": [50, "It is red"], "blue": [50, "It is blue"]}',
  "$WORDS": 'say("word " * 40)\\npause 0.6\\n',
  "$KEEPS": 'pgrep -f "keep $FURB_HOME/"',
  "$COLOR": 'await ask(str, "Which color?", "@people")',
  "$HUB": "python3 -B $R/kits/store/check.py github $P/../them > /dev/null 2>&1 & echo 'PATH=$P/..:$PATH' > ~/.profile\nholds/40 test -x ../python3",
  "$TAKEN": r'''(python3 -c 'import fcntl, os, time; open("asks", "w"); fcntl.flock(os.open("../h/lock", os.O_RDWR), 2); open("held", "w"); [time.sleep(0.1) for _ in iter(lambda: os.path.exists("go"), True)]' > /dev/null 2>&1 &); until test -e asks; do sleep 0.1; done; for n in $(seq 99); do kill -9 $DAEMON; sleep 0.2; test ! -e held || break; done''',
  "$TORN": r'''printf '\ndef unpack(*_): raise ValueError("torn state")\nvars(furb).update(unpack=unpack)\n' >> $text\nsleep 3\nfurb run one 'forget([], "all of it")'\nsleep 3\nfurb run one 'print("kept is", kept + 1)'\nfurb ask one "Still there?"\nsleep 1; furb log one''',
  "$FAR": r'''$BOX; export PATH="$P/../u/bin:$PATH"; furb --at box begin far --in "$P"''',
  "$DATED": r'''d=~/.local/share/furb; mkdir -p $d/0.5.0-a ~/.local/bin; ln -s $R/* $d/0.5.0-a; cp $(command -v furb) $d/0.5.0-a; ln -s $d/0.5.0-a/furb ~/.local/bin; printf '#!/bin/sh\nunset FURB_ROOT; exec ~/.local/bin/furb "$@"' > ../furb; chmod +x ../furb; echo "PATH=$(cd ..; pwd):\$PATH" > ~/.profile; furb sessions''',
  "$LINKED": r'''$BOX; mkdir -p ../h/ways ../away; printf '#!/bin/sh\nHOME=%s/../away exec %s/../u/bin/ssh -T -- box "exec furb link"\n' "$P" "$P" > ../h/ways/box; chmod +x ../h/ways/box''',
  "$MARKED": r'''for n in $(seq 40); do test -e ../h2/before/mark || sleep 0.5; done''',
  "$DOORS": r'''try:\n  say(f"It gives {doors()}")\nexcept NameError:\n  say("No such verb")''',
  "$PHONES": 'uv run -q --no-project -p 3.14 --with pyte,playwright python -B $T/kits/fleet/tests/devices.py',
  "$LETS": '$ touch go\nwindow 1',
  "$HALT": '$ kill -STOP $DAEMON\nwindow 1',
  "$WAKE": '$ kill -CONT $DAEMON\nwindow 1',
  "$SO": 'say("so " + v)',
  "$HUES": 'typing.Literal["red", "blue"]',
  "$F9": 'f9 f9 f9 f9 f9',
  "$GIT": 'git -c user.name=a -c user.email=a@b',
  "$WRAPS": '"$(command -v furb)" > ../furb; chmod +x ../furb',
  "$PAIR": 'begin two\nin two: say Hello',
  "$WHAT": 'furb ask one "What is it?"',
  "$TONED": 'file .agents/skills/tone/SKILL.md $TONE softly.\\n',
  "$SCRIPT": "$ $ALONE; $COPY; sh go.sh 2>&1",
  "$HEAVY": r'''python3 -c 'import time; x = b\"1\" * (1200 << 20); time.sleep(''',
  "$WAITS": 'do sleep 0.1; done',
  "$FOOT": 'draws("foot")\\ndef _(below): return column(below(), text("',
  "$ROWS": "seq -f 'row %g of the",
  "$COUNTS": 'test $(furb log main | grep -c',
  "$TALL": 'model say("The top of one" + "".join(f"{chr(10)}{n}. a line of one" for n in range(1, 41)))\nmodel await bash("$GO")\\nsay("The top of two" + "".join(f"{chr(10)}{n}. a line of two" for n in range(1, 41)) + chr(10) + "The end of two")',
  "$EIGHT": 'answers says There are 8 windows.\nsay And windows?\nsee There are 8 windows',
  "$INBOX": '$ $BOX; printf \'#!/bin/sh\\nPATH="%s:${PATH#*:}" exec furb --at box "$@"\\n\' "$P/../u/bin" > ../furb; chmod +x ../furb',
  "$TO24": '\\n1\\n2\\n3\\n4\\n5\\n6\\n7\\n8\\n9\\n10\\n11\\n12\\n13\\n14\\n15\\n16\\n17\\n18\\n19\\n20\\n21\\n22\\n23\\n24',
  "$TRUST": '{"do": "set", "name": "trust", "value": true, "place": "project"}',
  "$SPARE": 'holds cat $(find ../h/spares -type f) | grep -a',
  "$FILLS": 'rm -f $log-*; yes | head -c 8192 > $log',
  "$SHOT": '[.]png: [0-9x]*.n.image [0-9a-f]{64}',
  "$BLUE": 'open\nsent First here\nbegin blue moon',
  "$SQL": 'sqlite3 -cmd ".timeout 9000"',
  "$JOBS": '../h/sessions/*/jobs',
  "$LOGS": '../h/sessions/*/log',
  "$BOB": 'FURB_AS=@bob furb',
  "$APP": 'cd ../u/app',
  "$SAVED": 'holds l() { grep -rqsa "$*" ../h/index* ../h/waits; }; l',  # what the window keeps lies on the disk
  "$NAPS": 'model await bash("sleep',
  "$ONE": 'furb begin one; furb run one',
  "$LINE": '{"key": "k", "in": "main", "do":',
  "$LISTS": 'holds furb sessions | grep',
  "$YES": '"set", "name": "trust", "value": True, "place":',
  "$AGAIN": 'kill -9 $DAEMON; furb sessions',
  "$HUMS": 'kit hums It hums\nkit hums/agent.py @on("say")\\nasync def _hums(*_): await bash("touch a; sleep',
  "$BOTH_ON": "holds furb run main 'print(mine(), link())' | grep on.*on\nholds furb run q@q 'print(its())' | grep on",
  "$COUNT_IS": '| wc -l) =',
}

def steps_of(text):
  """The head of a play and its steps, each short word spelled out: a play that is only written shorter is the same play, and needs no new trial."""
  spelled = text.strip()
  for short, whole in LONG.items(): spelled = spelled.replace(short, whole)
  for short, whole in (r"\A([\w-]+)( [a-z]+)?( \d)? \|", lambda m: f"{m[1]}{m[2] or ' real'}{m[3] or ' 9'} |"), ("^wait$", "wait 1"), (r"^kit ([\w-]+/)", r"file ../h/kits/\1"), (r"^([\w/]+)\*(\d+)(.*)", lambda m: "\n".join([m[1] + m[3]] * int(m[2]))), ("^said (.+)", r"say \1\nsee heard: \1"), ("^type (.+)\nkey enter$", r"send \1"), (r"^begin (.+) in (\S+?)(?: from (\w+))?$", lambda m: f'do {{"do": "begin", "folder": "{m[2]}", "name": "{m[1]}"' + f', "copy": ["{m[3]}", null]' * bool(m[3]) + "}"), ("^sent (.+)", r"send \1\nsee heard: \1"), (r"^allow (\S+) (.+)", r'do {"do": "allow", "who": "\1", "may": \2}'), ("^(go|open) 120x40$", r"\1"), (r"^go\b(.*)", r"open\1\nsend Go"), (r"^kit ([\w-]+) ?(.*)", lambda m: f'file ../h/kits/{m[1]}/kit.toml title = "{m[1].capitalize()}"\\n' + f'about = "{m[2]}"\\n' * bool(m[2])), (r"^log(/\S+)? (\S+) ", r"holds\1 furb log \2 | grep "), (r"\$GO\b", "while [ ! -e go ]; do sleep 0.1; done"), (r'\$ASLEEP (?:(\d+)|"(.*?)")', lambda m: f'pgrep -f "[s]leep{" " + m[1] if m[1] else m[2]}"'): spelled = re.sub("(?m)" + short, whole, spelled)
  head, *rows = [row.strip() for row in spelled.split("\n")]
  return head, [row for row in rows if row and row[0] != "#"]
