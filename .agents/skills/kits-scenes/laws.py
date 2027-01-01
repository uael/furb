"""kits-scenes: plays what a kit holds."""
import shlex
_here = me.cwd  # where this skill was found, so within furb, wherever the agent goes later

async def laws(folder: str, *names: str):
  """What the check.py of a kit says, in furb2 or in a repository of its own, on the furb of this tree, and beside it the tokens of that kit. Names of laws or stories play these alone, "--all" also what your open change does not touch. `exit 0` says that all of these hold. `await` it after each edit of a kit: it begins by nothing else."""
  top = await bash(f"git -C {shlex.quote(_here)} rev-parse --show-toplevel", show=lambda _: ())
  at = f"cd {shlex.quote(top)} && export FURB_ROOT=$PWD PYTHONPATH=check; {{ uv run -q --no-project -p 3.14 --with pyte python -B {shlex.quote(folder)}/check.py {shlex.join(names)}; echo \"exit $?\"; }}"
  return await bash(f"{at} 2>&1 | grep -v '\\^\\^\\^' | tail -n 30 | cut -c1-600; uv run -q check/bounds.py --kits {shlex.quote(folder)} 2>&1 | cut -c1-110", ok=None, timeout=1800)

async def looks(*steps: str, kit=""):
  """What the window of furb shows at these steps of check/look.py, such as "open 90x36", "wait 3", "send /login", "look", on the furb of this tree in a home of its own, without the empty rows. kit is a folder that is on too. Look so at a state that no law shows, several side by side by gather."""
  top = await bash(f"git -C {shlex.quote(_here)} rev-parse --show-toplevel", show=lambda _: ())
  return await bash(f"cd {shlex.quote(top)} && uv run -q --no-project -p 3.14 --with pyte --with pillow python -B check/look.py {shlex.join([*[kit] * bool(kit), *steps])} 2>&1 | grep -v ' ms$' | grep -v '^ *[0-9]* *$' | tail -n 160", ok=None, timeout=600)
