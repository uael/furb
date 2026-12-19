"""The hooks of the tests run what the files of a run by hand reach, and a run with every file runs the whole set."""

import importlib.util
import os
import re
import shlex
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("reach", ROOT / "script" / "hooks" / "reach.py")
assert SPEC and SPEC.loader
reach = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reach)


def hooks() -> dict[str, dict]:
  loaded = yaml.safe_load((ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8"))
  return {one["id"]: one for repo in loaded["repos"] for one in repo["hooks"]}


def test_the_tests_of_the_crates_run_on_the_cache_of_the_tests_and_a_scratch_directory_left_in_it_fails_the_hook(
  tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  monkeypatch.setattr(reach, "cache", lambda: tmp_path)
  scratch = "pathlib.Path(os.environ['XDG_CACHE_HOME']) / 'furb' / 'scratch'"
  leave = f"import os, pathlib; ({scratch} / 'a').mkdir(parents=True); ({scratch} / '.reaped').write_text('')"
  assert reach.private([sys.executable, "-c", leave]) == 1
  # A scratch directory that stood before the run is no part of it, and a cache that a test keeps is no leak.
  keep = "import os, pathlib; (pathlib.Path(os.environ['XDG_CACHE_HOME']) / 'claude-models.json').write_text('')"
  assert reach.private([sys.executable, "-c", keep]) == 0
  assert reach.private([sys.executable, "-c", "raise SystemExit(3)"]) == 3


@pytest.mark.skipif(sys.platform == "win32", reason="the runner gives the cache of the tests on unix alone")
def test_the_runner_of_the_tests_of_the_crates_names_the_cache_that_the_hook_reads(tmp_path: Path) -> None:
  nextest = tomllib.loads((ROOT / ".config" / "nextest.toml").read_text(encoding="utf-8"))
  told = tmp_path / "env"
  told.write_text("", encoding="utf-8")
  setup = nextest["scripts"]["setup"]["cache"]["command"]
  subprocess.run(setup, cwd=ROOT, env={**os.environ, "NEXTEST_ENV": str(told)}, check=True)  # noqa: S603
  assert told.read_text(encoding="utf-8").splitlines() == [f"XDG_CACHE_HOME={reach.cache()}"]


def test_the_hooks_of_the_tests_give_all_the_files_of_the_run_to_the_reach_in_one_call() -> None:
  for name, kind in (("pytest", "pytest"), ("cargo-test", "cargo")):
    hook = hooks()[name]
    assert hook["entry"].endswith(f"python3 script/hooks/reach.py {kind}")
    assert hook.get("pass_filenames", True) and hook["require_serial"]


@pytest.mark.skipif(sys.platform == "win32", reason="the shims run in sh")
def test_each_hook_of_the_tests_starts_at_once_while_the_memory_is_tight(tmp_path: Path) -> None:
  # The kernel says level 4, critical, and cargo and uv are fakes that note their call: a hook that waits on memory
  # outlives its time, and a hook that starts calls its tool.
  shim, calls = tmp_path / "shim", tmp_path / "calls"
  shim.mkdir()
  fakes = {
    "sysctl": "echo 4",
    "memory_pressure": "echo 'System-wide memory free percentage: 3%'",
    "cargo": f'echo "cargo $*" >> {calls}',
    "uv": f'echo "uv $*" >> {calls}',
  }
  for name, body in fakes.items():
    (shim / name).write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
    (shim / name).chmod(0o755)
  env = {**os.environ, "PATH": f"{shim}{os.pathsep}{os.environ['PATH']}"}
  for name in ("pytest", "cargo-test", "clippy"):
    hook = hooks()[name]
    words = [*shlex.split(hook["entry"]), *(["src/furb/engine.py"] if hook.get("pass_filenames", True) else [])]
    got = subprocess.run(words, cwd=ROOT, env=env, timeout=20, capture_output=True, text=True, check=False)  # noqa: S603
    assert got.returncode == 0, name
  lines = calls.read_text(encoding="utf-8").splitlines()
  # Each hook of the tests builds first, outside the limit of its time, then runs the tests under it.
  assert [line.split()[:3] for line in lines] == [
    ["uv", "sync", "--inexact"],
    ["cargo", "xtask", "budget"],
    ["cargo", "nextest", "run"],
    ["cargo", "xtask", "budget"],
    ["cargo", "clippy", "--workspace"],
  ]
  assert " pytest -- uv run --no-sync " in lines[1] and " cargo -- cargo nextest run " in lines[3]
  assert lines[2].endswith("--no-run") and not lines[3].endswith("--no-run")


def test_only_the_watcher_reads_the_memory() -> None:
  tools = [*(ROOT / "script").rglob("*"), *(ROOT / "crates" / "xtask" / "src").rglob("*")]
  readers = [p.name for p in tools if p.is_file() and b"memorystatus" in p.read_bytes()]
  assert readers == ["memwatch.rs"]


def test_a_file_of_the_engine_of_the_crate_or_of_a_manifest_reaches_the_whole_suite() -> None:
  for path in ("src/furb/engine.py", "src/world/files.rs", "pyproject.toml", "Cargo.lock", "tests/conftest.py"):
    assert reach.suite([path]) is None


def test_a_script_reaches_the_tests_that_name_it_and_no_other() -> None:
  assert "tests/outside/test_title_script.py" in reach.suite(["crates/xtask/python/title.py"])
  assert "tests/test_boot.py" not in reach.suite(["crates/xtask/python/title.py"])
  assert "tests/outside/test_contract_diff.py" in reach.suite(["crates/xtask/python/contract.py"])


def test_a_file_of_a_skill_reaches_its_tests_and_the_hygiene_laws() -> None:
  assert reach.suite([".agents/skills/memory/memory.py"]) == [".agents/skills/memory/test", "tests/test_hygiene.py"]


def test_a_file_of_a_crate_reaches_that_crate_and_a_manifest_the_workspace() -> None:
  assert reach.crates(["crates/host/src/daemon.rs"]) == ["furb-host"]
  assert reach.crates(["src/engine.rs", "crates/cli/src/main.rs"]) == ["furb", "furb-cli"]
  assert reach.crates(["src/engine.rs", "Cargo.toml"]) is None


def test_each_file_of_the_harness_is_a_file_that_git_holds_and_reaches_the_whole_suite() -> None:
  for path in reach.HARNESS:
    assert (ROOT / path).is_file()
    assert reach.suite([path]) is None


def test_every_file_of_the_tree_reaches_the_whole_set_as_a_run_with_all_files_gives_it() -> None:
  every = ["crates/xtask/python/tokens.py", "src/furb/engine.py", "Cargo.toml", "crates/host/src/daemon.rs"]
  assert reach.suite(every) is None and reach.crates(every) is None


def test_a_selection_of_tests_runs_with_no_coverage_and_the_whole_suite_keeps_it() -> None:
  got = reach.command("pytest", ["crates/xtask/python/title.py"])
  assert got[:6] == ["uv", "run", "--no-sync", "pytest", "-q", "--no-cov"]
  assert "tests/outside/test_title_script.py" in got[6:]
  assert reach.command("pytest", ["src/furb/engine.py"]) == ["uv", "run", "--no-sync", "pytest", "-q"]
  assert reach.command("pytest", ["crates/typescript/src/session.ts"]) is None


def test_a_contract_test_an_official_skill_test_and_a_project_contract_reach_the_hygiene_laws() -> None:
  laws = "tests/test_hygiene.py"
  assert laws in reach.suite(["tests/test_peek.py"])
  assert laws in reach.suite([".agents/skills/memory/test/test_memory.py"])
  assert laws in reach.suite([".furb/skills/pr/pr.py"])
  assert laws in reach.suite([".furb/skills/pr/test/test_commit.py"])
  assert laws not in reach.suite(["tests/outside/test_scope_step.py"])


def test_a_file_of_each_crate_with_tests_reaches_its_hook_and_its_crate() -> None:
  workspace = tomllib.loads((ROOT / "Cargo.toml").read_text(encoding="utf-8"))["workspace"]
  found = (
    one.parent.relative_to(ROOT).as_posix() for glob in workspace["members"] for one in ROOT.glob(f"{glob}/Cargo.toml")
  )
  members = sorted(set(found) - set(workspace.get("exclude", [])))
  assert "crates/host" in members
  files = re.compile(hooks()["cargo-test"]["files"])
  # The addon of N-API and furb-hack hold no test of their own: the addon gives the crate, whose files reach the hook,
  # and cargo hakari writes furb-hack from the manifests.
  for member in (one for one in members if one not in ("crates/typescript", "crates/hack")):
    name = tomllib.loads((ROOT / member / "Cargo.toml").read_text(encoding="utf-8"))["package"]["name"]
    assert files.search(f"{member}/src/lib.rs"), member
    assert reach.crates([f"{member}/src/lib.rs"]) == [name], member
  assert reach.command("cargo", ["crates/xtask/src/main.rs"]) == ["cargo", "nextest", "run", "-p", "xtask"]
  assert reach.command("cargo", ["crates/client/src/context.rs"]) == ["cargo", "nextest", "run", "-p", "furb-client"]
  typed = ["cargo", "nextest", "run", "-p", "furb-window", "--features", "furb/typescript"]
  assert reach.command("cargo", ["crates/window/src/context.rs"]) == typed
