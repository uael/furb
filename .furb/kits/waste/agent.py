def BEFORE():
  return """Say what was worth least in this past, three at most, each by `await wasted("bash12", "what it was, and why you had no need of it", "what would have brought less", 10)`: first the name under which it stands or exact words of it, and last how much of 100 of it you used. Name what comes again, for you or others: what a start gave you, a rule or skill that fits no work of yours, a verb that brings too much. What you chose once is none. Repair none of it now, and none is a good answer."""

async def wasted(name: str, what: str, instead: str, used: int):  # no docstring: BEFORE says it at the one moment at which it is called, and no start pays for it
  mine = program.get()
  rows = [(n, text) for n, (who, text) in enumerate(transcript) if mine not in who]
  its = [row for row in rows if transcript[row[0]][0].split()[-1] == name] or [row for row in rows if name in row[1]][:1]
  if not its: raise Refused(f"Nothing in your past is called {name!r} or holds these words")
  carried = sum(who[:13] == "program reply" for who, _ in transcript[its[0][0] + 1:])
  row = {"at": round(loop.time()), "who": me.name, "name": name, "tokens": round(sum(len(text) for _, text in its) / 2.5), "carried": carried, "used": used, "what": what, "instead": instead, "begins": its[0][1][:300]}
  await bash('mkdir -p "$FURB_PROJECT" && cat >> "$FURB_PROJECT/waste.jsonl"', json.dumps(row, ensure_ascii=False) + "\n")
