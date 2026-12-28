"""The sessions of Claude Code, each as lines of JSON below ~/.claude/projects, and one of them for an agent that goes on with it."""
import base64, glob, json, os, re, sys

HEAD, TAIL = 1 << 16, 1 << 18  # a session holds up to 223 MB, so the list reads its two ends
MOST = 100_000  # letters that an agent reads of a session
NOT_HIS = "<task-notification", "<local-command-", "<system-reminder", "<bash-", "[Request interrupted", "Caveat: The messages below"

def _coded(path): return re.sub(r"[^A-Za-z0-9]", "-", path)
def _part(those, key):
  got = those.get(key) if isinstance(those, dict) else None
  return got if isinstance(got, dict) else {}
def _row(line):
  """A row, and {} for a line that is none, as the last one of a session in use can be."""
  try: row = json.loads(line)
  except ValueError: return {}
  return row if isinstance(row, dict) else {}
def _plain(content):
  """The text of a content, with a mark for each image in it."""
  if isinstance(content, str): return content
  return "\n".join("[image]" if one.get("type") == "image" else one.get("text") or "" for one in content or [] if isinstance(one, dict) and one.get("type") in ("text", "image"))
def _those(row, kind):
  content = _part(row, "attachment").get("prompt") or _part(row, "message").get("content")
  return [one for one in content if isinstance(one, dict) and one.get("type") == kind] if isinstance(content, list) else []
def _results(row): return _those(row, "tool_result")

def _his(row):
  """What the person said by this row. A program writes most rows of the type user."""
  if row.get("type") == "attachment":  # what he sent while the agent worked
    one = _part(row, "attachment")
    his = one.get("type") == "queued_command" and one.get("commandMode", "prompt") == "prompt" and not one.get("isMeta") and _part(one, "origin").get("kind", "human") == "human"
    return _plain(one.get("prompt")) if his else ""
  if row.get("type") != "user" or row.get("isCompactSummary"): return ""
  if _results(row):
    if answers := _part(row.get("toolUseResult"), "answers"): return "\n".join("%s\n→ %s" % (asked, ", ".join(map(str, said)) if isinstance(said, list) else said) for asked, said in answers.items())
    return "\n".join(filter(None, (_plain(one.get("content")).partition("the user said:")[2].strip() for one in _results(row) if one.get("is_error"))))
  if row.get("isMeta") or _part(row, "origin").get("kind", "human") != "human" or row.get("promptSource") == "system" or row.get("turnOrigin") in ("peer", "task_notification", "scheduled"): return ""
  text = _plain(_part(row, "message").get("content")).strip()
  if text.startswith("<command-"):
    name, words = [(re.search("<command-%s>(.*?)</command-" % one, text, re.S) or ["", ""])[1].strip() for one in ("name", "args")]
    return ("/%s %s" % (name.lstrip("/"), words)).strip() if name else ""
  if shell := re.match(r"<bash-input>(.*?)</bash-input>", text, re.S): return "! " + shell[1]
  return "" if text.startswith(NOT_HIS) else re.sub(r"<system-reminder>.*?</system-reminder>", "", text, flags=re.S).strip()

def _paths(folder, id="*"):
  top = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
  names = {_coded(folder), _coded(os.path.realpath(folder))}
  return [path for name in names for path in glob.glob(os.path.join(glob.escape(top), name[:200] + "*" * (len(name) > 200), id + ".jsonl"))]

def sessions(folder):
  """Those that a person had in this folder, the newest first, as [id, title, his last words, when]."""
  found = []
  for path in sorted(_paths(folder), key=os.path.getmtime, reverse=True)[:300]:
    with open(path, "rb") as file:
      head, size = file.read(HEAD), os.path.getsize(path)
      if b'"entrypoint":"sdk-' in head: continue  # a program began it, and no person
      file.seek(max(len(head), size - TAIL))
      rows = [row for row in map(_row, (head + b"\n" * (size > HEAD + TAIL) + file.read()).splitlines()) if row]
    at = next((row["cwd"] for row in rows if row.get("cwd")), folder)
    if os.path.realpath(at) != os.path.realpath(folder) and _coded(at) == _coded(folder): continue  # a-b and a/b have one name there
    last = lambda kind, key: next((row[key] for row in reversed(rows) if row.get("type") == kind and row.get(key)), "")
    said = [text for row in rows if not row.get("isSidechain") for text in [_his(row)] if text] or [last("last-prompt", "lastPrompt")]
    title = last("custom-title", "customTitle") or last("ai-title", "aiTitle") or said[0]
    if title: found.append([os.path.basename(path)[:-6], " ".join(title.split())[:120], " ".join((last("last-prompt", "lastPrompt") or said[-1]).split())[:200], os.path.getmtime(path)])
  return found

