"""The story of ran/window.py: what a person must be able to do there. From the root of furb: PYTHONPATH=check uv run -q --no-project -p 3.14 --with pyte python -B .agents/skills/window-widget/ran/check.py"""
import pathlib, play

play.prove(pathlib.Path(__file__).parent, {"ran": (r"""ran window 2 | Each command stands in /ran with how it ended, and enter shows all that it wrote
model await bash("printf 'wr%s' ong; exit 3", ok=(0, 3))\nsay("It is done")
open 120x30
send Go
see It is done
send /ran
see exit 3
see Type to find
key enter
gone Type to find
see wrong
key esc
see Type to find
key esc
see It is done""", ('plain(str(a.value or "") or a.out or a.error)', 'plain("")'))})
