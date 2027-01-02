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

async def play_laws(*names: str, tree="", rows=40):
  """Play laws of `check/hands.py`, "said_later", in seconds, after each change of a widget or a window.py: by name with each planted fault, and with no name all without them, which `"--all"` adds. It plays this tree with its open edits, or tree="../clone", on the freest machine, and here when none can: the last row says where. A red or a BLIND one raises with its page."""
  at = shlex.quote(tree) if tree else '"$(git rev-parse --show-toplevel)"'
  plays = f"uv run -q --no-project -p 3.14 python -B check/hands.py {shlex.join(names)} 2>&1; echo \"ended $? on $(hostname)\""
  base, patch = (await bash(f"""cd {at} && I=$(mktemp) && cp "$(git rev-parse --git-path index)" $I && export GIT_INDEX_FILE=$I && git add -A && git rev-parse HEAD && git diff --cached --binary HEAD | gzip | base64 | tr -d '\\n'; rm -f $I""")).split()[-2:]  # git add can warn before these two
  said = ""
  if len(patch) < 100_000:  # Linux takes no longer word in a command
    try: said = await bash_at("", f"T=$(mktemp -d) && trap 'rm -rf $T' EXIT && {{ git cat-file -e {base} 2>/dev/null || git fetch -q; }} && git archive {base} | tar x -C $T && cd $T && git init -q . && echo {patch} | base64 -d | gunzip | git apply --allow-empty && {{ {plays}; }}")
    except Refused: pass
  if "\nended " not in said: said = await bash(f"cd {at} && {plays}", timeout=600)
  stood = "\n".join(row[:600] for row in said.strip().split("\n")[-rows:])
  if "\nended 0 " not in said: raise Refused(stood)
  return stood
