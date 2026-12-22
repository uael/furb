from furb.engine import (
  HIDDEN,
  Act,
  Refused,
  Show,
  Text,
  act,
  controlled,
  get,
  peek,
  question,
  read,
  scope,
  span,
  standing,
  tell,
  tells,
  transcript,
  unquoted,
)

NAMES = ("AGENTS.md", "CLAUDE.md")
LOCAL = ("AGENTS.local.md", "CLAUDE.local.md")
HOME = 5
looks: dict[str, dict[str, Text | None]] = {}


def lacking(known: set[str]) -> Show:
  return lambda lines: [i for i, line in enumerate(lines, 1) if line not in known]


def remembered(path: str) -> bool:
  return path.replace("\\", "/").rsplit("/", 1)[-1] in (*NAMES, *LOCAL)


def joined(folder: str, name: str) -> str:
  return folder + name if folder.endswith(("/", "\\")) else folder + "/" + name


def looked(path: str, on: str, held: dict[str, Text | None]) -> Text | None:
  if path not in held:
    try:
      held[path] = read(path, HIDDEN, on)
    except Refused:
      held[path] = None
  return held[path]


def unlooked(on: str = "") -> None:
  looks[on] = {path: got for path, got in looks.get(on, {}).items() if not path.endswith(("/", "\\"))}


def pieces(path: str) -> list[str]:
  kept: list[str] = []
  for one in path.replace("\\", "/").split("/"):
    if one == ".." and kept and kept[-1] not in ("", ".."):
      kept.pop()
    elif one not in (".", "") or not kept:
      kept.append(one)
  return kept


def above_home() -> list[tuple[str, set[str] | None]]:
  home = pieces(str((standing()[HOME:] or [""])[0]))
  return [("/".join(home[:k]) or "/", None) for k in range(1, len(home))]


def folders(path: str, on: str, seen: dict[str, Text | None]) -> list[tuple[str, set[str] | None]]:
  found: list[tuple[str, set[str] | None]] = []
  here = looked("./", on, seen)
  if here is not None:
    parts = pieces(here.path)
    if parts[0] == "~":
      found += above_home()
    found += [("/".join(parts[:k]) or "/", None) for k in range(1, len(parts))]
    found.append((here.path, set(here.lines)))
    if "://" not in path:
      absolute = path.startswith(("/", "\\", "~")) or path[1:3] in (":/", ":\\")
      full = pieces(path if absolute else joined(here.path, path))
      held = here
      for one in full[len(parts) :] if full[: len(parts)] == parts else []:
        if one + "/" not in held.lines or (deeper := looked(joined(held.path, one + "/"), on, seen)) is None:
          break
        found.append((deeper.path, set(deeper.lines)))
        held = deeper
  users = [one for place in ("~/.agents/", "config://") if (one := looked(place, on, seen)) is not None]
  return [*((one.path, set(one.lines)) for one in users), *found]


def memory(path: str = ".", on: str = "") -> list[Text]:
  return minded(path, on, {})


def minded(path: str, on: str, seen: dict[str, Text | None]) -> list[Text]:
  was: dict[str, list[str]] = {}
  held: set[str] = set()
  for place, content in carried(on).items():
    was[place] = content.splitlines()
    if remembered(place):
      held |= {content, content + "\n"}
  for x in transcript(on):
    match x:
      case ("done", about, _, Text(place, content)) if (question(("read", about)) or question(("write", about))) and (
        (get(maker := get(about)[2]) and tells(maker)) or maker == "journal"
      ):
        was[place] = content.splitlines()
        if remembered(place):
          held.add(content)
  cached = {*seen}
  got: list[Text] = []
  for folder, names in folders(path, on, seen):
    for group in NAMES, LOCAL:
      found = at = None
      for entry in group:
        if (names is None or entry in names) and (found := looked(at := joined(folder, entry), on, seen)) is not None:
          break
      if found is not None and at in cached and found.content not in held:
        del seen[at]
        found = looked(at, on, seen)
      if (
        found is None
        or found.content in held
        or any(one.path == found.path or one.content == found.content for one in got)
      ):
        continue
      got.append(found)
      mine = set(found.lines)
      near = was.get(found.path, max(was.values(), key=lambda kept: len(set(kept) & mine), default=[]))
      changed = found.path in was or 2 * len(set(near) & mine) > len(mine) > 0
      removed = [*dict.fromkeys(one for one in near if one not in mine)] if changed else []
      tell(on, found.path, found, lacking(set(near)) if changed else span(1, -1), removed=removed or None)
  return got


def carried(on: str) -> dict[str, str]:
  """The text of each path that a tell of a read or a write of the chain shows, as the turns that a jump keeps with no
  done of their act, or that a checkpoint carries with no act of the life, so a file that the model of the chain read
  before a compaction or a crossing is known after it."""
  found: dict[str, str] = {}
  for x in transcript(on):
    match x:
      case ("tell", about, _, [str(), *_]) if (question(("read", about)) or question(("write", about))) and isinstance(
        got := peek(about), Text
      ):
        found[got.path] = got.content
      case ("tell", about, _, [str() as note, *_]) if (
        (question(("read", about)) or question(("write", about)))
        and get(about) is None
        and note.startswith(f"#{about}\n")
        and f"{about}_numbers = " not in note
      ):
        bound = dict(
          line.split(" = ", 1)
          for line in unquoted(note).splitlines()
          if line.startswith((f"{about}_path = ", f"{about}_text = "))
        )
        if len(bound) == 2:  # noqa: PLR2004
          found[eval(bound[f"{about}_path"])] = eval(bound[f"{about}_text"])  # noqa: S307
  return found


async def recall(on: str = "") -> Act:
  return remember(on)


def visited(id: str, before: set[str], about: str, got: object) -> str:
  made = get(about)
  if made is None or made[0] not in ("read", "write", "cd") or scope(about) != scope(id) or about in before:
    return ""
  if not question(("rung", made[2])) or (made[0] == "read" and str(made[4]).endswith(("/", "\\"))):
    return ""
  text = made[4] if made[0] == "write" and isinstance(got, Text) else got
  path = text if isinstance(text, str) else getattr(text, "path", "")
  return "" if "://" in path or remembered(path) else path


def remember(on: str = "") -> Act:
  def ear(id):
    yield "started", id
    before = {x[1] for kind in ("read", "write", "cd") for x in transcript(on, kind)}
    minded(".", on, looks.setdefault(on, {}))
    while True:
      match (yield {id, "read", "write", "cd", "stand"}):
        case ("done", about, _, got) if path := visited(id, before, about, got):
          if get(about)[0] != "read":
            unlooked(on)
          minded(path, on, looks.setdefault(on, {}))
        case ("done", about, *_) if question(("stand", about)) and not question(("rung", get(about)[2])):
          looks[on] = {}
          minded(".", on, looks[on])

  return act("remember", on, controlled(ear))
