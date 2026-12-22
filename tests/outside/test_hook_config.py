import re
from pathlib import Path

import pytest
import yaml

CONFIG = Path(__file__).resolve().parents[2] / ".pre-commit-config.yaml"


def hooks() -> dict[str, dict]:
  loaded = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
  return {one["id"]: one for repo in loaded["repos"] for one in repo["hooks"]}


def test_each_hook_needs_no_build_and_a_run_by_hand_starts_each_one() -> None:
  # The gates that build are lanes of cargo xtask check: no hook keeps a stage of its own for them.
  loaded = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
  assert loaded["default_stages"] == ["pre-commit"]
  assert [name for name, one in hooks().items() if "stages" in one] == []


@pytest.mark.parametrize("hook", ["ty"])
@pytest.mark.parametrize(
  ("path", "runs"),
  [
    ("src/furb/engine.py", True),
    ("tests/test_peek.py", True),
    (".furb/skills/lane/lane.py", True),
    ("pyproject.toml", True),
    ("crates/typescript/package.json", False),
    ("crates/typescript/src/session.ts", False),
    ("docs/models.md", False),
  ],
)
def test_the_hooks_of_the_suite_run_only_on_the_files_that_it_reads(hook: str, path: str, *, runs: bool) -> None:
  assert bool(re.search(hooks()[hook]["files"], path)) is runs
