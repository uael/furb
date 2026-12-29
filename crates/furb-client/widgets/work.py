# The programs of an agent.

ROLLS, TAIL, WHOLE, SMALL = 7, 40, 400, 12  # the lines that show of a program at work, an output, one he opened, and a change with no press
OPTIONS = re.compile(r"""(?<=["')\d])(?:, (?:ok|show)=(?:\([^()\n]*\)|\w+(?:\([^()\n]*\))?))+(?=[,)])""")  # what serves its agent alone
VERBS = {"begin": ("Started", "agent"), "end": ("Ended", "agent"), "bash": ("Ran", "command"), "read": ("Read", "file"), "write": ("Changed", "file"), "ask": ("Asked", "question"), "kit": ("Loaded", "kit"), "look": ("Used", "kit")}

def fault_in(a):
  """The fault that ended a program, as its line and its reason, or None. A stop is none, nor his own words in place of a choice."""
  if not a.fault or a.halted or (by := ended_by(a)) and by.halted or any(b.kind == "ask" and told(b.value).split("\n")[-1] == a.fault["why"] for b in a.acts): return None
  return a.fault.get("line") or next((b.line for b in reversed(a.acts) if b.fails), 0), because_of(by) if by else REFUSED.sub("", a.fault["why"])
REFUSED = re.compile(r"\A(furb\.)?Refused: |[.:] It wrote:$")
def ended_by(a):
  """The call whose fault ended a program, or None: the fault ends as its reason or what it wrote."""
  why_ = REFUSED.sub("", plain(a.fault["why"])).strip() if a.fault else ""
  ends_ = lambda b: any(plain(one).endswith(why_) for one in said) if (said := [one.rstrip() for one in (b.error, str(b.value or "")) if one.strip()]) else b.last == a.fault["cause"]
  return next((b for b in reversed(a.acts) if b.fails and ends_(b)), None) if why_ else None
NAMES_IT = re.compile(r"^\W{0,8}(?:(?:line )?\S*:\s+)*(?:(?i:(?:\w+ )?[\w.]*(?:error|exception|fatal|panic)(?: \w+)?(?:[:\[]|$)|usage:|(?:(?:failed|unable) to|cannot|can't|could not|no such|(?:\w+ )?not found|unknown|invalid|missing|permission)\b)|(?:test result: )?(?:FAIL(?:ED)?|ERROR|FATAL|REFUSED|RED)\b|(?:\w+ )?[1-9]\d* (?:fail(?:ed|ing|ures?)|errors?)\b|thread '.*panicked)")
ENDS_AS = {124: "ran out of time", 126: "may not be run", 127: "no such command", 130: "interrupted", 137: "killed", 139: "crashed", 143: "ended from outside"}
def unlit(said): return re.sub(r"\[\d[\d;:]*m(?!\])", "", plain(said))  # without the colors that a command gave it: in an error only the number of each is left
def reason_in(said, command):
  """The last line like a fault, or said by a program of the command in its name, or the only one."""
  rows = [r.strip() for r in unlit(said[-8000:]).split("\n") if re.search(r"\w", r)]
  return next((r for r in reversed(rows) if NAMES_IT.search(r) or re.search(rf"(?:^|[|;&(/\n])\s*{re.escape(r.partition(': ')[0])}\s", command)), rows[0] if len(rows) == 1 else "")
def because_of(b):
  """Why a call failed: of a command the line that names its fault, of all else the last line of its error."""
  said = str(b.value or "")
  if furbs_ := re.search(r"(?s)furb ended this command.*", plain(said)): return " ".join(furbs_[0].split())
  return ": ".join(filter(None, [ENDS_AS.get(b.exit, f"exit {b.exit}"), reason_in(said, b.words[0])])) if b.exit else unlit(b.error).strip().rpartition("\n")[2]
def came_after(a): return a.talk.log[bisect.bisect(a.talk.log, a.row, key=born):]
def passed(a):
  """The reply that went on after it, so its fault is past. Words alone mend only what came to no program."""
  first_ = a.code[:14] in ("", "raise Refused(")
  return next((p for p in came_after(a) if is_a("reply", p) and (first_ and p.code or any(map(shown, p.acts)))), None)
def red(a): return "dim" if passed(a) else "bad"
def for_him(b): return b.kind == "ask" and b.halted and show("gave ask", b) or []  # what a kit took for him, as pieces: over, and no stop
def stopped(b): return bool(b.halted) and not for_him(b)
def halted_by(b):
  by = b.talk.acts.get(b.halted)
  who = by.who if by and by.kind == "run" and by.who else b.talk.name if by or re.fullmatch(r"(reply|run)\d+", str(b.halted)) else b.halted
  return "stopped" + f" by {'you' if who == me.who else who}" * (who is not True)
def wrong(b): return b.fails and not b.halted
def checks(b): return {p for p in ways_of(b)[0] if re.search("(?i)test|spec|check|lint|clippy|build|mypy|pyright|ruff|tsc|make|verify|prove", p)}
@on("row")
def _(t, r):
  if (a := t.acts.get(r.get("name"))) and a.exit == 0: t.greens |= {p: max(a.row, t.greens.get(p, 0)) for p in checks(a)}
def failing(b):
  """Whether an exit code is a fault. ok= names those that are none, and with ok=None only a check counts that no later run mended."""
  return bool(b.exit) and not by_command(b) and (wrong(b) or b.words[4:5] == [None] and bool(own_ := checks(b)) and all(b.talk.greens.get(p, 0) < b.row for p in own_))

def asks_me(b): return b.kind == "ask" and helper(b) in ("@people", me.who)
def agent_of(b): return helper(b) if b.kind == "ask" and helper(b)[:1] != "@" and helper(b) != b.talk.name else ""  # whom a call asked, when that is another agent
def last_line(b): return next((r for r in reversed(plain(str(b.end and b.value or b.out)[-2000:]).split("\n")) if re.search(r"\w", r)), "")
def gave(b, wide):
  """What came of a call, for the right end of its row: (text, look), or some of them."""
  if made_ := show(f"gave {b.kind}", b): return made_
  if b.kind == "bash" and by_command(b) and not b.fails: return "", "dim"
  if b.end is None and b.kind == "ask": return ("waiting for you", "warn") if asks_me(b) else ("", "")
  if b.end is None: return short(last_line(b), wide), "dim"
  if stopped(b): return halted_by(b), "dim"
  if wrong(b): return short(because_of(b), wide), red(b)
  if b.exit == 1 and b.words[4:5] in ([], [[0]]): return "nothing found", "faint"  # what else ends so is a failure
  match b.kind:
    case "bash":
      if b.lines > 1 and not b.exit and program_of((parts_of(plain(b.what)) or ["wc"])[0]) != "wc": return outcome([b]) or (many(b.lines, "line"), "dim")
      says = short(because_of(b) if b.exit else last_line(b), wide)
      end_ = len(says.partition(":")[0]) if failing(b) else 0
      return [(says[:end_], red(b)), (says[end_:], "faint" if b.exit and not end_ else "dim")]
    case "read": return many(b.lines, "line"), "dim"
    case "write": return [(f"+{b.lines}", "good"), (f" −{b.gone}" * bool(b.gone), "bad")]
    case "ask": return short(unmarked(told(b.value)), wide), "dim"
  return "", "dim"

@functools.lru_cache(100)
def differs(old, new):
  """Two versions of a file as the rows of a change, each as [sign, line, text], with two lines around each place."""
  a, b, made_ = old.splitlines(), new.splitlines(), []
  for group in aligned(a, b).get_grouped_opcodes(2):
    if made_: made_.append(["┆", 0, ""])
    some = [each for op, i, j, k, l in group for each in [["-", n + 1, a[n]] for n in range(i, j) if op != "equal"] + [[" " if op == "equal" else "+", n + 1, b[n]] for n in range(k, l)]]
    while some[0][0] == " " and not some[0][2].strip(): some.pop(0)  # an empty line around it says nothing
    while some[-1][0] == " " and not some[-1][2].strip(): some.pop()
    made_ += some
  return made_
def over_words(those, marks_):
  made_, marks_ = [], [[*each] for each in marks_ if each[0]]
  for said, *look_ in those:
    while said:
      n = min(len(said), len(marks_[0][0])) if marks_ else len(said)
      made_.append([said[:n], marks_ and marks_[0][1] or look_[0], *look_[1:]])
      if marks_: marks_[0][0] = marks_[0][0][n:]; marks_ = marks_[not marks_[0][0]:]
      said = said[n:]
  return made_
CHANGED = 400  # rows of one change that show
@functools.lru_cache(60)
def drawn_change(old, new, ending):
  """A change of a file: each line with its number, in the colors of the language, and what differs in plain ink on a stronger ground."""
  rows = differs(old, new)
  colored = {sign: by_line(code(said, ending)) if len(said) < 100_000 else None for sign, said in (("-", old), ("+", new))}
  marks_, at = {}, 0
  while at < len(rows[:CHANGED]):
    went = [*itertools.takewhile(lambda r: r[0] == "-", rows[at:])]
    came = [*itertools.takewhile(lambda r: r[0] == "+", rows[at + len(went):])]
    for k, (was, now_) in enumerate(zip(went, came)): marks_[at + k], marks_[at + len(went) + k] = words_changed(was[2], now_[2])
    at += len(went) + len(came) or 1
  high = len(str(max((n for _, n, _ in rows[:CHANGED]), default=0)))
  made_ = []
  for k, (sign, n, said) in enumerate(rows[:CHANGED]):
    those = [(said, "dim")] if sign not in colored else colored[sign][n - 1] if colored[sign] and n <= len(colored[sign]) else code(said, ending)
    made_.append(text(*over_words(those, marks_.get(k, ())), lead=[(f"{n or '':>{high}} ", "faint aside"), (sign.replace("-", "−") + " ", {"+": "good", "-": "bad"}.get(sign, "faint") + " aside")], fill={"+": "plus", "-": "minus"}.get(sign, ""), role="code"))
  return [*made_, *[text((f"… {many(len(rows) - CHANGED, 'more row')}", "faint"), lead=" " * (high + 3))] * (len(rows) > CHANGED)]
