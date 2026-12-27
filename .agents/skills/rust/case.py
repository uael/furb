#!/usr/bin/env python3
"""case.py: judge one claim about Rust, a crate or a lint in seconds, with no cargo, so with no wait for its lock.

  uv run .agents/skills/rust/case.py run FILE [CRATE]...     compile FILE and run it, or its tests when it has no `fn main`
  uv run .agents/skills/rust/case.py lints FILE [CRATE]...   tell what clippy says of it by Cargo.toml of this workspace
  uv run .agents/skills/rust/case.py doc PAGE PATTERN        tell the lines of a page of the installed documentation, as `std/fs/struct.File try_lock`

A CRATE is one that this workspace has built, such as `rustix` or `serde_json`, with the features that it has here.
Exit 1 says that it did not compile, that it failed, that a lint fired, or that nothing matched."""
import html, json, os, pathlib, re, subprocess, sys, tempfile, tomllib

ROOT = pathlib.Path(__file__).resolve().parents[3]


def told(*command, **more):
  return subprocess.run([str(one) for one in command], cwd=ROOT, capture_output=True, text=True, **more)


def targets():
  main = ROOT / told("git", "rev-parse", "--git-common-dir").stdout.strip() / ".." / "target"
  given = os.environ.get("CARGO_TARGET_DIR")
  return [one for one in ([pathlib.Path(given)] if given else []) + [ROOT / "target", main.resolve()] if one.is_dir()]


def builds(target):
  """Each build in a target folder by the mark that cargo gave it: its folder, its time, and the marks of those from which it was made."""
  made = {}
  for note in target.glob("*/build/*/*/fingerprint/*.json"):
    if (mark := note.with_suffix("")).exists():
      made[int.from_bytes(bytes.fromhex(mark.read_text()), "little")] = note.parents[1], mark.stat().st_mtime, [one[3] for one in json.loads(note.read_text())["deps"]]
  return made


def externs(crates):
  """The flags for the newest build of furb that holds all these crates, so no two of them come from two builds."""
  if not crates: return []
  for made in map(builds, targets()):
    for root in sorted((mark for mark, (folder, _, _) in made.items() if folder.parent.name.startswith("furb")), key=lambda mark: -made[mark][1]):
      held = [root]
      for mark in held: held += [one for one in made[mark][2] if one in made and one not in held]  # it grows while it is walked
      outs = [made[mark][0] / "out" for mark in held]
      libs = [next((lib for out in outs for lib in out.glob(f"lib{crate.replace('-', '_')}-*.rlib")), None) for crate in crates]
      if all(libs): return [f"--extern={crate.replace('-', '_')}={lib}" for crate, lib in zip(crates, libs)] + [f"-Ldependency={out}" for out in outs]
  sys.exit(f"no build here holds {' and '.join(crates)}: build the workspace once")


def compiled(driver, file, crates, *flags, **more):
  file = pathlib.Path(file).resolve()
  kind = [] if re.search(r"^fn main", file.read_text(), re.M) else ["--test"]
  return told(driver, "--edition", "2024", *kind, file, *flags, *externs(crates), **more)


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
