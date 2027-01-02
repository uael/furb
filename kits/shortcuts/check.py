"""What the kit shortcuts holds, each with its planted fault."""
import pathlib, sys
import kit, play

UP, DOWN = "\x1b[5;3~", "\x1b[6;3~"  # alt with the keys of a page

def follows(w):
  """What he left goes out behind a program of his that called nothing too. After a stop it stays until he speaks, whatever another agent says, and while a question is open, that of a kit too, as /compact asks one behind its program"""
  went = []
  w.do_look = lambda id, kit, name, words: (went.append(name) or True, None)
  w.go("/kept = 1")
  assert went == ["next"], went
  w.go("/stop()")
  assert went == ["next"], went
  w.say("Hello", "paint")
  w.go("say('I heard you', 'paint')")
  assert went == ["next"], went
  w.say("Go on")
  w.go("say('It is done')")
  assert went[1:], went
  before = len(went)
  w.go("/start(lambda: ask(str, 'What stays?', '@people'))")
  assert len(went) == before, went
  w.go('="all"')
  assert len(went) > before, went

WINDOW = {
  "commands": (r"""shortcuts window 9 | A command that he leaves for the end of the work runs then, and what he left behind it comes after it
model await bash("while ! test -e go; do sleep 0.1; done")\nsay("Done with this")
open 120x40
see/60 model.py
type Begin
key enter
see/20 Running
type ! printf 'b%s' 42
key alt+enter
see queued ! printf
type /compact
key alt+enter
see queued /compact
type /tmp/build.log
key alt+enter
see queued /tmp/build.log
key up
gone queued /tmp/build.log
key ctrl+u
type Then push it
key alt+enter
see queued Then push it
gone/1 b42
$ touch go
window 1
gone/40 queued
see/40 heard: Then push it
name (Compacted the context.*Then push it)
key ctrl+l
see b42""", ('if entered(said): return', 'if said[:1] in "/!": return')),
  "messages": (fr"""shortcuts window 2 | One key goes from each message of a person to the one before or the next, also through what is not loaded yet
model say("First answer")
model _ = [say(f"Note {{n}}") for n in range(240)]
open 120x40
see/60 model.py
type Word one
key enter
see/30 First answer
type Word two
key enter
see/30 Note 5
see/30 Done
key end
wait 1
key end
see/20 Note 239
wait 3
open 120x40
see/30 Note 239
gone Word two
type {UP}
see/20 Word two
gone Word one
type {UP}
see/20 Word one
type {DOWN}
gone/20 Word one
see Note 5
type {DOWN}
see/20 Note 239""", ("(n - at) * by > 0", "False")),
  "opens": (r"""shortcuts window 9 | One key opens all that the last command wrote, and folds it again
model await bash("seq -f 'row %g' 101 160")\nsay("Counted")
open 120x40
see/60 model.py
type Count
key enter
see/30 Counted
gone row 112
key ctrl+l
see row 112
key ctrl+l
gone row 112
model await choose("Which door?", {"red": [60, "It is bold"], "blue": [55, "It is calm"]})
type Ask me
key enter
see/30 recommended
key ctrl+l
see for later Which door?
key ctrl+l
see recommended""", ("folds[name] = open_", "pass")),
  "quotes": (r"""shortcuts window 9 | He takes points of an answer into his input as quotes, and the agent gets each reply with its point
model say('''Two ways.\n\n1. The **red** door\n2. The blue door''')
open 120x40
see/60 model.py
type Which door?
key enter
see/30 The blue door
type /quote
key enter
see Two ways.
key down
key space
key down
key space enter
see > The **red** door
type rather this
wait 0.3
key down
wait 0.3
key down
wait 0.3
key down
wait 0.3
type not that
key enter
see/30 heard
name (heard: > The red door\s+rather this\s+▎ The blue door\s+not that)""", ('+ len(quoted[0])', '')),
  "bang": (r"""shortcuts real 9 | ! before a command runs it at once, and the agent knows what it gave
model say("heard")
open 120x40
see/60 model.py
$ kill -STOP $DAEMON
window 1
type !echo $((40 + 2)) and more
key enter
see !echo $((40 + 2)) and more
$ kill -CONT $DAEMON
window 1
see/20 42 and more
see !echo $((40 + 2)) and more
type What did it give?
key enter
see/30 heard
read 42 and more""", ('says=said, ', '')),
  "emoji": (r"""shortcuts window 9 | An emoji completes by its name
open 120x40
see/60 model.py
type Ship it :rocke
see rocket
key tab
key enter
see/30 Ship it 🚀""", ('fitting(self.word())[n][0] + " "', '""')),
}

if __name__ == "__main__":
  only = sys.argv[1:]
  here = str(pathlib.Path(__file__).resolve().parent)
  if not only or "follows" in only: kit.prove(here, {follows: [('on("run")(lambda', '(lambda'), ("me.stays or", "False or"), ('me.stays and who[:1] != "@"', "False"), ('(a.program or a.id[:3] == "ask")', "a.program")]})
  play.prove(here, {name: law for name, law in WINDOW.items() if not only or name in only})
