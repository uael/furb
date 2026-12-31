"""kits-scenes: plays what a kit holds."""
import shlex

async def laws(folder: str, *names: str):
  """What the check.py of a kit says, in furb2 or in a repository of its own, on the furb of this tree, and beside it the tokens of that kit. Names of laws or stories play these alone, "--all" also what your open change does not touch. Call it after each edit of a kit, not awaited when it is long."""
  top = await bash("git rev-parse --show-toplevel", show=lambda _: ())
  at = f"cd {shlex.quote(top)} && FURB_ROOT=$PWD PYTHONPATH=check uv run -q --no-project -p 3.14 --with pyte python -B {shlex.quote(folder)}/check.py {shlex.join(names)}"
  return await bash(f"{at} 2>&1 | grep -v '\\^\\^\\^' | tail -n 30 | cut -c1-600; uv run -q check/bounds.py --kits {shlex.quote(folder)} 2>&1 | cut -c1-110", ok=None, timeout=1800)
