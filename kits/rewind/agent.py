"""rewind: takes you and the files back to an earlier message, or undoes one change."""
import shlex
COMMANDS = {"revert": "Undo what one write changed in its file, and keep all later changes: /revert write12"}
vars(me).update({"works": 0, "slow": 0, "went": None, "looks": ""} | vars(me))  # slow: until when no files are read, since the last time took long. looks: the look for a way back that is open

async def rewind(to, note="", files=True, talk=True):
  """Go back to before a message of your past, such as rewind("reply45", "that way fails, since .."): you are who you were there, the files too, and know of what came after only this note. talk=False takes back the files alone. What you leave stays in the log, so each way back can be undone."""
  row = _row(to)
  if talk:
    await call("look", __name__, "wishes", [{"files": files, "note": note}])
    await call("furb", {"do": "back", "in": "", "row": row})
  print(await _files(row, loop.row))

async def revert(names, back=False):
  """Take back what writes of yours changed in their files, all or none, and nothing that came after them: revert("write12 write15"). back=True brings the changes again."""
  return await _puts(await call("look", __name__, "backs", [re.findall(r"\d+", str(names)), back]))

def _row(name): return int(re.sub(r"\D", "", str(name)) or 0)

async def _puts(files):
  for path, (now, text) in files.items():
    if now or text is not None: await call("write", path, text or "", me.cwd, now or "", made=Text)  # of one that goes too, so the log can bring it again
    if text is None: await bash(f"rm -f -- {shlex.quote(path)}")
  return [*files]

async def _files(to, row):
  a = calls.get(me.looks) or call("look", __name__, "goes", [to, row, me.cwd])
  me.looks, a.heard = a.id, True  # this kit begins anew by a way back, and then waits for the same look
  try:
    got = await asyncio.shield(a)
    if got["still"]: held.add("@")  # before a step of his the agent waits for a word, or it would only take that step again
    await _puts(got["puts"])
  except Refused as why: got = {"says": [f"Files stay as they are: {why}."], "note": ""}
  me.looks = ""
  return "\n".join([*got["says"], got["note"]]).strip()

@on("went")
def _went(to, row, *_):
  """The talk went back, whoever asked for it. The files follow before a model is asked, also when the kits begin anew meanwhile."""
  me.went = to, row
  return _follows()

async def _follows():
  running["first rewind"] = asyncio.current_task()
  program.set("first rewind")  # so look.py knows what it wrote here
  try: told = await _files(*me.went)
  finally: running.pop("first rewind", None)
  me.went = None
  tell("rewind", told, "reply" if told[-1] != "." else "")
if me.went: start(_follows)

@on("say")
async def _said(*_):
  """Each message is a moment. A reply waits a second for its files at most."""
  row, works, began = loop.row, me.works, loop.time()
  if began < me.slow: return
  a = call("look", __name__, "keep", [row, me.cwd])
  running[f"first rewind{row}"] = asyncio.current_task()
  try: await asyncio.wait([a], timeout=1)
  finally: del running[f"first rewind{row}"]
  try: await a
  except Refused as no:
    if "Error:" in str(no): tell("rewind", str(no))  # a raise is lost where another kit waits for all that runs
  if me.works > works: await call("look", __name__, "drops", [row])
  if (took := loop.time() - began) > 2: me.slow = loop.time() + 20 * took

@on("call")
def _works(kind, *_): me.works += kind in ("bash", "write")