def changed_by(b):
  words_ = whole_of(b, "words")
  now_, was = (str(w) if isinstance(w, str) else "" for w in ([*words_, "", "", ""][1], [*words_, "", "", "", ""][3]))
  if len(now_) + len(was) > 400_000: return [text(("too long to show here: click its name to open the file", "faint"))]
  return drawn_change(was, now_, b.what.rpartition(".")[2]) or [text(("no changes", "faint"))]

# The 16 colors with a name become inks of furb, which can be read on each paper. Any other one is plain.

HUES = "faint", "bad", "good", "warn", "you", "keyword", "call", ""  # for black, red, green, yellow, blue, magenta, cyan and white
def turned(hue, bold, codes):
  """The look after one sign of a program, None for that of the text around it. Grounds and lines are left out."""
  while codes:
    match codes.pop(0):
      case 0: hue, bold = None, False
      case 1: bold = True
      case 2 | 90: hue = "faint"
      case 22: hue, bold = None if hue == "faint" else hue, False
      case 39: hue = None
      case each if 30 <= each <= 37 or 91 <= each <= 97: hue = HUES[each % 10]
      case 38 | 48 | 58 as each:
        way, n, *_ = *codes, 0, 0
        del codes[:4 if way == 2 else 2]
        if each == 38: hue = HUES[n % 8] if way == 5 and n < 16 else None
  return hue, bold
def rows_of(said): return re.sub(r"\A\s*\n", "", said.replace("\r\n", "\n")).rstrip().split("\n")
def in_inks(rows, base=""):
  hue, bold, made_ = None, False, []
  for r in rows:
    if "\x1b" not in r and hue is None and not bold: made_.append([(plain(r), base)]); continue
    r, at, row_ = r.rstrip("\r").rpartition("\r")[2], 0, []
    look_ = lambda: f"{base if hue is None else hue}{' bold' * bold}".strip()
    for m in re.finditer(r"\x1b\[([\d;:]*)m", r):
      row_.append((plain(r[at:m.start()]), look_())); at = m.end()
      hue, bold = turned(hue, bold, [int(n or 0) for n in re.split("[;:]", m[1])])
    made_.append([p for p in [*row_, (plain(r[at:]), look_())] if p[0]] or [("", base)])
  return made_

