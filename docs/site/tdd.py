"""tdd: fix a bug test first, with the new test locked until it passes."""
import shlex

_RUN = "PYTHONPATH=src python -m pytest -q --color=no"
_locked = set()

def write(path, text=None):
    target = path.path if text is None else path
    if normpath(join(me.cwd, target)) in _locked: raise Refused(f"{target} holds the test of a running tdd(): fix the code, not the test")
    return below["write"](path, text)

async def tdd(bug: str):
    """Fix a bug test first: you are asked for a test, which must fail, then at most five times for a fix, and the test file may not change. One bug at a time."""
    got = await ask({"file": str, "test": str}, f"Bug: {bug}\nWrite one new test in tests/ that fails because of this bug. Change no code under src/ yet. Answer with its file and its pytest id, as tests/test_x.py::test_name.", me.name)
    file, test = got["file"], got["test"]
    if not (file.startswith("tests/") and test.startswith(file + "::")): raise Refused(f"No test of {file} in tests/: {test}")
    one = f"{_RUN} {shlex.quote(test)}"
    first = await bash(one, ok=None)
    if first.code != 1: raise Refused(f"The new test has to fail first, but {test} ended with code {first.code}:\n{shorten(first, 3000)}")
    kept = str(await bash(f"cat {shlex.quote(file)}"))
    path, said = normpath(join(me.cwd, file)), shorten(first, 3000)
    _locked.add(path)
    try:
        for n in range(1, 6):
            note = await ask(str, f"Try {n} of 5. Fix this bug in the code: {bug}\n"
                f"Do not change {file}. The last run said:\n{said}\n"
                "Answer with what you changed.", me.name)
            if await bash(f"cat {shlex.quote(file)}", ok=None) != kept:
                await bash(f"cat > {shlex.quote(file)}", stdin=kept)
                said = f"You changed {file}. It is restored, and this try is lost."
                continue
            run = await bash(one, ok=None)
            if not run.code:
                run = await bash(f"{_RUN} tests", ok=None)
            if not run.code:
                return f"fixed in try {n}: {note}"
            said = shorten(run, 3000)
        raise Refused(f"Gave up after five tries on: {bug}\n{test} stays in place. The last run said:\n{said}")
    finally: _locked.discard(path)