def _way(path):
  """Where the rows stand that led to the last one, without what he left by going back."""
  rows, order, at = {}, [], 0
  with open(path, "rb") as file:
    for line in file:
      row, here, at = _row(line), at, at + len(line)
      id = row.get("uuid")
      if not id or id in rows or row.get("isSidechain") or row.get("type") not in ("user", "assistant", "system", "attachment"): continue
      reply = row["type"] == "assistant" and _part(row, "message").get("id")
      rows[id] = here, row.get("parentUuid") or row.get("logicalParentUuid"), reply, bool(_results(row)) and row.get("sourceToolAssistantUUID", ""), len(order)
      order.append(id)
  on, id = set(), order[-1] if order else None
  while id and id not in on:
    on.add(id)
    before = rows[id][1]
    id = before if before in rows or not before else order[rows[id][4] - 1] if rows[id][4] else None  # one whose row before is in another file goes on with what stands above it
  replies = {rows[id][2] for id in on} - {False, None}
  on |= {id for id in order if rows[id][2] in replies}  # tools that ran side by side stand beside the way, with what they gave
  on |= {id for id in order if rows[id][3] is not False and (rows[id][3] in on or rows[id][1] in on)}
  return [rows[id][0] for id in order if id in on]

def _turns(path):
  """All that was said and done, as {who, at, text}, where who is him, agent, tool or summary."""
  turns, calls, queued, seen = [], {}, [], set()
  def adds(row, who, text, **more): turns.append({"who": who, "at": (row.get("timestamp") or "")[:16].replace("T", " "), "text": text, **more})
  with open(path, "rb") as file:
    for place in _way(path):
      file.seek(place)
      row = _row(file.readline())
      seen.add(row["uuid"])
      content = _part(row, "message").get("content")
      if row["type"] == "assistant":
        for one in [{"type": "text", "text": content}] if isinstance(content, str) else content or []:
          given, name = _part(one, "input"), one.get("name") or "?"
          if one.get("type") == "text" and (one.get("text") or "").strip(): adds(row, "agent", one["text"].strip())
          if one.get("type") != "tool_use": continue
          adds(row, "tool", "", name=name, input=given, output=None, failed=False)
          calls[one.get("id")] = turns[-1]
          if name == "ExitPlanMode" and given.get("plan"): adds(row, "agent", "Plan:\n%s" % given["plan"])
        continue
      for one in _results(row):
        if not (turn := calls.get(one.get("tool_use_id"))): continue
        turn.update(output=_plain(one.get("content")), failed=bool(one.get("is_error")))
      if row.get("isCompactSummary"): adds(row, "summary", _plain(content))
      said = _his(row)
      if row["type"] == "attachment":
        if _part(row, "attachment").get("source_uuid") in seen: continue
        queued.append(said)
      elif row.get("promptSource") == "queued" and said in queued:
        queued.remove(said)
        continue
      if said: adds(row, "him", said, images=_those(row, "image"))
  return turns

def _did(tools, folder):
  """What these tools did, in one line."""
  files = list(dict.fromkeys(os.path.relpath(path, folder) for one in tools if not one["failed"] if re.search("Edit|Write", one["name"]) for path in [one["input"].get("file_path") or one["input"].get("notebook_path")] if path))
  ran = [one for one in tools if one["name"] == "Bash"]
  said = ["changed %s%s" % (", ".join(files[:12]), " and more" * (len(files) > 12))] * bool(files)
  if ran: said.append("ran commands, the last `%s`%s" % (" ".join(str(ran[-1]["input"].get("command")).split())[:100], ", which failed" * ran[-1]["failed"]))
  return "; ".join(said or ["used tools"])