def detail(b):
  if made_ := show(f"call {b.kind}", b): return made_
  why_ = text((plain(b.error), "bad"), most=TAIL) if wrong(b) and b.error else None
  if why_ and b.kind != "bash": return why_
  if b.kind == "write": return column(*changed_by(b))
  if b.kind == "ask": return column(markdown(str(whole_of(b, "words")[2])), *[text((told(whole_of(b, "value")), "bold"), lead=icon("gave"))] * (b.end is not None and not b.error))
  said = told((b.end and whole_of(b, "value")) or "") or b.out  # what runs has no other
  rows = rows_of(said)
  if rows == [""]: return why_ or text(("no output" if b.end and not stopped(b) else "no output yet" if b.end is None else "stopped, with no output", "faint"))
  if sight.seek and (hit := next((n for n, r in enumerate(rows) if sight.seek.lower() in plain(r).lower()), None)) is not None: rows = rows[:max(hit + TAIL // 2, TAIL)]  # around what he seeks
  most = WHOLE if folds.get(f"{b.by}|{b.name}") or folds.get(f"{b.by}|{b.line}") else TAIL
  return column(*[text((f"… {len(rows) - most} lines above", "faint"))] * (len(rows) > most), *[text(*r, role="code") for r in in_inks(rows[-most:])], why_)
def sort_of(b): return ("Could not change", "file") if b.kind == "write" and b.error else VERBS.get(b.words[0]["do"] if b.kind == "furb" else b.kind, (b.kind, "call"))
VALUE = r"""(?:\$\((?:[^()]|\((?:[^()]|\([^()]*+\))*+\))*+(?:\)|\Z)|"(?:[^"\\]|\\.)*+"|'[^']*+'|[^\s;&|()"'])*+"""
LEADS = re.compile(rf"\s*(?:#[^\n]*(?:\n|\Z)|(?:cd|export|set) {VALUE}(?: *(?:&&|;|\n)|\s*\Z)|(?P<name>\w+)=(?P<value>{VALUE})(?:\s*(?:&&|;|\n)|\s+|\Z)|(?P<loop>while|until|for)\b[^\n;]*[;\n]\s*do\b)\s*")  # one that somebody cut short can end in the middle of a value
def bared(command):
  """What a command does, without how it got there: the folder, the names that it sets, and the loop around it."""
  at, looped = 0, False
  while m := LEADS.match(command, at):
    at, looped = m.end(), looped or bool(m["loop"])
    if looped and (does := re.match(r"\$\((?!\()(.+?)(\))?\Z", m["value"] or "", re.S)): return bared(does[1]) if does[2] or " " in does[1] else "a loop"  # which keeps what its work gave
  return command[at:] or command
SHELL = set("cd for in do done then else fi if until while case esac exit set export true : [ ) } break continue wait return read local shift trap".split())
PREPARES = set("mkdir echo cat ls touch sleep pwd printf rm cp mv ln cut test which realpath mktemp chmod head tail sed wc date source kill".split())  # what only leads to the command that matters
PARTS = re.compile(r"""(?:\$\((?:[^()]|\([^()]*\))*\)|[^;&|\n"']|"(?:\\.|[^"\\])*"|'[^']*'|(?<!&)&(?!&)|(?<!\|)\|(?!\|))+""")
AROUND = re.compile(r"""\s*(?:(?:do|then|else|if|elif|while|until|!|env(?:\s+-u\s+\w+)*|exec|command|nohup|bash -o pipefail|[^\s()'"$]+\)|(?:/usr/bin/)?time(?:\s+-\w+)*|nice(?:\s+-n)?(?:\s+-?\d+)?|timeout(?:\s+-\S+(?:\s+[A-Z]+)?)*\s+[\d.]+[smh]?|\w+=(?:"[^"]*"|'[^']*'|\$\((?:[^()]|\([^()]*\))*\)|\$|[^\s;|&"'$()])*)\s+|(?:\w+\(\))?\s*[({]\s*)*""")
GIVEN = re.compile(r"(?s)<<-?\s*(['\"]?)(\w+)\1.*?(?:\n\s*\2[ \t]*(?=\n|$)|\Z)")
STARTS = re.compile(r"(?:(?:\S*/)?(?:uv run|uvx|npx|python[\d.]*|node|ruby|perl|sh|bash|zsh)(?=\s|\Z)(?:\s+(?:-[pW]|--(?:python|with|with-requirements|from|group|extra|env-file|directory))[ =]\S+|\s+-(?!(?:\w*[ces])?(?:\s|\Z))\S+)*\s*)+")  # what only starts a program
TWO_WORDS = re.compile(r"""(git|gh|cargo|npm|pnpm|yarn|bun|uv|make|docker|kubectl|brew|go|furb)(?:\s+(?:-[cCR]|--(?:repo|prefix|git-dir|work-tree|context|namespace|cwd))[ =](?:"[^"]*"|'[^']*'|[^\s"'])+|\s+-\S+)*\s+([a-z][\w:-]*)(?=[\s)]|\Z)""")  # whose second word says the act
@functools.lru_cache(1000)
def parts_of(command):
  """The parts of a command that run a program, each with its pipe. Those that only prepare or look count when nothing else is there."""
  left, made_ = re.sub(r"(?m)^\s*#.*$", "", GIVEN.sub("", bared(command[:4000]))), []
  for m in itertools.islice(PARTS.finditer(left), 60):  # one line can hold a thousand
    said = left[AROUND.match(left, m.start(), m.end()).end():m.end()].strip()
    name = re.match(r"[^\s;]*", said)[0].rpartition("/")[2]
    if name[:1] not in ("", "\\") and "=" not in name and name not in SHELL: made_.append((said, name in PREPARES))
  loud = any(not quiet for _, quiet in made_)
  return [said for said, quiet in made_ if not (loud and quiet)]
TELLS = re.compile(r"(?:wc|cat|ls|head|tail|grep|sed|awk|sort|echo|printf|date|uptime|pwd|rm)\b")  # what only looks at what came
LOOP = re.compile(r"\s*(?:cd [^;&\n]+(?:&&|;|\n)\s*)?(for|while|until)\b([^;\n]*)")
def loop_of(command):
  """Whether a command is a loop around what only prints or waits. What it does each time says nothing of the whole."""
  those = parts_of(command)
  if not (m := LOOP.match(command)) or any(program_of(said) not in PREPARES for said in those): return ""
  return "a loop" + (f" {m[1]}{m[2].rstrip()}" if m[1] != "for" else f" with {program_of(those[0])}" if those else "")
def started(said):
  """A part of a command from its program on, with no interpreter and no folder before it."""
  said = re.sub(r"""\A(['"]?)\S*/([^\s'"]*)\1""", r"\2", said[m.end() if (m := STARTS.match(said)) else 0:])
  return "a script" if said.strip("'\"")[:1] in "-$" else re.sub(r"(?s)\A(curl|wget)\s.*?(https?://[^\s'\"]+).*", r"\1 \2", said)
def program_of(said):
  """Its program, and what that does, in two words."""
  m = TWO_WORDS.match(said := started(said))
  return f"{m[1]} {m[2]}" if m else said if said == "a script" else re.match(r"[^\s;|&<>]*", said)[0].strip("\"'(),:")
def ways_of(b):
  """The programs of a call and its first two words, kept at it: a loop of days has more calls than a cache."""
  if b.ways is None: b.ways = programs_of(b.what), " ".join(bared(plain(b.what)).split(None, 2)[:2])
  return b.ways
def programs_of(command):
  return [loop] if (loop := loop_of(command)) else [*dict.fromkeys(map(program_of, parts_of(plain(command))))]
@functools.lru_cache(4000)
def called_in(code, line): return re.findall(r"\b([a-z_]\w*)\(", (code.split("\n")[line - 1:] or [""])[0])
@still
def kit_words(): return {c["name"] for c in commands()}
def by_command(b):
  """The command of a kit by which a program made a call, as /recap: what that runs for itself no person knows."""
  a = b.talk.acts.get(b.by)
  return next((f"/{name}" for name in (called_in(a.code, b.line) if a and b.line else ()) if name in kit_words()), "")
FROM_ROOT = re.compile(r"""(?<![^\s<>=('"])~?(?:/[\w.@+*%${}-]+)+/?""")  # a path from its root, in a command
def brief(said): return FROM_ROOT.sub(lambda m: tailed(m[0], 26), untemp(said))
def done_by(command, failed=False):
  those = parts_of(command)
  if those and (failed or program_of(those[0]) in PREPARES): those = [next((p for p in reversed(those) if not TELLS.match(p)), those[0])]  # what failed is the last one that is no look at what came
  return loop_of(command) or (brief(started(those[0])) if len(those) == 1 else ", ".join(programs_of(command))) or bared(command)
def worded(b, most=90):
  verb, thing = sort_of(b)
  if b.kind == "furb": return f"{verb} the {thing} {short(b.words[0].get('name') or b.words[0].get('in') or 'itself', most)}"
  first = b.what if b.words else ""
  if b.kind == "bash":
    if by_ := by_command(b): return f"{verb} {by_}"
    first = done_by(plain(first), (b.exit or b.error) and not stopped(b))
  if b.kind == "look" and b.words[1:]: return f"{verb} {b.words[0]}: {short(brief(next((w for w in (b.words[2:3] or [[]])[0] or [] if isinstance(w, str) and w), str(b.words[1]))), most)}"
  if b.kind == "ask": return f"{verb} {'' if first[:1] == '@' else first + '  '}{b.question(most)}"
  return f"{verb} {short(untemp(first), most) if b.kind == 'bash' else tailed(untemp(inside(file_of(b))) if b.kind in ("read", "write") else inside(untemp(first)), most)}"
def lit_words(b, most=90):
  """The same with its file in the ink of files, and one that it changed bold, as pieces."""
  if for_him(b): return [("Decided for you  ", "dim"), (b.question(most), "dim")]
  if b.kind == "ask" or b.kind == "furb" and sort_of(b)[1] == "agent": return [(f"{sort_of(b)[0]} ", "dim"), *whom([helper(b)]), (f"  {b.question(most)}" if b.kind == "ask" else "", "dim")]
  if b.kind not in ("read", "write"): return [(worded(b, most), "dim")]
  path = tailed(untemp(inside(file_of(b))), most)
  return [("Changing " if b.kind == "write" and b.end is None else f"{sort_of(b)[0]} ", "dim"), *named(path, "folder" if path[-1:] == "/" else "file", lit=b.kind == "write" and not b.error, sign=False)]
def lines_changed(those):
  more, less = (sum(getattr(b, what) or 0 for b in those if not b.error) for what in ("lines", "gone"))
  return [(f" +{more}" * bool(more), "good"), (f" −{less}" * bool(less), "bad")]
def commands_of(those):
  """Some commands by the programs that they ran, or by the command of a kit that ran them."""
  ways = [[by] if (by := by_command(b)) else ways_of(b)[0] for b in those]
  names_ = [*dict.fromkeys(n for some in ways for n in some)]
  loud = [n for n in names_ if n not in PREPARES]
  if not loud: return many(len(those), "command")
  if len(loud) == 1: return loud[0] + (f" {n} times" if (n := sum(loud[0] in some for some in ways)) > 1 else "")
  return f"{many(len(those), 'command')}: " * (len(those) > 3) + ", ".join(loud[:3 if len(loud) == 3 else 2]) + f" and {len(loud) - 2} others" * (len(loud) > 3)
def whom(names_):
  return comma([(name_of(name), "keyword", f"goes {name}") if name[:1] != "@" else ("you", "dim")] for name in dict.fromkeys(names_))
def comma(those): return [piece for n, some in enumerate(those) for piece in [(", ", "dim")] * bool(n) + some]
def helper(b): return str((b.words[0].get("name") or "itself") if b.kind == "furb" else b.words[0])
def telling(those):
  """The calls that a row names: that a file was read before its change, and that an asked agent began and ended, goes without saying."""
  way_ = lambda b: (b.kind, {"read": file_of, "furb": helper}.get(b.kind, id)(b))
  known_ = {("read", file_of(b)) for b in those if b.kind == "write" and not b.error} | {("furb", agent_of(b)) for b in those}
  return [b for b in those if b.error or way_(b) not in known_]
def summed(those, most=90):
  """What some calls did, in one line: by programs, files, agents and numbers, and one alone by its words."""
  if len(those) == 1: return lit_words(those[0], most)
  sorts, made_ = {}, []
  for b in those: sorts.setdefault(("Decided for you", "answer") if for_him(b) else ("You answered", "answer") if b.kind == "ask" and b.who == me.who and not b.error else sort_of(b), []).append(b)
  for (verb, thing), some in sorted(sorts.items(), key=lambda s: s[0][0] not in ("Decided for you", "You answered", "Changed", "Could not change")):  # what he has to look at stands before what was only read
    of_ = {file_of(b): b for b in some} if thing == "file" else dict(enumerate(some))
    if thing == "file" and len(of_) < 4:
      ends_ = [path.rstrip("/").rpartition("/")[2] for path in of_]
      words_ = [(f"{verb} ", "dim"), *comma(named(end_ if ends_.count(end_) < 2 else "/".join(path.split("/")[-2:]), lit=some[0].kind == "write", sign=False) + lines_changed([b for b in some if b.kind == "write" and file_of(b) == path]) for path, end_ in zip(of_, ends_))]
    elif thing == "answer": words_ = [(f"{verb}  ", "dim"), (", ".join(short((for_him(b) or [(told(b.value),)])[0][0], 30) for b in some), "")]
    elif thing == "agent" or some[0].kind == "ask": words_ = [(f"{verb} ", "dim"), *([(many(len(all_), "agent"), "dim")] if len(all_ := {*map(agent_of, some)}) > 1 and all(all_) else whom(map(helper, some)))]
    elif some[0].kind == "look" and some[1:]: words_ = [(f"{verb} {', '.join(dict.fromkeys(b.what for b in some))}", "dim")]
    elif some[0].kind == "bash" and some[1:]: words_ = [(f"{verb} {commands_of(some)}", "dim")]
    else: words_ = lit_words(some[0], 40) if len(of_) == 1 else [(f"{verb} {many(len(of_), thing)}", "dim")]
    made_ += lowers(words_, ", ") if made_ else words_
  return made_
# What work was for, what it came to, and who mended it.

@functools.lru_cache(2000)
def remarks(code_):
  """The words that an agent wrote above its lines, each with the lines up to the next words, an empty line or the end."""
  try: parts = [*ast.walk(ast.parse(code_))]
  except (SyntaxError, ValueError): return ()
  ends_ = {s.lineno: s.end_lineno for s in parts if isinstance(s, ast.stmt)}
  held_ = {n for s in parts if isinstance(s, (ast.Constant, ast.JoinedStr)) for n in range(s.lineno + 1, s.end_lineno + 1)}  # lines that begin inside of a text
  rows, made_ = code_.split("\n"), []
  for n, end_ in sorted(ends_.items()):
    k = n - 1
    while k and rows[k - 1].lstrip()[:1] == "#" and k not in held_: k -= 1
    if k == n - 1: continue
    while end_ < len(rows) and (end_ + 1 in held_ or rows[end_].strip() and rows[end_].lstrip()[:1] != "#"): end_ += 1
    made_.append((n, end_, re.split(r"(?<=[.;?!])\s|(?<=.{24}:)\s", unmarked(" ".join(r.strip().strip("#").strip() for r in rows[k:n - 1])))[0].rstrip(".:; ")))
  return made_
TITLED = re.compile(r"""\bgit\b[^\n;|]*?\bcommit\b[^\n;|]*?\s(?:-\w*m|--message)[ =]?(?:"([^"$\n]+)|'([^'\n]+))""")
def purpose(those, most=60):
  """What programs were for: the title of their commit, else what the agent wrote over lines that did something. Where not all fits the end tells more."""
  for b in reversed([b for a in those for b in a.shown if b.kind == "bash"]):
    if b.end is not None and not b.error and not b.exit and "commit" in b.what and (m := TITLED.search(b.what)): return short((title := re.sub(r"\A[a-z]+(?:\([^)]*\))?!?: ", "", m[1] or m[2]))[:1].upper() + title[1:], most)
  said = [*dict.fromkeys(words_ for a in those for n, end_, words_ in remarks(a.code) if " " in words_ and any(shown(b) and n <= b.line <= end_ for b in a.acts))]
  made_ = short(said.pop(), most) if said else ""
  while said and len(said[-1]) + len(made_) + 7 <= most: made_ = f"{said.pop()}, then {made_[:1].lower() if made_[1:2].islower() else made_[:1]}{made_[1:]}"
  return made_ or (begun_by(those[0], most) if those else "")
def begun_by(a, most):
  """The words that began some work, where it does not stand right below them."""
  rows = page(); at = next((n for n, x in enumerate(rows) if a in in_row(x)), 0)
  s = next((s for s in reversed(rows[:at]) if is_a("talk", s) and not s.own), None)
  return f"“{short(unmarked(s.text), most - 2)}”" if s and rows[at - 1] is not s else ""
def lowers(words_, before=""): return [(before + words_[0][0][:1].lower() + words_[0][0][1:], *words_[0][1:]), *words_[1:]]
def purposed(words_, those, room):
  """What the work was for, and in grey the words of its row, whose first name stays whole."""
  name_ = re.split(", | and ", letters(words_[:2]))[0]
  if for_ := purpose(those, min(100, max(room // 3, min(max(room * 3 // 5, room - 28), room - 5 - len(name_))))): words_ = [(for_, "dim"), ("   ", ""), *lowers(words_)]
  made_, at, whole_ = [], 0, sum(len(p[0]) for p in words_)
  for k, (said, *how_) in enumerate(words_):  # the name of a file stays, and the folders before it get what is left
    if (over_ := whole_ - room) > 0 and said[-1:] == "/" and said.count("/") > 1 and " " not in said:
      words_[k] = ("…" + said[said.find("/", min(over_ + 1, len(said) - 1)):], *how_); whole_ += len(words_[k][0]) - len(said)
  for k, (said, look_, *on_) in enumerate(words_):
    if made_ and whole_ > room and said[:1] in ", " and at + (10 if said[:2] == ", " else min(len(said), 20) + 2) > room: return [*made_, (" …" * (not letters(made_).endswith("…")), "faint")]
    made_.append((said, "faint" if for_ and k and look_ == "dim" else look_, *on_)); at += len(said)
  return made_
OUTCOME = re.compile(r"(?i)(?!\d[\d,.]* total\Z)(?=[a-z0-9])(?![\w.~-]*/)(?=[^{}<>=]*$).*(?:\b\d[\d,.]* [a-z]{3,}|\b(?:ok|done|pass(?:ed|es)?|holds?|failed|clean|up to date|nothing|none|success\w*|finished|landed|no [a-z]{3,})\b)")
FAILS = re.compile(r"(?i)(?<!\b0 )(?<!\bno )\b(?:failed|failures?|errors?)\b")
def outcome(those):
  """What the last command of some work wrote last, for the end of its row, when that is short and says how it went."""
  last = those[-1] if those and those[-1].kind == "bash" else None
  if not last or last.end is None or last.error or last.exit: return []
  runs_ = [b for b in those if b.kind == "bash"]
  all_ = unlit(str(last.value or "")[-4000:]).rstrip()
  said = all_.rpartition("\n")[2].strip()
  if (tests_ := re.search(r"\bRan (\d+ tests?)\b", all_)) and said[:2] == "OK": said = f"{tests_[1]} OK"
  said = re.sub(r"\A=+ | =+\Z| in [\d.]+ ?m?s\b", "", said)  # its time stands beside it
  return [(said, "warn" if FAILS.search(said) else "dim")] if 0 < len(said) <= max(18, me.width // 3) and OUTCOME.match(said) and not re.search(r"\d:\d\d", said) else [("all ok", "dim")] * (len(runs_) > 1 and all(b.exit == 0 for b in runs_))
def shows_too(those):
  """What stands below a closed row: how far a stopped command came, what each of several agents found, or the lines of one small change."""
  asked_, wrote_ = [*{agent_of(b): b for b in those if agent_of(b)}.values()], [b for b in those if b.kind == "write"]
  if those and stopped(those[-1]): return [text((last_line(those[-1]), "dim"), lead="  ", cut=True)] if last_line(those[-1]) else []
  if asked_[1:]: return [row_of(b.talk.acts[b.by], b, within() - 4, "") for b in asked_[:ROLLS]]
  small_ = changed_by(wrote_[0]) if len(wrote_) == 1 and not wrote_[0].error and 0 < (wrote_[0].lines or 0) + (wrote_[0].gone or 0) <= SMALL else []
  return [box(column(*small_), edge="none", left=2)] if small_ and not wrote_[0].cut and len(small_) <= 2 * SMALL else []  # one that is not here whole yet would show another change
def mended(a):
  """The program that went on after this one failed, with a word for it. After a failed command only one that runs a command does."""
  red_ = lambda b: b.kind == "bash" and (wrong(b) or failing(b) or bool(b.exit) and bool(checks(b)))  # also a check that is green by now
  if not fault_in(a) and not any(map(red_, a.acts)): return None
  tried_ = lambda p, those=lambda b: b.kind == "bash": {ways_of(b)[1] for b in p.acts if those(b)}
  broke = tried_(a, red_)
  rest = came_after(a)
  later = [*itertools.islice((p for p in rest if is_a("reply", p) and p.end is not None and p.code and not fault_in(p)), 30)]
  same = next((p for p in later if tried_(p) & broke), None)
  asks_ = next((s.row for s in rest if isinstance(s, Said) and s.who[:1] == "@"), 1 << 60)  # from there on it did what he asked next
  next_ = same or next((p for p in later if p.row < asks_ and (tried_(p) if broke else any(map(shown, p.acts)) or not any(map(wrong, a.acts)) and not show("empty", p))), None)  # what its own code got wrong is mended by code alone
  return (next_.key, "retried" if same else "went on") if next_ else None
def leads_on(a): return [(f"  {got[1]}", "dim", f"leads {got[0]}")] if (got := mended(a)) and got[0] else []
@press("leads", tip="click to go to the program that did it")
def leads(name):
  if not (row_ := on_page(name)): return
  if in_row(row_)[1:]: folds[f"run {key_of(row_)}"] = True
  folds[f"{name}|"] = True
  leaps(key_of(row_), f"open {name}|")
def wasted(a):
  """The lines that did not run, since one above them raised or was stopped."""
  bad = (fault_in(a) or [0])[0] or a.halted and next((b.line for b in reversed(a.acts) if stopped(b)), 0)
  if not bad: return set()
  try: top_ = next((node for node in ast.parse(a.code).body if node.lineno <= bad <= node.end_lineno), None)
  except SyntaxError: return set()
  return range(top_.end_lineno + 1, a.code.count("\n") + 2) if top_ else set()

@functools.lru_cache(200)
def said_lines(code):
  """The lines of a program that say words or only wait: the page shows what comes of them, so no row needs them."""
  try: body = ast.parse(code).body
  except SyntaxError: return frozenset(), False
  calls_ = lambda node: {getattr(c.func, "id", getattr(c.func, "attr", "")) for c in ast.walk(node) if isinstance(c, ast.Call)}
  says = [node for node in body if isinstance(node, ast.Expr) and calls_(node) & {"say", "answer"} and isinstance(call := getattr(node.value, "value", node.value), ast.Call) and getattr(call.func, "id", "") in ("say", "answer")]
  quiet = all(node in says or isinstance(node, (ast.Pass, ast.Expr, ast.Assign, ast.AugAssign, ast.If)) and (any(isinstance(x, ast.Await) for x in ast.walk(node)) and calls_(node) <= {"sleep", "wait", "wait_for", "gather"} or calls_(node) <= {"print", "done", "answer", "tell", "len", "str", "join", "strip", "format", "range", "dedent", "append", "unnamed", "rename"}) for node in body)
  return frozenset(n for node in says for n in range(node.lineno, node.end_lineno + 1)), quiet
@draws("empty")
def empty(below, a):
  """Whether what ended shows him nothing: it only said words or waited, is a control of his with its own row, or a kit told the agent."""
  if a.lost: return not any(map(shown, a.acts))
  if a.kind == "run": return (for_itself(a) or bool(re.fullmatch(r"(if '' in held: )?(stop|pause|resume|tell)\(.*\)", a.code.strip()))) and not a.fault
  return not any(map(shown, a.acts)) and not a.fault and (not a.code or said_lines(a.code)[1] or stopped(a)) and not wrong(a)

@draws("programs")
def ran(below, those):
  """A stretch of work with no words to him, each an Act or a Said: one row that opens to each."""
  acts_ = [a for a in those if isinstance(a, Act)]
  if len(those) == 1 and not acts_: return show(those[0].sort, those[0])
  if len(those) == 1 or acts_ and unwritten(acts_[-1]): acts_[-1].times = len(acts_); return show("program", acts_[-1])
  if those[-1] in acts_[-1:] and fault_in(those[-1]) and not passed(those[-1]): return column(show("programs", those[:-1]), show("program", those[-1]))  # nobody went on from there, so he reads why
  key_ = f"run {key_of(those)}"
  calls_ = telling([b for a in acts_ for b in a.shown])
  open_ = folds.get(key_)
  bad = [a for a in acts_ if fault_in(a) or any(failing(b) for b in a.shown)][-1:]
  inside_ = bool(bad) and (mended(bad[0]) or ("",))[0] in {a.key for a in acts_}  # who opens it sees both
  took = max(a.end or a.at for a in acts_) - acts_[0].at if acts_ else 0
  talked = [s for s in those if is_a("talk", s)]
  with_ = [("Talked with " if not calls_ else ", talked with ", "dim"), *whom(s.to if s.own else s.who for s in talked)] if talked else []
  notes_ = [s.text for s in those if is_a("note", s)]
  if notes_ and (calls_ or with_): with_ += [lowers([(each, "dim")], ", ")[0] for each in notes_[:2]] + [(f" and {len(notes_) - 2} more", "dim")] * (len(notes_) > 2)
  words_ = summed(calls_) or ([] if with_ else [(notes_[0] + f" and {len(notes_) - 1} more" * bool(notes_[1:]), "dim")] if notes_ else [(f"{'Failed' if all(map(fault_in, acts_)) else 'Computed'} {len(acts_)} times", "dim")])
  right = [("  ", ""), *([] if open_ else outcome(calls_)), *(for_him(calls_[0]) if len(calls_) == 1 and not open_ else []), ("".join(f"  {halted_by(b)}" for b in calls_[-1:] if stopped(b)), "dim"), *(leads_on(bad[0]) if bad and not inside_ else []), (f"  {seconds(took)}" if took >= 1 else "", "faint"), *[icon(" open")] * bool(open_)]
  sign = "  " if open_ else icon("failed", red(bad[0])) if bad and not inside_ else icon("folded")
  head = text(*purposed([*words_, *with_], acts_, within() - 6 - measured(right)), lead=sign, right=right, cut=True, on=f"open {key_}")
  return column("", box(column(head, *([] if open_ else shows_too(calls_))), edge="none", pad=2), *[box(closer(node), edge="none", left=2) for a in those for node in [show("program" if isinstance(a, Act) else a.sort, a)]] if open_ else [])
def closer(node): return column(*node[2][1:]) if node and node[0] == "c" and node[2] and node[2][0] == text("") else node  # rows of one list need no air between them
def in_work(name): own, _, in_ = name.removeprefix("run ").partition("|"); return own, view.talk.acts.get(own), in_
@press("open", tip=lambda name: of_work(name))
def opens_it(name):
  """Open or close a row of work, and keep it under the pointer."""
  own, a, in_ = in_work(name)
  if in_.isdigit(): folds.setdefault(name, alone(a)); folds[f"{own}|"] = True  # a program opened itself while it ran, and with a line of it opened it stays so
  holds(key_of(row_) if (row_ := on_page(own)) else own, name)
def alone(a):
  """Whether a program did one thing and ended, so that its line stands open with no press."""
  return [b.end is None for b in a.shown] == [False]
def stands_so(who):
  """Why an agent that somebody waits for does not go on, or nothing."""
  s = session_of(who)
  holds_ = {"asks": "asks", "waits": "waits for", "halted": "is stuck:", "paused": "is"}.get(s and does(s))
  return f"{holds_} {doing(s).removeprefix('waits for ')}" if holds_ and doing(s) else ""
def asked_of(those):
  if len(all_ := {*map(agent_of, those)}) > 1 and all(all_): return [(many(len(all_), "agent"), "")]
  return comma([(name_of(who).replace("@people", "you"), "", *[f"goes {who}"] * bool(session_of(who))), (f", which {said_}" if (said_ := stands_so(who)) else "", "")] for who in dict.fromkeys(b.what for b in those))
def because(a):
  """What made the model be asked for this program, and what was still open then."""
  acts_ = [b for b in a.talk.acts.values() if b.row < a.row]
  since_ = max((b.row for b in acts_ if b.kind == "reply"), default=0)
  heard = lambda sort: [s for s in a.talk.log if is_a(sort, s) and since_ < s.row < a.row]
  came = [f"{'you' if s.who == me.who else s.who} said “{short(unmarked(s.text), 40)}”" for s in heard("talk") if not s.own]
  ends_ = [b for b in acts_ if shown(b) and since_ < b.last and not ((by := a.talk.acts.get(b.by)) and b.end and by.end and b.end <= by.end)]  # what its program did not wait for
  if ends_: came.append(f"{many(len(ends_), 'call')} ended" if ends_[1:] else f"“{ends_[0].question(40)}” was answered" if ends_[0].kind == "ask" else lowers([(worded(ends_[0], 40), "")])[0][0] + ", which failed" * wrong(ends_[0]))
  came = came or ["the previous one printed"] * any(b.printed and b.kind in ("reply", "run") and since_ <= b.row for b in acts_) or [f"{'the kit ' * (s.who in me.kits)}{s.who} told it something" for s in heard("told")]
  still_ = [worded(b, 40) for b in acts_ if shown(b) and (b.end is None or b.last > a.row)]
  return text(*[("began after ", "faint"), (some_of(came, 3), "dim")] if came else (), ("   still open: " if came else "still open: ", "faint") if still_ else "", (some_of(still_, 3), "dim"), lead="  ") if came or still_ else None
@draws("program")
def program(below, a):
  """A program: one row once it ended, and while it runs its lines. So many tries of a model with no word are one row."""
  if a.error and not a.code:
    said_, why_ = f"{model_now((a.words or ['The model'])[0])[0]} didn't answer{f' {a.times} times' * (a.times > 1)}", plain(a.error).removeprefix("cut: ")
    return column("", box(trouble([(f"{halted_by(a)} before it wrote", "dim")], look="stopped") if stopped(a) else trouble([(said_, "dim")], show("went on", a, went) or why_, "stopped") if (went := passed(a)) else trouble(said_, why_, acts=[("another model", "view model")]), edge="none", pad=2))
  if a.end is None and a.wrote is None: return show("writes", a)
  if not a.code: return None
  those, bad = telling(a.shown), fault_in(a)
  runs_ = going(a.shown)
  if not those and not bad and said_lines(a.code)[1]: return None
  asks_ = bool(runs_) and {f"{a.talk.id} {b.name}" for b in runs_} <= {q.key for q in questions()}  # all it waits for stands on the card
  open_ = folds.get(f"{a.key}|", bool(runs_) and not asks_)
  took = max([a.end or me.now, *[b.end or me.now for b in those]]) - min([a.wrote or a.at, *[b.at for b in a.shown]]) - max([b.stood for b in those], default=0)
  odd = [b for b in those if failing(b)]
  failed = bad or odd and not runs_
  culprit = next((b for b in those if bad and wrong(b) and because_of(b) == bad[1]), None)
  if runs_:
    each_second()
    asks_ = [b for b in runs_ if b.kind == "ask"]
    commands_, done = [b for b in runs_ if b.kind != "ask"], len(those) - len(going(those))
    what = [*([("Paused", "warn")] if is_held(a.name) else shine("Running" if commands_ else "Waiting")), *([(f" {many(len(commands_), 'command')}", "")] if commands_ else [(" for ", ""), *asked_of(asks_)]), (f", {done} done" * bool(done), "dim"), *([(", asking ", ""), *asked_of(asks_)] if asks_ and commands_ else [])]
  else: what = [*summed(those), *([(", failed" if those else f"Failed at line {bad[0]}", "dim")] if bad and getattr(culprit, "kind", "") != "write" else [])] or [(short(plain(a.error), 90) if a.error else "Printed " + short(a.printed.strip().split("\n")[-1], 90) if a.printed.strip() else "Computed", "dim")]
  if odd and not bad and not runs_ and those[1:]:  # what went wrong stands first
    what = [*lit_words(odd[-1], 60), *lowers(summed([b for b in those if b is not odd[-1]], 40), ", ")]
  if culprit and len(those) == 1: bad = None  # the row of the call says it
  result = ("", "dim") if open_ or asks_ else (halted_by(those[-1]), "dim") if those and stopped(those[-1]) else gave(those[0], me.width // 3) if len(those) == 1 and not bad else (", ".join(dict.fromkeys(f"exit {b.exit}" for b in odd)), red(a)) if odd else ("", "")
  if not runs_ and not open_ and those[1:] and not odd and not bad and not stopped(those[-1]): result = outcome(those)
  right = [("  ", ""), *pieces(result), *([] if runs_ else leads_on(a)), (f"  {seconds(took)}" if took >= 1 and not runs_ else "", "dim"), *(controls(a.name, runs_) if runs_ else []), *[icon(" open")] * bool(open_)]
  sign = icon("paused") if runs_ and is_held(a.name) else icon("failed", red(a)) if failed else icon("stopped") if those and stopped(those[-1]) else "  " if open_ else icon("folded")
  if failed and not runs_ and not open_ and not (those and stopped(those[-1])) and red(a) == "bad" and (why_ := f"{worded(culprit, me.width // 2)}: {bad[1]}" if culprit and bad else bad[1] if bad else because_of(culprit or odd[-1])):  # it waits for him: what for, and why below
    return column("", box(trouble(purpose([a], within()) or summed(those) or what, short(re.sub(r"\Aexit \d+: ", "", why_), 600), acts=[("open", f"open {a.key}|")], right=seconds(took) * (took >= 1), on=f"open {a.key}|"), edge="none", pad=2))
  if not runs_: what = purposed(what, [a], within() - 6 - measured(right))
  if not open_ and bad and not runs_: what = [*what, ("  " + short(bad[1], 200), "faint")]  # a later one mended it
  head = text(*what, lead=sign, right=right, cut=True, on=f"open {a.key}|")
  if not open_: return column("", box(column(head, *([text((bad[1], red(a)), lead="  ", most=6)] if bad and runs_ else shows_too(those))), edge="none", pad=2))
  return column("", plate(column(head, because(a) if folds.get(f"{a.key}|") else None, *lines_of(a, a.shown, runs_, bad, folds.get(f"{a.key}|") or not runs_))))
def is_held(name): return name in held_now()
def going_of(those): return ("?", "warn") if all(map(asks_me, those)) else ("‖", "warn") if all(is_held(b.name) for b in those) else (spin(), "accent turns")
def steered(name, runs_):
  return "resume" if is_held(name) else "pause", " ".join([name, *[b.name for b in runs_ if b.kind == "bash"]])
ENDS = [("  stopping", "dim")]
def is_ending(name):
  """Whether a stop of it is on its way: a command has some two seconds to end by itself."""
  a = view.talk.acts[name]
  return any({"", name} & {*s.names} and s.by != name and (hasattr(s, "got") or a.row < s.row) for s in [*unsent(), *view.talk.log[-50:]] if is_a("stop", s))
def controls(name, runs_=()):
  """The two presses at the row of what runs. A pause holds the program and each command of it that runs."""
  if me.may != "command": return []
  if is_ending(name): return ENDS
  way, those = steered(name, runs_)
  return [("  ", ""), (way, "faint", f"{way} {those}"), *stopping(f"stop {name}", ends_with(name)) * (not me.parts or name[:5] != "reply")]  # an app has that stop where he writes
def thing_of(b, most=24):
  return ("the question" if helper(b)[:1] == "@" else name_of(helper(b))) if b.kind == "ask" else short(worded(b, most).partition(" ")[2], most)
def under_it(name=""):
  """What a stop of this ends: what it began, and what that began, or all that runs."""
  those = [name]
  for r in view.talk.state.get("runs", ()): those += [r["name"]] * (not name or r["by"] in those)
  return those
def ends_with(name):
  return some_of([thing_of(b) for b in map(view.talk.acts.get, under_it(name)) if b and b.kind not in ("reply", "run")], 2) or "the program"
def for_each(verb, names): return "; ".join(f"{verb}({name!r})" for name in names)
press("stop", tip="click twice to stop it", acts=True)(lambda name: run("stop({name})", name=name) if is_sure(f"stop {name}") else None)
press("pause", tip="click to pause it", acts=True)(lambda names: run(for_each("pause", names.split())))
press("resume", tip="click to resume it", acts=True)(lambda names: run(for_each("resume", filter(is_held, names.split()))))

def lines_of(a, those, runs_, bad, whole):
  """A program by its lines: at the right what came of each call, below it what he opened or what runs."""
  code_ = whole_code(a)
  rows, made_, skips = by_line(python(code_ if whole else OPTIONS.sub("", code_))), [], wasted(a)
  at = collections.defaultdict(list)
  for b in those: at[min(b.line or len(rows), len(rows))].append(b)
  for t in unsaid(a) if a.end is None else ():  # its words stand below it
    if will_say(a, t): lo, hi = code_.count("\n", 0, t[0]), code_.count("\n", 0, t[1]) + 1; rows[lo:hi] = [None] * (hi - lo)
  said, _ = said_lines(code_)
  last_ = max((b.line or len(rows) for b in runs_), default=0)
  if not whole: rows = [None if n in said and n < last_ and n not in at else r for n, r in enumerate(rows, 1)]  # the page has these words
  quiet_ = {n for n in said if n not in at and n - 1 in said}
  words_ = {n for start_, end_, *_ in texts_of(code_) for lo, hi in [(code_[:start_].count("\n") + 1, code_[:end_].rstrip().count("\n") + 1)] if hi - lo > 4 and not folds.get(f"{a.key}|words") for n in range(lo + 1, hi)}  # the page has them as words
  shows_ = [n for n in range(1, len(rows) + 1) if rows[n - 1] and n not in words_ and (whole or n not in quiet_)]
  if not whole and len(shows_) > ROLLS:  # those around the last one that runs
    here_ = max(k for k, n in enumerate(shows_) if n <= last_)
    lo = max(0, min(here_ - ROLLS + 2, len(shows_) - ROLLS))
    shows_ = shows_[lo:lo + ROLLS]
  wide, before = within() - 12, 0
  gap = lambda n, of="": made_.append(text((f"… {many(n, 'line')}{of and ' of ' + of}", "faint"), lead=("     ", "aside"), on=f"open {a.key}|{of}"))
  for n in shows_:
    if n > before + 1 and not whole and any(rows[before:n - 1]): gap(n - before - 1)
    if n - 1 in words_: gap(n - before - 1, "words")
    before, some = n, at[n]
    each = ((busy := going(some)) or some or [None])[-1]
    name = f"{a.key}|{n}"
    opened = folds.get(name, alone(a))
    sign = going_of(busy) if busy else ("✗", "bad") if bad and bad[0] == n or any(map(wrong, some)) else (f"{n:>3}"[-3:], "faint")
    gives = (f"{len(busy)} running", "dim") if len(busy) > 1 else (f"{len(some)} done", "dim") if some[1:] and not busy else gave(each, wide // 3) if some and not (each.kind == "bash" and (busy or opened and not (each.exit or each.fails))) else ("", "")
    expects = usual(each) if len(busy) == 1 else ""
    fresh_ = max(b.end for b in some) + 0.3 - me.now if a.end is None and some and not busy else 0  # one that ends at once is still seen
    if fresh_ > 0: again(fresh_)
    own, *under = show("line", a, n, rows[n - 1]) or [rows[n - 1]]
    one_ = (runs_ or a.end is None) and len(some) == 1 and each.lasted >= 1  # what runs is read whole, and keeps its rows as it ends
    made_.append(text(*[[s, "faint"] for s, *_ in own] if n in skips else own, lead=[(f"{sign[0]:>3}  ", f"{sign[1]} aside")], role="code", cut=not (one_ or whole and opened), most=4 * (not opened),
      right=spaced(gives, (f"  {expects}" * bool(expects), "faint"), *lasting(a, some)) if some else None, fill="live" if busy or fresh_ > 0 else "", on=f"open {name}" if some else ""))
    if bad and bad[0] == n and not any(b.fails for b in some): made_.append(text((bad[1], "bad"), lead=("  └  ", "faint aside"), most=6))
    if len(some) > 1 and (busy or opened): made_ += [row_of(a, b, wide) for b in some if whole or b.end is None or agent_of(b)]
    elif some and opened: made_.append(came_of(each))
    elif busy: made_ += lately(each)
    made_ += under
  if before < len(rows) and not whole and any(rows[before:]): gap(len(rows) - before)
  return made_
def lately(b):
  """The last three rows of a command that runs, and none of one that ends at once or right behind its first word, or the page jumps."""
  if (early_ := max(0.12 - b.lasted, b.heard + 0.25 - me.now)) > 0: again(early_); return []
  rows = [r for r in rows_of(b.out[-3000:]) if plain(r).strip()][-3:] if b.kind == "bash" and b.end is None else []
  return [text(*r, lead=("     " if k else "  └  ", "faint aside"), role="code", cut=True) for k, r in enumerate(in_inks(rows, "dim"))]
def came_of(b, lead="  └  ", w=5): return row(text((lead, "faint aside"), w=w), box(detail(b), edge="none", grow=True))
def going(those): return [b for b in those if b.end is None]
def lasting(a, those):
  """How long these calls of a program took or take, and the press that ends the one that runs while others do too."""
  going_, time_ = going(those), max(b.lasted for b in those)
  ends_ = [] if len(going_) != 1 or me.may != "command" or len(going(a.acts)) < 2 or is_ending(a.name) else ENDS if is_ending(going_[0].name) else stopping(f"stop {going_[0].name}", thing_of(going_[0]), "")
  return [*ends_, (f"  {seconds(int(time_) if going_ else time_)}" if time_ >= 1 else "", "accent" if going_ else "dim")]
def row_of(a, b, wide, lead="  └ "):
  """A call on a row of its own. An agent that was asked stands there by its name, with its work and then with what it found."""
  name, who = f"{a.key}|{b.name}", agent_of(b)
  sign, ink = going_of([b]) if b.end is None else (icon("failed" if wrong(b) else "stopped" if stopped(b) else "done")[0][0], red(b) if wrong(b) else "dim") if who else (" ", "")
  lead_, time_ = [(lead, "faint aside"), (f"{sign} ", f"{ink} aside")], lasting(a, [b])
  if who:
    most = min(max(len(name_of(agent_of(each))) for each in a.shown if agent_of(each)), wide // 3)
    head = row(text((name_of(who), "keyword", f"goes {who}"), lead=lead_, cut=True, w=len(lead) + 4 + most), text((b.question(wide) if (why_ := stands_so(who))[:5] in ("", "waits") else why_, "dim") if b.end is None else gave(b, wide), right=time_, cut=True, grow=True), on=f"open {name}")
  else: head = text(*python(f"{b.kind}({short(str(b.words[0] if b.kind != 'ask' else b.words[2]), 200)!r})"), lead=lead_, right=spaced(gave(b, wide // 3), *time_), role="code", cut=True, on=f"open {name}")
  return column(head, came_of(b, "", len(lead) + 3)) if folds.get(name) else head
def usual(b):
  """How long the same command took before, once it takes longer, and how long it may take."""
  took = b.runs.get("usual")
  if not took or b.lasted < 5 or b.lasted < 2 * took: return ""
  return f"usually {seconds(took)}" + (f", may take {seconds(b.runs['limit'])}".replace(" 00s", "") if b.runs.get("limit") else "")

OPENS = re.compile(r"""(?m)^[ \t]*(?:(?P<say>(?:await )?say\()|(?P<name>[A-Za-z_]\w*)\s*\+?=)\s*(?:text=)?[\s(\[]*(?:(?P<join>["'](?:\\n)+["'])\.join\()?[\s(\[]*(?=[rfRF]{0,2}["'])""")
LITERAL = re.compile(r"""(?s)([rfRF]{0,2})(\"{3}|'{3}|\"|')((?:\\.|(?!\2).)*)(\2)?""")
LETTERS = {"n": "\n", "t": "  ", "\n": ""}
def is_prose(said):
  """Whether a person reads a text of a program, and it is no file of code: words in rows, with few signs of a language."""
  full = [r for r in said.split("\n") if r.strip()]
  return bool(full) and len(re.findall(r"[=(){};<>$|\\]", said)) < len(said) / 40 and len(said.split()) >= 3.5 * len(full)
@functools.lru_cache(20)
def texts_of(code_):
  """What a person can read of a program as it comes, each with its begin and end: "said" in a say(), "named" said by its name, "quiet" a long one before that, "waits" one too short to tell."""
  made_, at = [], 0
  while m := OPENS.search(code_, at):
    at, said, open_, each, listed = m.end(), "", True, None, "[" in m[0] or m["join"]
    while each := LITERAL.match(code_, at):
      part_ = each[3] if "r" in each[1].lower() else re.sub(r"(?s)\\(.)", lambda e: LETTERS.get(e[1], e[1]), each[3])
      if "f" in each[1].lower(): part_ = re.sub(r"\{\{|\}\}|\{[^{}]*\}?", lambda e: e[0][0] if e[0] in ("{{", "}}") else "…", part_)
      said += ("\n" if listed and said else "") + part_
      at, long_ = each.end(), each[2][1:] or said.count("\n") > 1 or len(said) > 160
      if not each[4]: break
      open_ = False
      at = re.compile(r"[ \t\n]*(?:#[^\n]*\n[ \t\n]*)*[+,]?[ \t\n]*").match(code_, at).end() if re.match(r"[ \t]*(?:[+,]|\n[ \t]*[rfRF]{0,2}[\"'])", code_[at:]) and (listed or "(" in m[0] or m["say"]) else at
    if m["say"]: how = "said"
    elif not long_ and not listed: continue
    elif len(said) < 60 and at >= len(code_): how = "waits"
    elif not is_prose(said) or len(said) < 60: continue
    else: how = "named" if re.search(rf"\bsay\([^\n]*\b{m['name']}\b", code_[at:]) else "quiet"
    open_ = open_ or each and not each[4]
    made_.append((m.start(), at, said if not each or each[4] else re.sub(r"\S+\Z", "", said.removesuffix("\\")), how, m["name"]))
  return made_
def spoken(code_):
  """A program as it comes, without its texts and what only says them, whose lines are empty, and these texts."""
  texts_, blank_ = texts_of(code_), lambda m: "\n" * m[0].count("\n")
  for start_, end_, *_ in reversed(texts_):
    end_ = (code_ + "\n").index("\n", end_)
    code_ = code_[:start_] + "\n" * code_[start_:end_].count("\n") + code_[end_:]
  names_ = "|".join({t[4] for t in texts_ if t[4]})
  if names_: code_ = re.sub(rf"(?m)^[ \t]*(?:await )?say\([^\n]*\b(?:{names_})\b[^\n]*$|^[ \t]*(?:s|sa|say|say\([^\n)]*)\Z", blank_, code_)
  return SAID.sub("", code_) if not code_.strip() else code_, texts_
SAID = re.compile(r"\A\s*(?:#[^\n]*\n\s*)*\Z")  # nothing but remarks is no code yet
def key_in(a, t): return a.talk.kept.get(key_ := f"{a.name}~{t[0]}", key_)
def unsaid(a):
  return [t for t in texts_of(a.code) if t[3] != "waits" and key_in(a, t) not in a.said]
@draws("key")
def key_said(below, a, said):
  """The key that these words had while their program was written: of the text which begins so, or of the next one whose beginning nobody knew."""
  those = [(re.split("…", t[2])[0].strip()[:60], key_in(a, t)) for t in unsaid(a)]
  return next((key_ for begins_, key_ in those if begins_ and begins_ in said), "") or next((key_ for begins_, key_ in those if not begins_), "")
def will_say(a, t):
  """Whether a program in writing says this text once what runs before it ended: a line of its own does, and none under a condition."""
  return a.code[t[0]] not in " \t" if t[3] == "said" else t[3] == "named" and re.search(rf"(?m)^(?:await )?say\([^\n]*\b{t[4]}\b", a.code[t[1]:])
@draws("over")
def said_all(below, a):
  """Whether a program has nothing behind the last words that it said."""
  code_, texts_ = spoken(a.code)
  return bool(texts_) and key_in(a, texts_[-1]) in a.said and ("\n" + code_).rstrip().count("\n") <= a.code.count("\n", 0, texts_[-1][0])
def never_sure(a, t): return a.end is None and bool({"", a.name} & {*held_of(a.talk.state)}) or any((b.end is None or b.halted) and b.line and "await" in "\n".join(a.code[:t[0]].split("\n")[b.line - 1:]) for b in a.acts)  # what it says can still come otherwise, or never. A paused one says nothing
def stands_half(a, t): return bool(a.talk.half) and a.talk.half.text.startswith(t[2].rstrip())
@draws("again")
def again_(below, a, more):
  """The key of the text in this answer that says what was cut before, and so many letters more."""
  half_ = a.talk.half.text
  return next((key_in(a, t) for t in unsaid(a) if t[2].startswith(half_) and len(t[2].rstrip()) >= len(half_) + more), "")
@draws("lost")
def lost(below, a, under):
  """What an answer had said when it was cut, since no say() brings it any more, with why below it where no row says that."""
  texts_ = [t for t in unsaid(a) if t[2].strip() and not never_sure(a, t)]
  a.lost = a.lost or bool(texts_)
  made_ = [Said(a.talk, a.last, a.at, a.talk.name, t[2].rstrip(), by=a.name, own=True, quiet=t[3] == "quiet", key=key_in(a, t), place=a.last + 0.4) for t in texts_ if not stands_half(a, t)]
  if made_ and not under: why_ = halted_by(a) if a.halted else plain(a.error).removeprefix("cut: "); made_[-1].why = why_[:1].upper() + why_[1:]
  return made_
@draws("spread")
def spread(below, a):
  """The rows of a program that runs. Each text for a person has one, and keeps it in the log."""
  if a.end is not None: return [a]
  code_, _ = spoken(a.code)
  lines_, above_, below_, stood = code_.split("\n"), [], [], False
  folded_, a.folded = a.folded, []
  for t in unsaid(a):
    if not t[2].strip() or a.wrote is not None and not will_say(a, t): continue
    if stands_half(a, t): stood = True; continue
    waits_, said_, key_ = never_sure(a, t), t[2], key_in(a, t)
    if waits_ and (b := awaited(a.talk)) and me.now - b.at < 0.5:  # what runs can be over in a moment
      again(0.5)
      if key_ not in me.laid: continue
      waits_ = key_ in folded_
    if waits_: a.folded += key_,
    if waits_ and "…" in said_ and not (said_ := re.match(r"(?s)(?:.*(?:(?<!\d)[.!?](?=\s)|\n))?", said_.partition("…")[0])[0].rstrip()): continue  # no sentence without its end
    (below_ if "".join(lines_[:a.code.count("\n", 0, t[0])]).strip() else above_).append(Said(a.talk, a.row, a.at, a.talk.name, said_, by=a.name, own=True, writes=True, quiet=waits_ and "waits" or t[3] == "quiet", key=key_))
  return [*above_, *[a] * bool(a.wrote is not None or code_.strip() or not (stood or above_ + below_)), *below_]
def reasons(why):
  """Why no reply comes, as pieces, in which each command that he can give is a press."""
  said = lambda to: to if not me.parts else "another model" if to == "/model" else (show("way", f"orders {to}") or [to])[0]
  return [(said(part_), "accent", f"orders {part_}") if n % 2 else (part_, "dim") for n, part_ in enumerate(re.split(r"(?<![^\s])(/[a-z_]+(?: [\w.-]*[\w-])*)(?=[.,;:]?(?:\s|$))", why)) if part_]
def at_or_in(until): return f"at {clock(until)}" if until - me.now >= 60 else f"in {seconds(max(1, int(until - me.now)))}"
def held_up(a, stuck):
  """Why no reply comes: in one row where it goes on by itself, which a press opens, and whole where it waits for him."""
  until = stuck.get("until"); parts_, name = [*reasons(short(stuck["why"].replace(f" until {clock(until or 0)}", ""), 600)), *(show("tries again", stuck) or [])], f"{a.key}|why"
  orders_, stops_ = [each for each in parts_ if each[2:]], stopping(f"stop {a.name}", ends_with(a.name)) * (not me.parts)
  if not until: return text(("Waiting for you", "warn"), *[(": ", "warn"), *parts_] * (not stops_here()), lead="  ", right=stops_, most=6)
  says_, open_, behind_ = f"furb tries again {at_or_in(until)}", bool(folds.get(name)), [x for each in orders_ for x in (("  ", ""), each)]
  first, fits_ = (says_ + ", and nothing is lost" * (not me.parts), "warn"), lambda those: measured([first, *those, *stops_]) + 6 <= within()
  if fits_(parts_): return text(first, ("  ", ""), *parts_, lead="  ", right=stops_)
  head = text(first if fits_(behind_) else (says_, "warn"), *behind_, lead=icon("open" if open_ else "folded"), right=stops_, cut=True, on=f"open {name}")
  return column(head, *[text(*parts_, lead="  ", most=6)] * open_)
def dry_since(a):
  """Since when no reply comes: one that begins anew at a word of his waits on for the same."""
  at = a.at
  for each in reversed([x for x in a.talk.log if is_a("reply", x) and x.row < a.row]):
    if each.code or (each.wrote or each.end or 0) + 2 < at: break
    at = each.at
  return at
@draws("writes")
def writes(below, a):
  """A program while its agent writes it: its lines as they come, but for its texts, which spread() draws."""
  each_second()
  stuck, open_ = (a.runs or {}).get("stuck"), folds.get(f"{a.key}|")
  code_, texts_ = spoken(a.code)
  waits_ = any(t[3] == "waits" for t in texts_)
  if stuck: head = held_up(a, stuck)
  else: head = text(*[("Paused", "warn")] if is_held(a.name) else shine("Writing code" if code_.strip() else "Writing" if a.code.strip() else "Thinking"), lead="  ", right=[(f"  {seconds(int(a.lasted))}", "dim"), *controls(a.name)] if a.lasted >= 1 else None, cut=True)
  if not code_.strip():
    if (a.acts or texts_) and not waits_ and a.lasted < 1: return None
    return column("", box(column(head), **BARE))
  rows = [(n, r) for n, r in enumerate(by_line(code.__wrapped__(code_, "py")) if len(code_) < 20000 else [], 1) if r and letters(r).strip()]
  at = {b.line: b for b in a.shown}
  shown_ = []
  for n, r in rows if open_ else rows[-ROLLS:]:
    b, name = at.get(n), f"{a.key}|{n}"
    shown_.append(text(*r, lead=(f"{n:>3}  ", "faint aside"), cut=not open_, role="code", right=spaced(gave(b, me.width // 4)) if b and (b.end or b.kind != "bash") else None, fill="live" if b and b.end is None and (b.lasted >= 0.3 or again(0.3)) else "", on=f"open {name}" if b else ""))
    if b: shown_ += [came_of(b)] if folds.get(name) else lately(b)
  hidden_ = len(rows) - ROLLS
  more_ = [text((f"… {many(hidden_, 'line')} above" if not open_ else "show only the last lines", "faint"), lead=("     ", "aside"), on=f"open {a.key}|")] if hidden_ > 0 else []
  return column("", plate(column(head, *more_, *shown_)))

@draws("command")
def commanded(below, a):
  if a.who == "furb": return column("", text((short(a.printed, 400), "dim"), lead=icon("came"), **INSET)) if a.printed.strip() else None  # where a copy begins
  line, mine, bad = typed_as(a.code, a.did), a.who == me.who, fault_in(a)
  body = [text((line, "bold" if line[:1] == "/" else "dim"))] if line[:1] == "/" or a.did else [text(*(row_ or [""]), role="code") for row_ in by_line(python(line))]
  busy = [b for b in a.shown if (b.end is None and a.lasted >= 0.3 or b.kind == "ask" and helper(b)[:1] == "@")]  # his answer stays there
  right = [(f"{halted_by(a)}  " * stopped(a), "dim"), (clock(a.at), "faint")] if a.end is not None else [*shine("Running"), (f" {seconds(int(a.lasted))}" if a.lasted >= 1 else "", "faint"), *controls(a.name, busy)] if a.lasted >= 0.3 else again(0.3) or None
  head = text((a.who or a.talk.name, "bold"), right=right, cut=True) if not mine else None
  if body and not head: body[0][1]["right"] = pieces(right or [])
  said, more_ = beyond(re.sub(r"(\A|\n)stopped at line .*\Z", "", plain(a.printed).strip()) if stopped(a) else plain(a.printed).strip(), a.key)
  if bad: body += ["", trouble(*whys(bad[1]), acts=[("send again", f"orders {line}")] * (line[:1] == "/") + [("edit", f"writes {'/run ' * (line[:1] != '/')}{line}")])] * (mine or not a.did); out_ = None
  else: out_ = box(column(markdown(said) if a.end is not None else text(said, role="code"), more_), **BARE) if said else None
  return column("", plate(column(head, *body), "fill", edge="bar", style="you" if mine else "dim"), *[row_of(a, b, within() - 12) for b in busy], *[""] * bool(out_), out_)

# What the second button offers on a thing: its name first, then each act.

def adds(said): one("Input").type("type", said)
def copies(said, what="it"): return (f"copy {what}", lambda: copy(said() if callable(said) else said))
def of_file(path): return [("open it", lambda: do("open", path)), copies(path, "its path"), ("add it to my message", lambda: adds(f'@"{path}" ' if " " in path else f"@{path} "))]
@menu("file")
def _(path): return [(tailed(inside(path), 40), None), *of_file(inside(path))]
@menu("link")
def _(url): return [(short(re.sub(r"\Ahttps?://", "", url), 40), None), ("open it", lambda: do("open", url)), copies(url, "its address"), ("add it to my message", lambda: adds(f"{url} "))]
@menu("clip")
def _(said): return [(short(said, 40), None), copies(said)]
def pasted_(said): return f"Pasted text, {many(said.count(chr(10)) + 1, 'line')}", None
@menu("pasted")
def _(rest):
  if not (said := paste_of(rest)): return []
  return [pasted_(said), ("fold it" if folds.get(f"pasted {rest}") else "open it", lambda: presses(f"pasted {rest}")), copies(said), ("add it to my message", lambda: one("Input").type("paste", said))]
@menu("caret")
def _(at_):
  if not (thing := at_place(at_)): return []
  lo, hi, kind, what = thing
  does = lambda words_: (words_, lambda: presses_on(thing))
  own = {"paste": lambda: [pasted_(what), does("turn it back into text"), copies(what)], "skill": lambda: [(f"${what}", None), does("choose another one"), copies(f"${what}", "its name")],
    "session": lambda: [(f"@{called(s) if (s := session_of(what)) else what}", None), does("go there")]}.get(kind, lambda: [(tailed(what, 40), None), *of_file(what)[:2]])
  return [*own(), ("remove it", lambda: change(lo, hi + draft.text[hi:hi + 1].isspace()))]
def of_running(name, runs_):
  way, those = steered(name, runs_)
  return [(f"{way} it", lambda: presses(f"{way} {those}")), ("stop it", lambda: run(f"stop({name})", name=name))] if me.may == "command" and runs_ else []
@menu("open")
def _(name):
  own, a, in_ = in_work(name)
  if not a: return []
  those = [b for b in a.shown if not in_ or in_ in (str(b.line), b.name)]
  b = those[0] if len(those) == 1 else None
  fold_ = ("fold it" if folds.get(name) else "open it", lambda: opens_it(name))
  runs_ = going(those)
  if name[:4] == "run " or not b: return [(short(purpose([a], 40) or f"Program of {clock(a.at)}", 40), None), fold_, copies(whole_code(a) and (lambda: whole_code(a)), "its code"), *[copies(plain(a.printed).strip(), "its output")] * bool(a.printed.strip()), *of_running(a.name, runs_)]
  title, all_ = (short(worded(b, 40), 40), None), lambda: whole_of(b, "value")
  all_()  # here by the time he copies it
  holds_ = of_running(b.name if in_ else a.name, runs_)
  if b.kind in ("read", "write"): return [title, fold_, *[(f"{what} the file" if what == "open" else what, f) for what, f in [("open", of_file(inside(b.what))[0][1]), *of_file(inside(b.what))[1:]]], *holds_]
  if b.kind == "bash": return [title, fold_, copies(b.what, "the command"), *[copies(lambda: plain(all_() or b.out), "its output")] * bool(b.value or b.out), *holds_]
  return [title, fold_, *[(f"go to {name_of(helper(b))}", lambda: presses(f"goes {helper(b)}"))] * bool(b.kind == "ask" and session_of(helper(b))), *[copies(lambda: told(all_()), "the answer")] * (b.kind == "ask" and b.end is not None), *holds_]
@menu("stop")
def _(name):
  a = view.talk.acts.get(name)
  return [(short(worded(a, 40) if a.kind not in ("reply", "run") else "What runs now", 40), None), *of_running(name, [a])] if a else []
