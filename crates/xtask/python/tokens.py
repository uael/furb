"""Print the cost of the engine, of the doctrine and of the default kits in tokens of o200k_base, against their walls.

The hygiene laws hold the same count, from the same code: `tests/test_hygiene.py` imports it from here. It builds
nothing. `--doctrine` and `--engine` print one count, and `--stdin` counts a draft of the doctrine read from
stdin. The engine that a model reads is the minified `engine.py`, which only the build of the crate makes, so this
script looks for the newest copy of it that is the program on disk: the one in the installed `furb_monty`, then each
`system.py` that cargo left in `target`. When no copy is current, it says which command makes one.
"""

import ast
import sys
import tomllib
from pathlib import Path

import tiktoken

try:
  from furb_monty._monty import SYSTEM
except ImportError:
  SYSTEM = ""

ROOT = Path(__file__).resolve().parents[3]
ENGINE = ROOT / "src" / "furb" / "engine.py"
# What the engine may cost the model that reads it, counted with o200k_base as law 5 says: a wall, and a shape that
# will not fit under it is a shape not found yet. BUDGET is one token over the cost of the engine at its last change,
# so an engine item that adds tokens raises it by its measured cost. The doctrine of furb, which every chain reads in
# a turn of its setup, gets one thousand. The setup shows each default kit too, so what all of them say together has
# its own wall: a kit that grows past it says less, or plays by default no more.
BUDGET = 9000
DOCTRINE = 1_000
KITS = 7_000
QUOTE = (ROOT / "DOCTRINE.md").read_text(encoding="utf-8")


MISSING = (
  "no minified engine is the program of src/furb/engine.py: run `cargo check`, whose build script makes it, "
  "or `uv sync`, and run this again\n"
)


def tokens(text: str) -> int:
  return len(tiktoken.get_encoding("o200k_base").encode(text))


def engine_tokens(system: str) -> int:
  return tokens(system)


def doctrine_tokens(quote: str = QUOTE) -> int:
  return tokens(f"<s:doctrine>\n{quote}</s:doctrine>")


def kits_told() -> dict[str, str]:
  """What the setup shows of each kit that plays by default: its interface, or its word when it names none."""
  told: dict[str, str] = {}
  for manifest in sorted((ROOT / ".agents" / "skills").glob("*/furb.toml")):
    kit = tomllib.loads(manifest.read_text(encoding="utf-8"))
    if kit.get("default"):
      told[kit["name"]] = manifest.with_name(kit.get("interface") or kit["word"]).read_text(encoding="utf-8")
  return told


def current(system: str) -> bool:
  return ast.dump(ast.parse(system)) == ast.dump(ast.parse(ENGINE.read_text(encoding="utf-8")))


def copies() -> list[tuple[str, str]]:
  found: list[tuple[str, str]] = []
  if SYSTEM:
    found.append(("the installed furb_monty", SYSTEM))
  built = sorted(ROOT.glob("target/*/build/furb/*/out/system.py"), key=lambda one: one.stat().st_mtime, reverse=True)
  return found + [(str(one.relative_to(ROOT)), one.read_text(encoding="utf-8")) for one in built]


def engine_count() -> tuple[int, str] | None:
  for where, system in copies():
    try:
      if current(system):
        return engine_tokens(system), where
    except SyntaxError:
      continue
  return None


def main(args: list[str]) -> int:
  if args in (["--stdin"], ["--doctrine"]):
    spent = doctrine_tokens(sys.stdin.read() if args == ["--stdin"] else QUOTE)
    sys.stdout.write(f"{spent}\n")
    return int(spent > DOCTRINE)
  if args == ["--engine"]:
    found = engine_count()
    if found is None:
      sys.stderr.write(MISSING)
      return 1
    sys.stdout.write(f"{found[0]}\n")
    return int(found[0] >= BUDGET)
  if args:
    sys.stderr.write("usage: tokens.py [--doctrine | --engine | --stdin]\n")
    return 2
  spent = doctrine_tokens()
  over = spent > DOCTRINE
  sys.stdout.write(f"the doctrine costs {spent} tokens, against the wall of {DOCTRINE}{' (over)' if over else ''}\n")
  kits = {name: tokens(text) for name, text in kits_told().items()}
  told = sum(kits.values())
  over |= told > KITS
  each = ", ".join(f"{name} {spent}" for name, spent in kits.items())
  sys.stdout.write(f"the default kits tell {told} tokens, against the wall of {KITS}: {each}\n")
  found = engine_count()
  if found is None:
    sys.stderr.write(MISSING)
    return 1
  sys.stdout.write(f"the engine costs {found[0]} tokens, against the wall of {BUDGET}, counted in {found[1]}\n")
  return int(over or found[0] >= BUDGET)


if __name__ == "__main__":
  sys.exit(main(sys.argv[1:]))
