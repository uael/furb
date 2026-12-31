"""contribute: a change of this repository beside the open work of others."""
import shlex

async def land(title: str, *paths: str):
  """Commit these open paths and push them, within seconds: `docs/a.md`, or your part alone of a file where others have open lines, `check/play.py:120-140`, `check/play.py:page` or `check/stories.toml:never-lost.gone`. A reader and all plays begin behind the push, and you hear what they find, so go on. What refuses it raises, such as a bound: settle it and call this again."""
  top = 'cd "$(git rev-parse --show-toplevel)" && '
  said = await bash(f"{top}python3 -B .agents/skills/contribute/commit.py {shlex.join([title, *paths])} 2>&1", ok=None, timeout=1800)
  if said.code: raise Refused(shorten(said, 6000))
  return await bash(f"{top}{{ git push -q 2>&1 || {{ sleep 2; git push -q 2>&1; }} || {{ sleep 5; git push -q 2>&1; }}; }} && git log -1 --format='%h %s'")
