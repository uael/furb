"""A model that costs nothing, for proofs alone. It holds all of kits/PROVIDER.md.

scripted/echo    runs what stands between two lines ``` in the newest words to the agent, and says words without them back
scripted//x.py   asks reply(ask) of that file: a str that it yields is text, a number a pause in seconds, a dict a line as it stands
"""
import ast, hashlib, json, os, re, runpy, sys, time


def say(**line): print(json.dumps(line), flush=True)


def echo(ask):
  asked = {text.split(",")[0]: n for n, (name, text) in enumerate(ask["history"]) if name == "turn"}
  since = max((asked.get(name[8:], 0) for name, _ in ask["history"] if name[:8] == "program "), default=0)  # what the last reply that ran was asked with is answered
  words = [text for name, text in ask["history"][since:] if re.match(r"@|ask\d", name)]
  yield "".join("".join(re.findall(r"(?ms)^```\w*\n(.*?)^```", text)) or "say(%r)\n" % text for text in words) or "pass\n"


SAID = re.compile(r"""^(history\.append\(\[(?:'[^']*'|"[^"]*"), )(?:said\d+ := |\((said\d+) := me\.\2\) and )""")  # the name of what somebody said

def words(line):
  """What a line puts before the model, or the line itself when it is a program."""
  try: return ast.literal_eval(SAID.sub(r"\1", line)[15:-1])[1] if line.startswith("history.append(") else line
  except (ValueError, SyntaxError): return line


def cached(ask):
  """The tokens of this ask, and how many of them the last ask of this agent began with, as a maker counts them."""
  path = os.path.join(os.environ.get("FURB_HOME") or os.path.expanduser("~/.furb"), "scripted", re.sub(r"\W", "_", str(ask.get("agent"))) + ".json")
  now, was = [[len(row) // 4, hashlib.sha256(row.encode()).hexdigest()[:16]] for row in [ask["system"], *map(json.dumps, ask["history"])]], []
  if os.path.exists(path):
    with open(path) as file: was = json.load(file)
  os.makedirs(os.path.dirname(path), exist_ok=True)
  with open(path + ".part", "w") as file: json.dump(now, file)
  os.replace(path + ".part", path)
  same = next((n for n, (one, old) in enumerate(zip(now, was)) if one != old), min(len(now), len(was)))
  return sum(size for size, _ in now[:same]), sum(size for size, _ in now[same:])


def main():
  with open("ask.json") as file: ask = json.load(file)
  name = ask["model"].partition("/")[2]
  read, written = cached(ask)
  ask["history"] = [[name, words(line)] for name, line in ask["history"]]
  used = {"read": read, "written": written, "new": 0, "out": 0, "kept": 0, "usd": 0, "plan": True, "by": "scripted", "model": ask["model"], "reads": 200000, "limits": {}}
  say(used=used)
  for one in (echo if name == "echo" else runpy.run_path(name)["reply"])(ask):
    if isinstance(one, dict): say(**one)
    elif isinstance(one, str):
      used["out"] += len(one) // 4 + 1
      for line in one.splitlines(True): say(text=line)
    else: time.sleep(one)
    if isinstance(one, dict) and "done" in one: return
  say(used=used)
  say(done="")


def begin():
  if sys.argv[1:] == ["models"]: say(first="scripted/echo", models={"scripted/echo": {"efforts": [], "reads": 200000, "by": "scripted", "why": None}}, accounts=[])
  elif sys.argv[1:]: say(done="the scripted model needs no sign-in")
  else: main()


if __name__ == "__main__": begin()  # check/year.py takes words() from here
