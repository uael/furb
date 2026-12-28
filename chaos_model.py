"""The model of chaos.py. For each word `do N` of a person its program runs a command, then asks the next session or changes a file. `did_` holds what began, so old words that come again do nothing twice."""
import re, time
def reply(ask):
  owed = re.search(r"You owe: (.*?)\. What runs", [text for name, text in ask["history"] if name == "turn"][-1], re.S)[1].split(", ")
  out = ""
  for name, text in ask["history"]:
    word, asked = re.match(r"do (\d+)\s*$", text), re.match(r"what is (\d+)", text)
    if name in owed:
      out += f"if {name!r} in asks: answer({'it is ' + asked[1] if asked else 'What was so far'!r}, {name!r})\n"
    elif name[0] == "@" and word:
      n = int(word[1])
      out += f"if 'did_' not in globals(): did_, got_, lost_ = [], {{}}, []\nif {n} not in did_:\n  did_.append({n}); blob{n} = 'b' * {n * 4000}\n"
      out += f"  try:\n    await bash('echo b {n} >> ' + me.name + '.txt; sleep {n * 7 % 5 / 2}; echo e {n} >> ' + me.name + '.txt')\n  except Refused as x: lost_.append([{n}, str(x)[:90]])\n"
      if n % 3 == 1: out += f"  try: got_[{n}] = await ask(str, 'what is {n}?', 't' + str((int(me.name[1:]) + 1) % SESSIONS))\n  except Refused as x: lost_.append([{n}, str(x)[:90]])\n"
      if n % 3 == 2: out += f"  try:\n    await write(me.name + '-{n}.md', '{n}'); got_[{n}] = str(await read(me.name + '-{n}.md')).strip()\n  except Refused as x: lost_.append([{n}, str(x)[:90]])\n"
      out += f"  say('did {n}')\n" + ("  compact()\n" if n % 5 == 0 else "")
  for part in (out + "say('that was all')\n" if out else "pass\n").splitlines(True):
    yield part
    time.sleep(0.03)