def _written(turns, to, title):
  """All of it as text. Each turn learns the lines at which it stands there."""
  lines, n = ["# " + title], 0
  os.umask(0o077)  # a talk can hold a key
  os.makedirs(os.path.dirname(to), exist_ok=True)
  for turn in turns:
    turn["lo"] = len(lines) + 1
    for one in turn.get("images", []):
      n += 1
      one, image = _part(one, "source"), "%s-%d.png" % (to[:-3], n)  # what shows it goes by its bytes
      with open(image, "wb") as file: file.write(base64.b64decode(one.get("data") or ""))
      turn["text"] = turn["text"].replace("[image]", "![](%s)" % image, 1)
    if turn["who"] == "tool": lines += ["", "- %s %s%s" % (turn["name"], json.dumps(turn["input"], ensure_ascii=False), " failed" * turn["failed"]), *["  " + line for line in (turn["output"] or "").split("\n")]]
    else: lines += ["", "## %s, %s" % (turn["who"], turn["at"]), "", *turn["text"].split("\n")]
    turn["hi"] = len(lines)
  with open(to, "w", encoding="utf-8", errors="replace") as file: file.write("\n".join(lines) + "\n")

def _fitted(turns, folder):
  """What the agent reads: all of it when that fits. Else the newest summary, then his words, then what was said, each from the end back and cut to a tenth of what is left."""
  blocks = []  # his messages one by one, and all that came between two of them as one
  for turn in turns:
    if turn["who"] in ("him", "summary") or not blocks or blocks[-1]["who"] != "agent": blocks.append({"who": "agent" if turn["who"] == "tool" else turn["who"], "at": turn["at"], "lo": turn["lo"], "those": []})
    blocks[-1]["those"].append(turn)
    blocks[-1]["hi"] = turn["hi"]
  for one in blocks:
    tools = [turn for turn in one["those"] if turn["who"] == "tool"]
    one["text"] = "\n\n".join([turn["text"] for turn in one["those"] if turn["text"]] + ["[%s: lines %d to %d]" % (_did(tools, folder), one["lo"], one["hi"])] * bool(tools))
  shown, left = {n: one["text"] for n, one in enumerate(blocks) if one["who"] != "summary"}, MOST
  if sum(map(len, shown.values())) > MOST:
    shown = {}
    for who, rest, part in ("summary", 0.7, 1), ("him", 0.4, 10), ("agent", 0, 10):
      for n in [n for n, one in enumerate(blocks) if one["who"] == who][:-2 if who == "summary" else None:-1]:
        text, most = blocks[n]["text"], int(left - MOST * rest) // part
        if most < 100: break
        shown[n] = text if len(text) <= most else "%s\n[more in the lines %d to %d]\n%s" % (text[:most // 2], blocks[n]["lo"], blocks[n]["hi"], text[-most // 2:])
        left -= len(shown[n])
  return ["## %s, %s\n%s" % (blocks[n]["who"], blocks[n]["at"], shown[n]) for n in sorted(shown)]

def talk(folder, id):
  """A session for the agent that goes on with it: what it reads, and the last answer."""
  path, folder = next(iter(_paths(folder, glob.escape(id))), ""), os.path.realpath(folder)
  if not path: raise ValueError("Claude Code has no session %s of this folder" % id)
  title = next((one[1] for one in sessions(folder) if one[0] == id), id)
  turns, to = _turns(path), os.path.join(os.environ["FURB_PROJECT"], "from", id + ".md")
  _written(turns, to, title)
  last = next(turn for turn in reversed(turns) if turn["who"] in ("him", "agent"))
  head = "You go on with this session of Claude Code as if it had been yours: %s. Below, him is the person, and agent Claude Code, with tools that you do not have. Files can have changed since: look first.\nAll of it stands in %s, whose lines are named below, the list of its tasks behind `- TodoWrite` or `- Task`. What its agents did is in %s/subagents." % (title, to, path[:-6])
  end = "Here it ends. In all it %s." % _did([turn for turn in turns if turn["who"] == "tool"], folder)
  if last["who"] == "him": end += "\nHis last message has no answer yet."
  parts = [head]
  for text in [*_fitted(turns, folder), end]:
    for part in [text[at:at + 36_000] for at in range(0, len(text), 36_000)]:  # one text of an agent has 40,000 letters at most
      if len(parts[-1]) + len(part) > 36_000: parts.append(part)
      else: parts[-1] += "\n\n" + part
  return {"title": title, "parts": parts, "last": next((turn["text"] for turn in reversed(turns) if turn["who"] == "agent"), "")}

if __name__ == "__main__": print(json.dumps(talk(*sys.argv[1:])))  # a session of a gigabyte takes longer than a look may
