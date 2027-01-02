"""Who works in an older furb goes on in this one: what prove.yml and release.yml play on what release/make.py packs.

uv run -q --no-project -p 3.14 --with pyte python -B release/tests/over.py NEW [OLD]     FIRST on NEW, and OVER from OLD and from each release that people can have"""
import os, pathlib, platform, shutil, subprocess, sys, tarfile

TREE = pathlib.Path(__file__).resolve().parents[2]
AT = TREE / "target/over"
TARGET = platform.machine().replace("arm64", "aarch64") + {"Darwin": "-apple-darwin", "Linux": "-unknown-linux-musl"}[platform.system()]
FIRST = "work-day.thin", "work-day.window", "comes-back.place", "comes-back.build", "never-lost.newest", "hands-on.writes", "makes-it-his.tried", "any-client.remote"
# No way leads back to 0.5.0: it cannot read the long texts that a newer furb keeps apart in a log, and a person let that go. Each later one can.
BACK = """
$ old="env -u FURB_ROOT OLD"; furb run one 'late = twice(4)'; furb restart; $old run one 'print("back", twice(kept), late)'; $old ask one "And here?"; $old restart; furb run one 'print("forth", twice(kept), late)'
see back 82 8
see heard: And here?
see forth 82 8"""
OVER = """daemon real 1 | Who works in OLD goes on in this one, with each name that his session holds
$ old="env -u FURB_ROOT OLD"; echo Whisper > AGENTS.md; $old begin one; $old run one 'def twice(n): return 2 * n'; $old run one 'text = await read("AGENTS.md"); many = {"a": [1, {2: 3}]}; kept = 41; b = bash("sleep 6; echo $((42 + 1))")'; furb restart; echo Shout >> AGENTS.md; { furb run one 'forget([], "cut")'; furb ask one "What is it?"; furb run one 'print("it kept", twice(kept), text.path[-9:], many["a"][1], await b)'; furb log one; } 2>&1
see/1 it kept 82 AGENTS.md {2: 3} 43
see heard: What is it?
gone Traceback
gone You go on in the memory of before""" + BACK + """

client window 1 | In a window of OLD he answers a question, opens each view and writes on, under this one
$ ln -s OLD ../now; printf '#!/bin/sh\\nexec env -u FURB_ROOT $P/../now "$@"' > ../furb; chmod +x ../furb
model say("so " + await choose("Which color?", $WAYS))
open
send Go
see/60 Which color?
$ ln -sfn $R/furb ../now; furb restart
window 1
see/20 is here
wait 1
press red
key enter
see/20 so red
""" + "".join(f"type /{one}\nkey enter\nwait 1\nkey esc\n" for one in "config context decisions help history kits model sessions skills usage".split()) + """send Hello
see/20 heard: Hello"""

# Its own program, since what plays goes behind check/door.py
PLAYS = """import concurrent.futures, play, sys
those = [play.Story("goes-over", one) for one in sys.stdin.read().split("\\n\\n") if one] + [one for one in play.stories() if one.name in sys.argv]
twice = lambda one: play.play(one) and play.play(one)
with concurrent.futures.ThreadPoolExecutor(5) as pool: whys = [*pool.map(twice, those)]
sys.exit("\\n".join("\\n".join([f"RED {one.name} | {one.says}", *why]) for one, why in zip(those, whys) if why) or 0)"""

def published():
  """The archive of each release that people can have, since none may lose a session. A push takes the newest, each with a number of its own and the oldest from which a way leads back, and a release with a number of its own the newest of each engine and log."""
  asks = lambda *words: subprocess.run(words, stdout=subprocess.PIPE, text=True, check=True, cwd=TREE).stdout.split()
  gh = lambda *words: asks("gh", "release", *words, "-R", "uael/furb")  # a clone can have no remote
  each, seen = os.environ.get("NEWEST") == "false", set()
  tags = gh("list", "-L", "999", "--exclude-drafts", "--json", "tagName", "-q", '.[].tagName | select(startswith("v"))')
  if each: asks("git", "fetch", "-q", "https://github.com/uael/furb", "refs/tags/v*:refs/tags/v*")  # one came out after this tree
  for n, tag in enumerate(tags):
    held = each and str(asks("git", "rev-parse", *(f"{tag}:crates/furb-{one}" for one in ("agent/text", "agent/interpreter", "log"))))
    if n and tag[-2:] != ".0" and tag != tags[-2] and (not each or held in seen): continue
    seen.add(held)
    gh("download", tag, "-p", f"furb-{TARGET}.tar.gz", "-D", str(AT / "published" / tag), "--clobber")
    yield AT / "published" / tag

def unpacks(out, to):
  shutil.rmtree(to, ignore_errors=True)
  with tarfile.open(out / f"furb-{TARGET}.tar.gz") as tar: tar.extractall(to)
  return to

def tried(still, *words, says="", **env):
  """A check of this tree on a packed furb."""
  return subprocess.run([*map(str, words)], input=says, capture_output=True, text=True, cwd=TREE, env=os.environ | {"PYTHONPATH": str(TREE / "check"), "FURB_PLAYED": str(still / "furb"), "STILL": str(still)} | env)

def plays(still, olds=(), first=FIRST):
  """Why FIRST is red on a packed furb, or OVER from one of the older ones."""
  got = tried(still, sys.executable, "-B", "-c", PLAYS, *first, says="\n\n".join((OVER.replace(BACK, "") if "/v0.5.0/" in str(one) else OVER).replace("OLD", str(one)) for one in olds))
  return got.returncode and got.stderr[-9000:]

def main(new, *olds):
  those = [one for one in map(pathlib.Path, olds) if (one / f"furb-{TARGET}.tar.gz").exists()]  # the run before can have left none
  return plays(unpacks(pathlib.Path(new), AT / "new"), [unpacks(one, AT / "olds" / one.name) / "furb" for one in [*those, *published()]])

if __name__ == "__main__": sys.exit(main(*sys.argv[1:]) if sys.argv[1:] else __doc__)
