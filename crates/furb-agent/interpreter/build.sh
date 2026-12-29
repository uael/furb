#!/bin/sh
# build.sh [--lock] [OUT [WORK]]: makes interpreter.wasm and library.json in OUT from the source of CPython, and holds them to interpreter.lock.
#
# interpreter.lock, in TOML, is the one home of each sha256. An archive must match it before it is opened. --lock writes the digests of what this file
# and interpreter.c make now, and never those of the archives: a new version of one needs its line there first.
# The build takes nothing of its caller: no variable, no tool but those of the system and of the archives, no folder that exists.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd) CACHE=$HOME/.cache/furb/interpreter
PYTHON=Python-3.15.3 SDK=wasi-sdk-33.0-arm64-macos
LOCK=; [ "${1:-}" != --lock ] || { LOCK=1; shift; }
OUT=${1:-$CACHE} WORK=${2:-$CACHE/work.$$}
fail() { echo "build.sh: $*" >&2; exit 1; }
sum() { shasum -a 256 < "$1" | cut -c 1-64; }
rows() { for f; do echo "\"${f##*/}\" = \"$(sum "$f")\""; done; }
sums() {
  echo "[inputs]"; rows "$CACHE/$PYTHON.tar.xz" "$CACHE/$SDK.tar.gz" "$HERE/build.sh" "$HERE/interpreter.c"
  echo; echo "[outputs]"; rows "$1/interpreter.wasm" "$1/library.json"
}
fetch() {
  [ -f "$CACHE/$1" ] || { curl -fsSL -o "$CACHE/$1.$$" "$2/$1" && mv "$CACHE/$1.$$" "$CACHE/$1"; } || fail "$2/$1 did not come"
  grep -qxF "$(rows "$CACHE/$1")" "$HERE/interpreter.lock" || fail "$CACHE/$1 is not the archive that interpreter.lock names"
}

[ "$(uname -sm)" = "Darwin arm64" ] || fail "interpreter.lock names the compiler for Darwin arm64 alone, and this is $(uname -sm)"
mkdir -p "$CACHE" "$OUT"
fetch $PYTHON.tar.xz https://www.python.org/ftp/python/${PYTHON#Python-}
fetch $SDK.tar.gz https://github.com/WebAssembly/wasi-sdk/releases/download/wasi-sdk-33
if [ -z "$LOCK" ] && [ -f "$OUT/interpreter.wasm" ] && [ -f "$OUT/library.json" ] && [ "$(sums "$OUT")" = "$(cat "$HERE/interpreter.lock")" ]; then echo "$OUT holds what interpreter.lock names"; exit; fi

[ ! -e "$WORK" ] || fail "$WORK exists, and a build starts from nothing"
mkdir -p "$WORK/made"; WORK=$(cd "$WORK" && pwd) LOG=$OUT/build.log
[ -n "${2:-}" ] || trap 'rm -rf "$WORK"' EXIT
TOOL=$(uv python find 3.15) S=$WORK/$SDK T=$WORK/$PYTHON B=$WORK/$PYTHON/cross-build/wasm32-wasip1
# A compiler of Homebrew, a CPATH or a wasm-opt in the PATH, which clang runs unasked, would each change the bytes.
clean() { (cd "$T" && env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin HOME="$WORK" TMPDIR="$WORK" TERM=dumb LC_ALL=C TZ=UTC0 SOURCE_DATE_EPOCH="${EPOCH:-0}" PYTHONHASHSEED=0 PYTHON_CPU_COUNT=4 nice -n 19 "$@") >> "$LOG" 2>&1 || { tail -n 30 "$LOG" >&2; fail "$1 failed, and $LOG holds it all"; }; }

: > "$LOG"
tar -xzf "$CACHE/$SDK.tar.gz" -C "$WORK"; tar -xJf "$CACHE/$PYTHON.tar.xz" -C "$WORK"
clean "$TOOL" Platforms/WASI build-python -- --disable-test-modules
clean "$TOOL" Platforms/WASI configure-host --wasi-sdk "$S" --host-runner true -- --disable-test-modules --with-system-libmpdec=no --with-pymalloc
clean "$TOOL" Platforms/WASI make-host
# Python counts 1 MB of stack in the memory, and interpreter.c says what that asks of the host. No sandbox passes 1 GB.
clean "$S/bin/clang" --target=wasm32-wasip1 -nostartfiles --no-wasm-opt -O2 -Wall -Werror -DNDEBUG -I"$T/Include" -I"$B" \
  -D_WASI_EMULATED_SIGNAL -D_WASI_EMULATED_GETPID -D_WASI_EMULATED_PROCESS_CLOCKS "$HERE/interpreter.c" "$B/libpython3.15.a" "$B"/Modules/_hacl/*.a \
  "$B/Modules/expat/libexpat.a" "$B/Modules/_decimal/libmpdec/libmpdec.a" -lwasi-emulated-signal -lwasi-emulated-getpid \
  -lwasi-emulated-process-clocks -ldl -lpthread -lm -z stack-size=1048576 \
  -Wl,--no-entry,--stack-first,--max-memory=1073741824,--wrap=_Py_Dealloc,--strip-all -o "$WORK/made/interpreter.wasm"

cat > "$WORK/library.py" <<'END'
"""The library: each pure module by its name, after p for a package or m. It leaves out programs, tests, and packages that need C code that the interpreter lacks."""
import json, pathlib, sys, tokenize
OUT = {"__phello__", "ctypes", "curses", "ensurepip", "idlelib", "site-packages", "sqlite3", "test", "tkinter", "turtle.py", "turtledemo", "venv"}
root, texts = pathlib.Path(sys.argv[1]), {}
for path in root.rglob("*.py"):
  parts = path.relative_to(root).parts
  if parts[0] in OUT: continue
  with path.open("rb") as f:
    if tokenize.detect_encoding(f.readline)[0] not in ("utf-8", "utf-8-sig"): sys.exit(f"{path} is not in UTF-8")
  package = parts[-1] == "__init__.py"
  texts[".".join(parts[:-1] if package else [*parts[:-1], path.stem])] = "mp"[package] + path.read_text("utf-8")
texts["_sysconfigdata__wasi_wasm32-wasi"] = "mbuild_time_vars = {}\n"  # the real one names the folder of the build
with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as f: json.dump(dict(sorted(texts.items())), f, ensure_ascii=False, indent=0)
END
clean "$T"/cross-build/*-darwin/python.exe -I "$WORK/library.py" "$T/Lib" "$WORK/made/library.json"

! LC_ALL=C grep -aqF -e "$WORK" -e "$HOME" "$WORK/made/interpreter.wasm" "$WORK/made/library.json" || fail "an output holds a path of this machine"
MADE=$(sums "$WORK/made")
mv "$WORK/made/interpreter.wasm" "$WORK/made/library.json" "$OUT"
[ -z "$LOCK" ] || echo "$MADE" > "$HERE/interpreter.lock"
[ "$MADE" = "$(cat "$HERE/interpreter.lock")" ] || { echo "$MADE" | diff "$HERE/interpreter.lock" - >&2 || :; fail "this build is not the one that interpreter.lock names"; }
echo "$OUT holds what interpreter.lock names"
