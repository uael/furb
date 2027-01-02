"""What the kit rewind holds, each with its planted fault. Three of its stories stand in check/stories.toml."""
import pathlib, sys
import play

START = "open 120x40\nsee/60 model.py"
LIST = "send /rewind\nsee Go back to before"
TWO = f"{START}\nsent First\nsent Second"
STEPS = fr"""model # The first page\nawait write("a1.txt", "first")\nprint("one")
model # The next page\nawait write("b.txt", "second")\nawait bash("echo by hand > c.txt")\nprint("two")
model # The first page again\nawait write((await read("a1.txt")).replace("first", "third"))\nsay("All stand")
model say("Blue it is")
{START}
send Write them
see/30 All stand
wait 0.5"""
WEEK = "cd $FURB_HOME/projects/*/rewind"
KEEPS = fr"""rewind real 9 | The files of a message stay for the last four weeks that had work, beside many sessions, and the agent reads a fault that prevents it
{START}
sent First
wait 1
$ {WEEK} && rm -rf ????-?? && for n in 1 2 3 4; do mkdir 2020-0$n; touch 2${{n}}a 2${{n}}a.lock; done
model await bash("echo two >> a.py")\nsay("Two stands")
window 1
send Go
see/30 Two stands
wait 1
{LIST}
see Restores: a.py.
key esc
holds {WEEK} && test -e 2020-02 && test ! -e 2020-01
$ {WEEK} && rm -rf ????-?? && chmod 500 .
window 1
sent Second
read PermissionError
$ {WEEK}; chmod 700 ."""
CLEARS = fr"""rewind window 9 | Back before a /clear the whole talk stands there again, for the next answer too. Only what the agent changed after it goes
model await write("b.txt", "of the agent")\nsay("One stands")
model await write("c.txt", "after it")\nsay("Two stands")
{START}
send First
see/30 One stands
wait 1
send /clear
gone/20 One stands
wait 1
send Second
see/30 Two stands
wait 1
{LIST}
key up
see Restores: c.txt.
key enter
see/20 Went back to before “/clear”
see One stands
holds test -e b.txt && test ! -e c.txt
sent And now
read One stands
press Went back
see/20 Two stands
holds/20 test -e b.txt && test -e c.txt"""
AGAIN = fr"""rewind window 9 | What would go is half as bright while he chooses. A second way back brings its message into the input, and a way forward takes it out, while he changed nothing in it
{TWO}
{LIST}
unlike heard: First | heard: Second
key enter
see/20 Went back to before “Second”
key ctrl+p
type rewind
wait 0.5
key enter
see Go back to before
key up up
key enter
see/20 Went back to before “First”
gone Second
press Went back
see/20 Returned to where you were
sent Third"""
WINDOW = {
  "own": (fr"""rewind real 9 | In a file that he changed too only what the agent wrote goes back. Where both changed one line it stays, and the list says which before enter
model await bash("sleep 3")\nfor one in "bd": await write((await read(f"{{one}}.txt")).edit(3, 3, "3").append("Gamma"))\nawait bash("cat b.txt; git diff")\nsay("Both stand")
$ printf '1\n2\nthree\n' | tee b.txt > d.txt
{START}
send Write it
see/20 sleep 3
$ printf 'mine\n2\nthree\n' > b.txt
holds/30 grep Gamma d.txt
window 1
see/20 Done
$ echo last >> b.txt; echo III > d.txt
window 1
{LIST}
see another agent changed in them: b.txt.
see Left alone, since you or another agent changed them: d.txt.
key enter
gone Go back to before
see/20 changed them: d.txt.
gone outside this folder
holds test "$(tr '\n' ' ' < b.txt)" = "mine 2 three last " && grep III d.txt
press Went back
see/20 Both stand
holds/20 grep Gamma b.txt && grep last b.txt""", ("kept = joined(stood, kept, before)", "pass")),
  "once": (fr"""rewind window 7 | The agent reads once what became of the files, and in words
{TWO}
{LIST}
key enter
see/20 Went back to before “Second”
key ctrl+u
sent Third
read No files change
unread 'puts':""", ("me.looks, a.heard = a.id, True", "pass")),
  "weeks": (KEEPS, ('"/????-??"', '"/2*"')),
  "loud": (KEEPS, ('if "Error:" in str(no): tell("rewind", str(no))', "pass")),
  "words": (fr"""rewind window 9 | After going back his message stands in the input as he wrote it, to be changed, and the list and the talk show what he pasted by its chip
{START}
type Look at
key space
paste {'one line of it!n' * 29}the last one
key enter
see/30 heard: Look at
{LIST}
see Look at ≡ 30 lines
key enter
see/20 Went back to before “Look at ≡ 30 lines”
send  and mend it
see/30 Look at ≡ 30 lines and mend it
read </pasted> and mend it""".replace("!n", chr(92) + "n"), ("emit(\"edited\", gave.text)", "pass")),
  "again": (AGAIN, ('or show("left") == gave.text', "")),
  "light": (AGAIN, ("behind(row) if key in gone else row", "row")),
  "ignored": (fr"""rewind real 8 | What the agent wrote where git ignores it goes back too, and he reads what a command left there
model await write("a.log", "of the agent")\nawait bash("echo > b.log")\nsay("Both stand")
$ echo '*.log' > .gitignore
{START}
send Write it
see/30 Both stand
{LIST}
key enter
see/20 Restored: a.log.
see no copy of them: b.log
holds test ! -e a.log
press Went back
see/20 Both stand
holds grep agent a.log""", ("if one not in kept or not tree", "if not tree")),
  "tree": (fr"""rewind window 9 | The talk shows as a tree with each way that he left, and a press goes there
{TWO}
{LIST}
key enter
gone heard: Second
send  time
see/20 heard: Second time
send /rewind
name First .* (Second) .*└ where you were before you went back .*Second time
press where you were before you went back
press where you were before you went back
key enter
gone/20 heard: Second time
see heard: Second""", ("0 if row >= at else 1 + deep(row, at - 1)", "0")),
  "clear": (CLEARS, ("(clear|compact)", "(compact)")),
  "clear-files": (CLEARS, ('if one["row"] >= to), default', 'if one["row"] <= to), default')),
  "steps": (fr"""rewind real 9 | He goes back to before a step of the agent: what it wrote since goes, what it wrote before stays, and it waits for his word
{STEPS}
send /rewind
see Write them
key s
see The next page
key down down
see What 1 command did can't be undone
key enter
see/20 Went back to before “The next page”
see/20 Restored: a1.txt, b.txt.
holds test ! -e b.txt && grep first a1.txt && test -e c.txt
wait 1
gone Blue it is
gone The next page   changed
see Stopped
send Now in blue
see/30 Blue it is
press Went back
see/20 Returned to where you were
see The next page, then the first page again
holds grep third a1.txt && test -e b.txt""", ('held.add("@")', 'pass')),
  "several": (fr"""rewind window 9 | He takes back all changes of a piece of work at once, or none, or one alone, and brings them again
{STEPS}
press ▸ The next page
press undo all 3
see/20 redo all 3
holds test ! -e b.txt && test ! -e a1.txt
press redo all 3
see/20 undo all 3
holds grep third a1.txt && test -e b.txt
press ▸ The next page
press await write
press undo this change
see/20 redo this change
gone revert(
holds test ! -e b.txt && grep third a1.txt
press redo this change
see/20 undo this change
$ echo mine > a1.txt
press undo all 3
see/20 wasn't changed
see undo all 3
holds grep second b.txt""", ("reverse=not back", "reverse=back"))}

if __name__ == "__main__":
  only = sys.argv[1:]
  play.prove(str(pathlib.Path(__file__).resolve().parent), {name: law for name, law in WINDOW.items() if not only or name in only})
