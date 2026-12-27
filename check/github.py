"""github.py: plays single stories of the last commit on a machine of GitHub, with your open files, and prints all that stood there. No place of this machine is taken.

python3 -B check/github.py [--mac] [--times=12] way.name .. [-- PATH ..]     these files go along as they lie open in the tree. It is Linux, and with --mac a Mac, only for what Linux cannot say: the account has five
With --times each story plays so often, as check/times.py does: so ask for a new or a changed one, which may be red by chance.
With no Rust among them, nor in a commit since the newest run that built, it takes the program of that run, else it builds, half a minute, on what main compiled last. It pushes one commit to a branch of its own that goes
once its run began, and touches neither the tree nor its index. Nobody waits for a place here, so take it for each play of over a minute, and for what is red on Linux alone."""
import os, pathlib, re, subprocess, sys, tempfile, time
from reds import REPO, ROOT

HEAD = """name: linux
on: { push: { branches: [BRANCH] } }
permissions: { contents: read, actions: read }
env: { UV_NO_PROJECT: "1", UV_PYTHON: "3.14", PYTHONDONTWRITEBYTECODE: "1", GH_TOKEN: "${{ github.token }}" }
jobs:
  JOB:
    runs-on: ubuntu-latest
    timeout-minutes: 40
    steps:
      - uses: actions/checkout@v7
        with: { fetch-depth: 0 }
      - run: curl -LsSf https://astral.sh/uv/install.sh | sh
"""
BUILDS = """      - uses: actions/cache/restore@v6
        with: { path: out, key: "interpreter-${{ hashFiles('crates/furb-agent/interpreter/interpreter.lock') }}", enableCrossOsArchive: true, fail-on-cache-miss: true }
      - uses: actions/cache/restore@v6
        with:
          path: "~/.cargo/registry\\ntarget"KEPT
      - run: mkdir -p ~/.cache/furb/interpreter && cp -R out/. ~/.cache/furb/interpreter && cargo build -p furb
        env: { CARGO_PROFILE_DEV_OPT_LEVEL: "1" }
"""
TAKES = """      - run: |
          gh run download RUN -n furb-Linux -D "$RUNNER_TEMP"
          tar xzf "$RUNNER_TEMP/furb.tar.gz" -C ~ .cache .cargo && tar xzf "$RUNNER_TEMP/furb.tar.gz" target
"""
PLAYS = """      - env: { FURB_PLAYED: "${{ github.workspace }}/target/debug/furb" }
        run: |
          ln -s ~/.cache/furb/interpreter interpreter
FIRST          plays() { uv run -q --with pyte python -B TIMEScheck/play.py $1 > "$RUNNER_TEMP/$1" 2>&1 || echo "RED $1" >> "$RUNNER_TEMP/$1"; }
          export -f plays; printf '%s\\n' NAMES | xargs -P SIDE -n 1 bash -c 'plays "$0"'
          for one in NAMES; do echo "### $one"; cat "$RUNNER_TEMP/$one"; done
"""
FIRST = "          uv run -q --with pyte python -B check/play.py work-day.thin > /dev/null 2>&1 || true\n"  # what was built has no interpreter yet, and a changed text asks for a new image of it: the first one makes it for all

def ran(*words, stdin=None, fails=False, **env):
  got = subprocess.run([*map(str, words)], input=stdin, capture_output=True, text=True, env={**os.environ, **env}, cwd=ROOT)
  if got.returncode and not fails: sys.exit(f"{' '.join(map(str, words))[:200]}: {got.stderr.strip()[-600:]}")
  return got.stdout.strip()

def newest(name):
  """The newest run of main that left a file of this name, and its commit."""
  return ran("gh", "api", f"repos/{REPO}/actions/artifacts?name={name}&per_page=20", "-q", '[.artifacts[].workflow_run | select(.head_branch == "main")][0] | .id, .head_sha').split()

