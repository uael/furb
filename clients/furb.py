"""furb from Python: open a session, say, ask for a typed value, read what comes, stop.

Copy this file beside yours. It needs Python 3.9 and the program furb, and nothing else.

  from furb import Session
  slow = Session.of().ask("Which tests take over a second?", "list[str]")
"""
from __future__ import annotations
import contextlib, json, os, subprocess, uuid
from typing import Any, Iterator

FURB = os.environ.get("FURB", "furb")

class Fault(Exception):
  """Why furb did not do it, in its own words, with what the program of a run() had `printed` before."""
  def __init__(self, why: str, printed: str = ""):
    super().__init__(why)
    self.printed = printed

def _line(do: str, session: str = "", key: str = "", **words: Any) -> dict[str, Any]:
  return {"key": key or uuid.uuid4().hex, "in": session, "by": os.environ.get("FURB_SESSION", ""), "do": do, **words}

def _hears(line: dict[str, Any]) -> Iterator[tuple[str, Any]]:
  """Say a line to furb and hear all that comes. When furb begins anew meanwhile, the line is said again, and by its key it counts once."""
  while True:
    with subprocess.Popen([FURB, "link"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0) as furb:
      try:
        with contextlib.suppress(BrokenPipeError): furb.stdin.write(json.dumps(line).encode() + b"\n")
        for text in furb.stdout:
          [(kind, what)] = json.loads(text).items()
          if kind in ("kept", "given", "refused") and what["key"] != line["key"]: continue
          if kind == "refused": raise Fault(what["why"], what.get("printed") or "")
          yield kind, what
        if furb.wait(): raise Fault("furb link ended, and said why on stderr")
      finally: furb.kill()

def _told(wanted: str, line: dict[str, Any]) -> Any:
  with contextlib.closing(_hears(line)) as news: return next(what for kind, what in news if kind == wanted).get("value")

def sessions(folder: str | None = None) -> list[dict[str, Any]]:
  """Each open session of this machine, or of the project of a folder: its `id`, `name`, `folder`, what it `does` and more."""
  return _told("given", _line("sessions", folder=folder and os.path.realpath(folder)))

class Session:
  def __init__(self, id: str):
    """The one with this id or name, from any folder."""
    self.id = id

  @classmethod
  def of(cls, folder: str = ".") -> Session:
    """The last one of a folder, which a person can have open there too. With none there it begins."""
    here = os.path.realpath(folder)
    those = [one for one in sessions(here) if one["folder"] == here]
    return cls(max(those, key=lambda one: one["last"])["id"]) if those else cls.begin(here)

  @classmethod
  def begin(cls, folder: str = ".", name: str = "", model: str = "") -> Session:
    """One more in a folder, beside those that are there."""
    return cls(_told("given", _line("begin", folder=os.path.realpath(folder), name=name, model=model))["id"])

  def ask(self, text: str, type: str = "str", key: str = "") -> Any:
    """The answer, as a value of a type in the words of Python. It can take minutes. With a key it is asked once: the same key gives the same answer again."""
    return _told("given", _line("ask", self.id, key, text=text, type=type))

  def say(self, text: str, key: str = "") -> None:
    """Tell it something and go on."""
    _told("kept", _line("say", self.id, key, text=text))

  def run(self, code: str, key: str = "") -> str:
    """Run a program in it with no model between, for what that printed."""
    return _told("given", _line("run", self.id, key, code=code))

  def stop(self) -> None:
    """Stop all that goes on there. What was done stays."""
    self.run("stop()")

  def watch(self, last: int = 0) -> Iterator[dict[str, Any]]:
    """Each row from this call on, behind the `last` ones before it: its `row`, `at`, and in `did` what it is. Pass over one that you do not know."""
    def rows() -> Iterator[Any]:
      with contextlib.closing(_hears(line := _line("open", self.id, most=last))) as news:
        yield next(what for kind, what in news if kind == "kept")
        for row in (row for kind, what in news if kind == "rows" for row in what["rows"]):
          line["after"] = row["row"]
          yield row
    news = rows()
    next(news)  # from here on nothing is missed, so what you say next is heard here
    return news
