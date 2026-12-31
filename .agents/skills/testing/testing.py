"""testing: plays the real furb, in a home of its own."""
import shlex

async def play_furb(*steps: str, tree="", furb="", rows=60):
  """Play stories by their names, "work-day.beside", or your own case by the steps that head check/play.py: "open 120x40", "send Hello", "see heard: Hello", "look", "png /tmp/a.png", and before them the folder of a kit to turn it on. You get the last rows of what stood there, and a red step raises with them. It plays the furb in use on the texts of this tree, or others: furb="target/debug/furb", tree="../clone"."""
  at, its = shlex.quote(tree) if tree else '"$(git rev-parse --show-toplevel)"', shlex.quote(furb) if furb else '"$(realpath "$(command -v furb)")"'
  kind = "look" if any(" " in one for one in steps) else "play"
  said = await bash(f"cd {at} && FURB_PLAYED={its} uv run -q --no-project -p 3.14 --with pyte --with pillow python -B check/{kind}.py {shlex.join(steps)} 2>&1", ok=None, timeout=900)
  stood = [row.rstrip()[:200] for row in said.lines if row.strip(" 0123456789▕▐▄▀")]
  if said.code: raise Refused("\n".join(stood[next((n for n, row in enumerate(stood) if row[:3] == "RED"), -rows):]))
  return "\n".join(stood[-rows:])
