#!/usr/bin/env python3
"""case.py: judge one claim about Rust, a crate or a lint in seconds, with no cargo, so with no wait for its lock.

  uv run .agents/skills/rust/case.py run FILE [CRATE]...     compile FILE and run it, or its tests when it has no `fn main`
  uv run .agents/skills/rust/case.py lints FILE [CRATE]...   tell what clippy says of it by Cargo.toml of this workspace
  uv run .agents/skills/rust/case.py doc PAGE PATTERN        tell the lines of a page of the installed documentation, as `std/fs/struct.File try_lock`

A CRATE is one that this workspace has built, such as `rustix` or `serde_json`, with the features that it has here.
Exit 1 says that it did not compile, that it failed, that a lint fired, or that nothing matched."""
import html, itertools, json, os, pathlib, re, subprocess, sys, tempfile, tomllib

ROOT = pathlib.Path(__file__).resolve().parents[3]
# These say that two libraries come from two builds, so another pair of them can still fit.
APART = re.compile(r"E0514|E0460|E0463|E0786|multiple different versions")


def told(*command, **more):
  return subprocess.run([str(one) for one in command], cwd=ROOT, capture_output=True, text=True, **more)


def targets():
  main = ROOT / told("git", "rev-parse", "--git-common-dir").stdout.strip() / ".." / "target"
  given = os.environ.get("CARGO_TARGET_DIR")
  return [one for one in ([pathlib.Path(given)] if given else []) + [ROOT / "target", main.resolve()] if one.is_dir()]


def externs(crates):
  """The flags for each set of libraries that can belong together, the newest first."""
  if not crates: return [[]]
  sets = []
  for target in targets():
    found = [sorted((one for place in ("*/deps", "*/build/*/*/out") for one in target.glob(f"{place}/lib{crate.replace('-', '_')}-*.rlib")),
                    key=lambda one: one.stat().st_mtime, reverse=True)[:4] for crate in crates]
    if not all(found): continue
    around = [part for place in ("*/deps", "*/build/*/*/out") for one in target.glob(place) for part in ("-L", f"dependency={one}")]
    for some in itertools.product(*found):
      sets.append([part for crate, one in zip(crates, some) for part in ("--extern", f"{crate.replace('-', '_')}={one}")] + around)
  if not sets: sys.exit(f"no target folder holds {' and '.join(crates)}: build the workspace once")
  return sets


def compiled(driver, file, crates, *flags, **more):
  file = pathlib.Path(file).resolve()
  kind = [] if re.search(r"^fn main", file.read_text(), re.M) else ["--test"]
  for some in externs(crates):
    got = told(driver, "--edition", "2024", *kind, file, *flags, *some, **more)
    if not APART.search(got.stderr): break
  return got


def run(file, *crates):
  with tempfile.TemporaryDirectory() as folder:
    got = compiled("rustc", file, crates, "-o", f"{folder}/case")
    if got.returncode: sys.exit(got.stderr)
    sys.exit(subprocess.run([f"{folder}/case"]).returncode and 1)


def lints(file, *crates):
  rules = []
  for tool, some in tomllib.loads((ROOT / "Cargo.toml").read_text())["workspace"]["lints"].items():
    for name, rule in some.items():
      rule = rule if isinstance(rule, dict) else {"level": rule}
      rules.append((rule.get("priority", 0), f"--{rule['level']}={name if tool == 'rust' else f'{tool}::{name}'}"))
  flags = [flag for _, flag in sorted(rules, key=lambda one: one[0])]
  with tempfile.TemporaryDirectory() as folder:
    got = compiled("clippy-driver", file, crates, *flags, "--error-format=json", "--emit=metadata", "-o", f"{folder}/case.rmeta",
                   env={**os.environ, "CLIPPY_CONF_DIR": str(ROOT)})
  fired = 0
  for line in got.stderr.splitlines():
    one = json.loads(line) if line.startswith("{") else {"message": line, "spans": [], "code": None, "level": "said"}
    if not (one.get("spans") or one.get("code")): continue
    fired += 1
    at = next((spot["line_start"] for spot in one["spans"] if spot["is_primary"]), 0)
    print(f"{at}: {(one['code'] or {}).get('code', one['level'])}: {one['message']}")
  print(f"{len(rules)} rules, {fired} findings")
  sys.exit(1 if fired or got.returncode else 0)


def doc(page, pattern):
  path = pathlib.Path(told("rustc", "--print", "sysroot").stdout.strip()) / "share/doc/rust/html" / (page.removesuffix(".html") + ".html")
  if not path.exists(): sys.exit(f"no page {path}: rustup component add rust-docs")
  text = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<(script|style|nav).*?</\1>", "", path.read_text(), flags=re.S)))
  lines = [one for one in text.splitlines() if one.strip()]
  shown = sorted({at for i, one in enumerate(lines) if re.search(pattern, one, re.I) for at in range(i, min(i + 7, len(lines)))})
  for last, at in zip([None, *shown], shown):
    print(("" if last is None or at == last + 1 else "--\n") + lines[at])
  sys.exit(not shown)


if __name__ == "__main__":
  verb = {"run": run, "lints": lints, "doc": doc}.get(" ".join(sys.argv[1:2]))
  if not verb or len(sys.argv) < 3 or verb is doc and len(sys.argv) != 4: sys.exit(__doc__)
  verb(*sys.argv[2:])
