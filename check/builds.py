"""builds.py: whether the Rust that is about to be committed compiles, as it would stand on main. Rust that does not stops all who work in this tree.

It asks for this machine and for Linux, which on a Mac needs `rustup target add x86_64-unknown-linux-gnu` once and no compiler of C. Without that target GitHub alone says it.
check/hooks/pre-commit asks it for each commit with Rust. It lays the index of that commit, and no open edit, into target/commit, where only what changed is compiled again.
When HEAD does not compile either, it says so and lets the commit in, since that may be a part of the repair. `builds.py REV` says it of a commit."""
import fcntl, os, pathlib, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
AT = ROOT / "target/commit"
LINUX = "x86_64-unknown-linux-gnu"

def git(*words): return subprocess.run(["git", *words], cwd=ROOT, check=True, stdout=subprocess.PIPE).stdout

def fails(tree):
  """What the compiler says against this tree, or nothing."""
  shutil.rmtree(AT / "new", ignore_errors=True)
  (AT / "new").mkdir(parents=True)
  subprocess.run(["tar", "x", "-C", AT / "new"], input=git("archive", tree), check=True)
  subprocess.run(["rsync", "-rlc", "--delete", f"{AT}/new/", f"{AT}/tree/"], check=True)  # by their bytes, so what is as before keeps its time
  env = {name: value for name, value in os.environ.items() if name[:4] != "GIT_"} | {"CARGO_TARGET_DIR": str(AT / "target"), "CARGO_BUILD_WARNINGS": "warn"}
  env |= {f"{tool}_{LINUX.replace('-', '_')}": "/usr/bin/true" for tool in ("CC", "CXX", "AR")}  # a check links nothing, so what is of C may be empty
  std = subprocess.run(["rustc", "--print", "target-libdir", "--target", LINUX], cwd=ROOT, stdout=subprocess.PIPE, text=True).stdout.strip()
  for where in [], ["--target", LINUX] * (sys.platform != "linux" and os.path.isdir(std)):
    got = subprocess.run(["cargo", "check", "-q", "--locked", "--workspace", *where], cwd=AT / "tree", env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if got.returncode: return f"{' for Linux:' * bool(where)}\n{got.stderr.decode(errors='replace')[-3000:]}".strip()
  return ""

def main():
  AT.mkdir(parents=True, exist_ok=True)
  with open(AT / "lock", "w") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)  # two commits at once share this folder
    if not (why := fails(sys.argv[1] if sys.argv[1:] else git("write-tree").decode().strip())): return 0
    if not sys.argv[1:] and fails("HEAD"): return print("The Rust of HEAD does not compile either, so this commit goes in. Repair that first", file=sys.stderr)
  return print(f"{why}\nREFUSED: the Rust of this commit does not compile without what stays open in the tree. Commit both together, or ask who has the rest open", file=sys.stderr) or 1

if __name__ == "__main__": sys.exit(main())
