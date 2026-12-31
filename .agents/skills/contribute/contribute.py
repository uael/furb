"""contribute: a change of this repository beside the open work of others."""
import shlex

async def land(title: str, *paths: str):
  """Commit these open paths and push them: `docs/a.md`, or your part alone of a file where others have open lines, `check/play.py:120-140`, `check/play.py:page` or `check/stories.toml:never-lost.gone`. The reader and the trial at GitHub that the hook wants first run by themselves. What only you can judge raises, such as a case of the reader or a bound: settle it and call this again."""
  top, words = 'cd "$(git rev-parse --show-toplevel)" && ', shlex.join([title, *paths])
  for _ in range(9):
    said = await bash(f"{top}python3 -B .agents/skills/contribute/commit.py {words} 2>&1", ok=None, timeout=1800)
    if not said.code: return await bash(f"{top}git push -q 2>&1 && git log -1 --format='%h %s'")
    trials = [f"{trial} -- {shlex.join(own for one in files.split() for own in [part for part in paths if part.startswith(one + ':')] or [one])}" for trial, files in re.findall(r"(?m)^ +(python3 -B check/github\.py .+?) -- (.+)$", said)]
    if not trials and "REFUSED: nobody read" not in said: break
    came = await bash(top + (" && ".join(trials) or f"$(git config furb.reader) {words}") + " 2>&1", ok=None, timeout=3600)
    if not trials: print(shorten(came, 12000))
    if came.code: said = came; break
  raise Refused(shorten(said, 6000))