def main(words):
  system, times = "macOS" if "--mac" in words else "Linux", next((one[8:] for one in words if one[:8] == "--times="), "")
  words = [one for one in words if one != "--mac" and one[:8] != "--times="]
  names, paths = (words[:words.index("--")], words[words.index("--") + 1:]) if "--" in words else (words, [])
  if not names: sys.exit(__doc__)
  paths = paths and ran("git", "status", "--porcelain", "-uall", "--no-renames", "--", *paths).split()[1::2]  # of a folder what is open in it
  stories = pathlib.Path(ROOT, "check/stories.toml").read_text()
  if lost := [one for one in names if "." in one and not re.search(r"(?ms)^\[{}\]$(?:(?!^\[).)*?^{}".format(*map(re.escape, one.split(".", 1))), stories)]: sys.exit(f"No story here is named {', '.join(lost)}, so no machine is asked")
  is_rust = lambda those: any(one.endswith((".rs", ".toml")) and one.startswith(("crates/", "Cargo")) for one in those)
  older = lambda sha: is_rust(ran("git", "diff", "--name-only", sha, "HEAD").split("\n"))
  (made, since), branch = newest(f"furb-{system}"), f"try-linux-{os.getpid()}"
  rust = is_rust(paths) or older(since)
  kept = re.search(r"\n +key: prove-.*\n +restore-keys: .*", pathlib.Path(ROOT, ".github/workflows/prove.yml").read_text())[0]  # the job has the name of the one that keeps it
  yml = HEAD.replace("BRANCH", branch).replace("JOB", {"macOS": "plays-mac"}.get(system, "plays-linux")) + (BUILDS.replace("KEPT", kept) if rust else TAKES.replace("RUN", made).replace("furb-Linux", f"furb-{system}")) + PLAYS.replace("NAMES", " ".join(names)).replace("TIMES", f"check/times.py {times} python -B " if times else "").replace("FIRST", FIRST).replace("SIDE", "1" if times else "4")
  if system == "macOS": yml = yml.replace("ubuntu-latest", "macos-15")
  head = ran("git", "rev-parse", "HEAD")
  with tempfile.TemporaryDirectory() as at:
    env = {"GIT_INDEX_FILE": at + "/index"}
    ran("git", "read-tree", head, **env)
    for path, text in [(".github/workflows/linux.yml", yml), *((one, pathlib.Path(ROOT, one).read_text()) for one in paths)]:
      ran("git", "update-index", "--add", "--cacheinfo", f"100644,{ran('git', 'hash-object', '-w', '--stdin', stdin=text)},{path}", **env)
    ran("git", "update-index", "--force-remove", ".github/workflows/prove.yml", **env)
    sha = ran("git", "commit-tree", ran("git", "write-tree", **env), "-p", head, "-m", "Single stories play on Linux")
  ran("git", "push", "-q", "origin", f"{sha}:refs/heads/{branch}")
  try:
    for _ in range(40):
      if run := ran("gh", "run", "list", "-R", REPO, "--branch", branch, "--limit", 1, "--json", "databaseId", "--jq", ".[].databaseId"): break
      time.sleep(3)
    else: sys.exit(f"GitHub began no run within two minutes. `git remote get-url origin` has to name {REPO}, and here it names {ran('git', 'remote', 'get-url', 'origin')}")
  finally: ran("git", "push", "-q", "origin", "--delete", branch, fails=True)  # its run goes on by the commit, so who is killed as he waits leaves no branch
  while ran("gh", "api", f"repos/{REPO}/actions/runs/{run}", "-q", ".status", fails=True) != "completed": time.sleep(6)  # `gh run watch` asks four things each time, and all agents here share 5,000 an hour
  rows = [row.split("\t", 2)[-1][29:] for row in ran("gh", "run", "view", run, "-R", REPO, "--log").split("\n")]
  begin = next((n for n, row in enumerate(rows) if row.startswith("### ")), 0)
  end = next((n for n in range(begin, len(rows)) if rows[n].startswith(("Post job", " Post job"))), len(rows))
  print(f"run {run}, on {head[:9]}", *rows[begin:end], sep="\n")
  sys.exit(any(row.startswith("RED ") for row in rows[begin:end]) or not begin)

if __name__ == "__main__": main(sys.argv[1:])
