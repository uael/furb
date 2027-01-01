
ROLLS, TAIL, WHOLE, SMALL = 7, 40, 400, 12  # lines shown of a program at work, an output, one he opened, and a change with no press
OPTIONS = re.compile(r"""(?<=["')\d])(?:, (?:ok|show)=(?:\([^()\n]*\)|\w+(?:\([^()\n]*\))?))+(?=[,)])""")  # what serves its agent alone
VERBS = {"begin": ("Started", "agent"), "end": ("Ended", "agent"), "bash": ("Ran", "command"), "read": ("Read", "file"), "write": ("Changed", "file"), "ask": ("Asked", "question"), "kit": ("Loaded", "kit"), "look": ("Used", "kit")}

def fault_in(a):
  """The fault that ended a program, as its line, reason and failed call, or None, as for a stop or his own words to a choice."""
  if not a.fault or a.halted or (by := ended_by(a)) and by.halted or any(b.kind == "ask" and told(b.value).split("\n")[-1] == a.fault["why"] for b in a.acts): return None
  return a.fault.get("line") or next((b.line for b in reversed(a.acts) if b.fails), 0), because_of(by) if by else REFUSED.sub("", a.fault["why"]), by
REFUSED = re.compile(r"\A(furb\.)?Refused: |[.:] It wrote:$")
def ended_by(a):
  """The call whose fault ended a program, or None: the fault ends as its reason or what it wrote."""
  why_ = REFUSED.sub("", plain(a.fault["why"])).strip()
  ends_ = lambda b: any(plain(one).endswith(why_) for one in said) if (said := [one.rstrip() for one in (b.error, str(b.value or "")) if one.strip()]) else b.last == a.fault["cause"]
  return next((b for b in reversed(a.acts) if b.fails and ends_(b)), None) if why_ else None
NAMES_IT = re.compile(r"^\W{0,8}(?:(?:line )?\S*:\s+)*(?:(?i:(?:\w+ )?[\w.]*(?:error|exception|fatal|panic)(?: \w+)?(?:[:\[]|$)|usage:|(?:(?:failed|unable) to|cannot|can't|could not|no such|(?:\w+ )?not found|unknown|invalid|missing|permission)\b)|(?:test result: )?(?:FAIL(?:ED)?|ERROR|FATAL|REFUSED|RED)\b|(?:\w+ )?[1-9]\d* (?:fail(?:ed|ing|ures?)|errors?)\b|thread '.*panicked)")
ENDS_AS = {124: "ran out of time", 126: "may not be run", 127: "no such command", 130: "interrupted", 137: "killed", 139: "crashed", 143: "ended from outside"}
def unlit(said): return re.sub(r"\[\d[\d;:]*m(?!\])", "", plain(said))  # no colors of a command: an error keeps only their numbers
def reason_in(said, command):
  """The last line like a fault, or said by a program of the command, or the only one."""
  rows = [r.strip() for r in unlit(said[-8000:]).split("\n") if re.search(r"\w", r)]
  return re.sub(r"\AFAILED \(\w+=(\d+)\)\Z", r"\1 failed", next((r for r in reversed(rows) if NAMES_IT.search(r) or re.search(rf"(?:^|[|;&(/\n])\s*{re.escape(r.partition(': ')[0])}\s", command)), rows[0] if len(rows) == 1 else ""))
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
@on("row", "late row")
def _(t, r):
  if (a := t.acts.get(r.get("name"))) and a.exit == 0: t.greens |= {p: max(a.row, t.greens.get(p, 0)) for p in checks(a)}
def failing(b):
  """Whether an exit code is a fault. ok= names those that are none, and by ok=None only a check counts that no later run mended."""
  return b.exit and not by_command(b) and (wrong(b) or b.words[4:5] == [None] and (own_ := checks(b)) and all(b.talk.greens.get(p, 0) < b.row for p in own_))

def asks_me(b): return b.kind == "ask" and helper(b) in ("@people", me.who)
def agent_of(b): return helper(b) if b.kind == "ask" and not is_name(helper(b)) and helper(b) != b.talk.name else ""  # the agent it asked
def last_line(b): return next((r for r in reversed(plain(str(b.end and b.value or b.out)[-2000:]).split("\n")) if re.search(r"\w", r)), "")
def gave(b, wide):
  """What came of a call, for the right end of its row: (text, look), or some of them."""
  if made_ := show(f"gave {b.kind}", b): return made_
  if b.kind == "bash" and by_command(b) and not b.fails: return "", "dim"
  if b.end is None: return ("waiting for you", "warn") if asks_me(b) else (short(last_line(b), wide), "dim")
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
    case "ask": return short(re.sub(rf"\A{re.escape(name_of(helper(b)))}(?::|\s+[–—-])\s+", "", unmarked(told(b.value))), wide), "dim"
  return "", "dim"

@functools.lru_cache(100)
def differs(old, new):
  """Two versions of a file as the rows of a change, each as [sign, line, text], two lines around each place."""
  a, b = (re.split(r"\r?\n", said)[:-1 if said[-1:] == "\n" else None] if said else [] for said in (old, new))  # as by_line() and an editor count: splitlines() also ends a line at a form feed or U+2028
  made_ = []
  for group in aligned(a, b).get_grouped_opcodes(2):
    if made_: made_.append(["┆", 0, ""])
    some = [each for op, i, j, k, l in group for each in [["-", n + 1, a[n]] for n in range(i, j) if op != "equal"] + [[" " if op == "equal" else "+", n + 1, b[n]] for n in range(k, l)]]
    while some[0][0] == " " and not some[0][2].strip(): some.pop(0)  # an empty line around it says nothing
    while some[-1][0] == " " and not some[-1][2].strip(): some.pop()
    made_ += some
  return made_
def over_words(those, marks_):
  """The pieces of a line, where each letter that has a mark gets the look of that."""
  marked = itertools.chain((mark for said, mark in marks_ for _ in said), itertools.repeat(""))
  signs = [(sign, next(marked) or look_) for said, look_ in those for sign in said]
  return [["".join(sign for sign, _ in some), look_] for look_, some in itertools.groupby(signs, key=lambda one: one[1])]
CHANGED = 400  # rows of one change that show
@functools.lru_cache(60)
def drawn_change(old, new, ending):
  """Each line with its number, in the colors of the language, and what differs plain on a stronger ground."""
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
    those = [(said, "dim")] if sign not in colored else colored[sign][n - 1] if n <= len(colored[sign] or ()) else code(said, ending)
    made_.append(text(*over_words(those, marks_.get(k, ())), lead=[(f"{n or '':>{high}} ", "faint aside"), (sign.replace("-", "−") + " ", {"+": "good", "-": "bad"}.get(sign, "faint") + " aside")], fill={"+": "plus", "-": "minus"}.get(sign, ""), role="code"))
  return [*made_, *[text((f"… {many(len(rows) - CHANGED, 'more row')}", "faint"), lead=" " * (high + 3))] * (len(rows) > CHANGED)]
def changed_by(b):
  _, now_, _, was, *_ = [w if isinstance(w, str) else "" for w in (*whole_of(b, "words"), "", "", "", "")]
  if len(now_) + len(was) > 400_000: return [text(("too long to show here: click its name to open the file", "faint"))]
  return drawn_change(was, now_, b.what.rpartition(".")[2]) or [text(("no changes" if was == now_ else "only line ends changed", "faint"))]

# The 16 named colors become inks of furb, readable on each paper. Any other is plain.

HUES = "faint", "bad", "good", "warn", "number", "call", "string", ""  # from black to white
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
  if b.kind == "ask": return column(markdown(str(whole_of(b, "words")[2]), within() - 9), *[row(text(icon("gave"), w=2), box(markdown(told(whole_of(b, "value"))), edge="none", grow=True))] * (b.end is not None and not b.error))
  said = told((b.end and whole_of(b, "value")) or "") or b.out  # what runs has no other
  rows = rows_of(said)
  if rows == [""]: return why_ or text(("no output yet" if b.end is None else "stopped, with " * stopped(b) + "no output", "faint"))
  most = WHOLE if folds.get(f"{b.by}|{b.name}") or folds.get(f"{b.by}|{b.line}") else TAIL
  over = lambda way: [text((f"… {len(rows) - most} lines {way}", "faint"), role="code")] * (len(rows) > most)
  if b.kind == "read": return column(fenced("\n".join(rows[:most]), posixpath.splitext(b.what)[1][1:]), *over("below"))
  if sight.seek: rows = rows[:max(next((n for n, r in enumerate(rows) if sight.seek.lower() in plain(r).lower()), 10**9) + TAIL // 2, TAIL)]
  return column(*over("above"), *[text(*r, role="code") for r in in_inks(rows[-most:])], why_)
def sort_of(b):
  if b.kind == "look" and len(b.words) > 1: return {b.words[0]: "Read", "change": "Could not change" if b.error else "Added to" if isinstance(b.value, dict) and b.value.get("was") == "" else "Changed"}.get(b.words[1], "Used"), "kit"  # by its own name a kit lists what it holds
  return ("Could not change", "file") if b.kind == "write" and b.error else VERBS.get(b.words[0]["do"] if b.kind == "furb" else b.kind, (b.kind, "call"))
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
  """The parts of a command that run a program, each with its pipe. Those that only prepare or look count where no other is."""
  left, made_ = re.sub(r"(?m)^\s*#.*$", "", GIVEN.sub("", bared(command[:4000]))), []
  for m in itertools.islice(PARTS.finditer(left), 60):  # one line can hold a thousand
    said = left[AROUND.match(left, m.start(), m.end()).end():m.end()].strip()
    name = basename(re.match(r"[^\s;]*", said)[0])
    if name[:1] not in ("", "\\") and "=" not in name and name not in SHELL: made_.append((said, name in PREPARES))
  loud = any(not quiet for _, quiet in made_)
  return [said for said, quiet in made_ if not (loud and quiet)]
TELLS = re.compile(r"(?:wc|cat|ls|head|tail|grep|sed|awk|sort|echo|printf|date|uptime|pwd|rm)\b")  # what only looks at what came
LOOP = re.compile(r"\s*(?:cd [^;&\n]+(?:&&|;|\n)\s*)?(for|while|until)\b([^;\n]*)")
def loop_of(command):
  those = parts_of(command)
  if not (m := LOOP.match(command)) or any(program_of(said) not in PREPARES for said in those): return ""
  return "a loop" + (f" {m[1]}{m[2].rstrip()}" if m[1] != "for" else f" with {program_of(those[0])}" if those else "")
def split_of(said):
  """The program of a part of a command, with the word that says its act and nothing before it, and all else of that part."""
  said = re.sub(r"""\A(['"]?)\S*/([^\s'"]*)\1""", r"\2", said[m.end() if (m := STARTS.match(said)) else 0:])
  if said.strip("'\"")[:1] in "-$": return "a script", ""
  said = re.sub(r"(?s)\A(curl|wget)\s.*?(https?://[^\s'\"]+).*", r"\1 \2", said)
  if m := TWO_WORDS.match(said): return f"{m[1]} {m[2]}", said[m.end(1):m.start(2)].rstrip() + said[m.end():]
  name = re.match(r"[^\s;|&<>]*", said)[0]
  return name.strip("\"'(),:"), said[len(name):]
def program_of(said): return split_of(said)[0]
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
  if len(those) == 1 and not loop_of(command): name, more = split_of(those[0])
  else: name, *rest = programs_of(command) or [""]; more = "".join(f", {each}" for each in rest)
  return untemp(name or bared(command)), brief(more)
def worded(b, most=90): return letters(spelled(lit_words(b), most))
def altered_in(own, b, those):
  """The name of a file that a call changed as a press of its own, by which its change stands below the row `own`."""
  return [(*p[:2], f"alters {own}|change {file_of(b)}") for p in those] if own and b.kind == "write" and b.end is not None and not b.error else those
def spelled(those, room):
  """A row of as many of these entries as have room for what names them, then more of each. An entry is its parts, each (rank, form, ..) from the longest form: 0 names it, 1 its lines, 2 its words, 3 its folders."""
  bare_ = lambda n: sum(measured(pieces(form)) for each in those[:n] for rank, form, *_ in each if not rank) + 2 * (n < len(those))
  n = next((n for n in range(len(those), 1, -1) if bare_(n) <= room), 1)
  parts = [(rank, (k, at), forms) for k, each in enumerate(those[:n]) for at, (rank, *forms) in enumerate(each)]
  lines_ = sum(measured(pieces(forms[0])) for rank, _, forms in parts if rank == 1)  # all or none: a file with none beside one that has some reads as unchanged
  shown = in_room(max(room, bare_(1)), ("", [(" …", "faint")] * (n < len(those))), *[(at, *forms) for rank, at, forms in sorted(parts) if rank != 1 or lines_ <= room - bare_(n)])
  got = [p for at in [*[at for _, at, _ in parts], ""] for p in shown.get(at, ())]
  return got[:-1] if letters(got)[-3:] == "… …" else got
def entry(name, more="", gap="", look="dim"): return [(0, name if isinstance(name, list) else [(name, "dim")]), (2, fitting(more, look, least=10, most=90, pre=(gap, "dim")))]
def lowers(those, before=""):
  (rank, [(said, *how), *rest_]), *more = those[0]
  return [[(rank, [(before + said[:1].lower() + said[1:], *how), *rest_]), *more], *those[1:]]
def and_then(those, more): return [*those, *(lowers(more, ", ") if those and more else more)]
def lit_words(b, own=""):
  """What a call does, as one entry: its file in the ink of files, and one that it changed bold."""
  verb, thing = sort_of(b)
  does = lambda what, more="", gap="": [entry(f"{verb} {what}", more, gap)]
  if for_him(b): return [entry("Decided for you", b.question(90), "  ")]
  if thing in ("question", "agent"): return [entry([(f"{verb} ", "dim"), *whom([helper(b)])], b.question(90) if b.kind == "ask" else "", "  ")]
  if b.kind == "furb": return does(f"the {thing} {short(b.words[0].get('name') or b.words[0].get('in') or 'itself', 90)}")
  if b.kind in ("read", "write"):
    path = untemp(inside(file_of(b))); at = path[:-1].rfind("/") + 1
    return [[(0, [("Changing " if b.kind == "write" and b.end is None else f"{verb} ", "dim")]), (3, *[altered_in(own, b, [(said, "dim")]) for said in [path[:at], *["…" + path[n:at] for n in range(at) if path[n] == "/"]]]),
      (0, altered_in(own, b, [(path[at:], "bold" * (b.kind == "write" and not b.error))]))]]
  if b.kind == "bash":
    if by := by_command(b): return does(by)
    name, more = done_by(plain(b.what), (b.exit or b.error) and not stopped(b))
    return does(short(name, 90), more.strip(), more[:1].strip(","))
  if b.kind == "look" and b.words[1:]: return does(b.words[0], brief(next((w for w in (b.words[2:3] or [[]])[0] or [] if isinstance(w, str) and w), b.words[1] if verb == "Used" else "")), ": ")
  return does(tailed(inside(untemp(b.what if b.words else "")), 90))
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
  return comma([(name_of(name), "keyword", f"goes {name}") if not is_name(name) else ("you", "dim")] for name in dict.fromkeys(names_))
def comma(those): return [piece for n, some in enumerate(those) for piece in [(", ", "dim")] * bool(n) + some]
def helper(b): return str((b.words[0].get("name") or "itself") if b.kind == "furb" else b.words[0])
def telling(those):
  """The calls that a row names: no read before a change, no begin and end of an asked agent, and none of itself."""
  way_ = lambda b: (b.kind, {"read": file_of, "furb": helper}.get(b.kind, id)(b))
  known_ = {("read", file_of(b)) for b in those if b.kind == "write" and not b.error} | {("furb", agent_of(b)) for b in those}
  return [b for b in those if (b.error or way_(b) not in known_) and not (b.kind == "ask" and b.what == b.talk.name)]
def summed(those, own=""):
  """What some calls did, as entries: by programs, files, agents and numbers, and one alone by its words."""
  if len(those) == 1: return lit_words(those[0], own)
  sorts, made_ = {}, []
  for b in those: sorts.setdefault(("Decided for you", "answer") if for_him(b) else ("You answered", "answer") if b.kind == "ask" and b.who == me.who and not b.error else sort_of(b), []).append(b)
  for (verb, thing), some in sorted(sorts.items(), key=lambda s: s[0][0] not in ("Decided for you", "You answered", "Changed", "Could not change")):  # what he has to look at stands before what was only read
    of_ = {file_of(b): b for b in some} if thing == "file" else dict(enumerate(some))
    if thing == "file" and len(of_) < 4:
      tail = lambda path, n: "/".join(path.rstrip("/").split("/")[-n:])
      names_ = [next(end_ for n in itertools.count(1) if [tail(each, n) for each in of_].count(end_ := tail(path, n)) < 2) for path in of_]  # with as many folders as tell it from the others
      words_ = [[(0, [(", " if k else f"{verb} ", "dim")]), (0, altered_in(own, of_[path], named(end_, lit=some[0].kind == "write", sign=False))), (1, lines_changed([b for b in some if b.kind == "write" and file_of(b) == path]))] for k, (path, end_) in enumerate(zip(of_, names_))]
    elif thing == "answer": words_ = [entry(verb, ", ".join(short((for_him(b) or [(told(b.value),)])[0][0], 30) for b in some), "  ", "")]
    elif thing in ("question", "agent"): words_ = [entry([(f"{verb} ", "dim"), *([(many(len(all_), "agent"), "dim")] if len(all_ := {*map(agent_of, some)}) > 1 and all(all_) else whom(map(helper, some)))])]
    elif len(of_) == 1: words_ = lit_words(some[0], own)
    else:
      did_, _, more_ = (", ".join(dict.fromkeys(b.what for b in some)) if some[0].kind == "look" else commands_of(some) if some[0].kind == "bash" else many(len(of_), thing)).partition(": ")
      first_, *others_ = did_.split(", ")
      words_ = [entry(f"{verb} {first_}", more_, ": "), *[entry(f", {each}") for each in others_]]
    made_ = and_then(made_, words_)
  return made_

def parsed(code_):
  """The statements of a program, or None for one that is not whole or repeats itself without end: to read a million letters takes longer than a step has."""
  try: return ast.parse(code_).body if len(code_) < 200_000 else None
  except (SyntaxError, ValueError): return None
@functools.lru_cache(2000)
def remarks(code_):
  """The words that an agent wrote above its lines, each with the lines up to the next words, an empty line or the end."""
  parts = [x for node in parsed(code_) or () for x in ast.walk(node)]
  ends_ = {s.lineno: s.end_lineno for s in parts if isinstance(s, ast.stmt)}
  held_ = {n for s in parts if isinstance(s, (ast.Constant, ast.JoinedStr)) for n in range(s.lineno + 1, s.end_lineno + 1)}  # within a text
  rows, made_ = code_.split("\n"), []
  for n, end_ in sorted(ends_.items()):
    k = n - 1
    while k and rows[k - 1].lstrip()[:1] == "#" and k not in held_: k -= 1
    if k == n - 1: continue
    while end_ < len(rows) and (end_ + 1 in held_ or rows[end_].strip() and rows[end_].lstrip()[:1] != "#"): end_ += 1
    made_.append((n, end_, re.split(r"(?<=[.;?!])\s|(?<=.{24}:)\s", unmarked(" ".join(r.strip().strip("#").strip() for r in rows[k:n - 1])))[0].rstrip(".:; ")))
  return made_
TITLED = re.compile(r"""\bgit\b[^\n;|]*?\bcommit\b[^\n;|]*?\s(?:-\w*m|--message)[ =]?(?:(")|')(?:[a-z]+(?:\([^)]*\))?!?: )?((?(1)[^"$\n]|[^'\n])+)""")
def purpose(those, most=60):
  """What programs were for: the title of a commit, else the words over lines that did something."""
  for b in reversed([b for a in those for b in a.shown if b.kind == "bash"]):
    for m in TITLED.finditer(b.what) if b.end is not None and not b.error and not b.exit and "commit" in b.what else ():
      if " " in m[2].strip() or not m[2].isascii(): return short(m[2][:1].upper() + m[2][1:], most)  # one word says nothing
  said = [*dict.fromkeys(words_ for a in those for n, end_, words_ in remarks(a.code) if " " in words_ and any(shown(b) and n <= b.line <= end_ for b in a.acts))]
  made_ = short(said.pop(), most) if said else ""
  while said and measured(said[-1] + made_) + 7 <= most: made_ = f"{said.pop()}, then {made_[:1].lower() if made_[1:2].islower() else made_[:1]}{made_[1:]}"
  return made_
def purposed(words_, those, room):
  """What the work was for, and in grey behind it the words of its row."""
  if not (for_ := purpose(those, max(room // 3, min(max(room * 3 // 5, room - 28), room - 5 - measured(spelled(words_[:1], 0)))))): return spelled(words_, room)
  return [(for_, "dim"), ("   ", ""), *[(said, "faint" if look_ == "dim" else look_, *on_) for said, look_, *on_ in spelled(lowers(words_), room - 3 - measured(for_))]]
OUTCOME = re.compile(r"(?i)(?!\d[\d,.]* total\Z|\d+[:-]|[\w.~-]*/)(?=[a-z0-9][^{}<>=]*$).*\b(?:\d[\d,.]* [a-z]{3,}|ok|done|pass(?:ed|es)|holds?|failed|clean|up to date|nothing|success\w*|finished|no [a-z]{3,})(?=[.,:;!)]*(?:\s|\Z))")
FAILS = re.compile(r"(?i)(?<!\b0 )(?<!\bno )(?<!/)\b(?:failed|failures?|errors?)\b(?!/|[.-]\w|[:=] ?0\b)")
def outcome(those):
  """What the last command of some work wrote last, when that is short and says how it went."""
  last = those[-1] if those and those[-1].kind == "bash" else None
  if not last or last.end is None or last.error or last.exit: return []
  runs_ = [b for b in those if b.kind == "bash"]
  all_ = unlit(str(last.value or "")[-4000:]).rstrip(); said = all_.rpartition("\n")[2].strip()
  if (tests_ := re.search(r"\bRan (\d+ tests?)\b", all_)) and said[:2] == "OK": said = f"{tests_[1]} OK"
  said = re.sub(r"\A=+ | =+\Z| in [\d.]+ ?m?s\b", "", said)  # its time stands beside it
  return [(said, "warn" if FAILS.search(said) else "dim")] if 0 < len(said) <= max(18, me.width // 3) and OUTCOME.match(said) and not re.search(r"\d:\d\d", said) else [("all ok", "dim")] * (len(runs_) > 1 and not FAILS.search(said) and all(b.exit == 0 for b in runs_))
by_itself = set()  # each small change that stands below its row with no press
def altered_below(own, those):
  """What changed in each file whose name he pressed in a closed row, as it was then."""
  by_itself.difference_update([name for name in by_itself if name.startswith(f"{own}|change ")])  # the row is drawn anew, and says below what stands there now
  files_, made_ = {}, []
  for b in those:
    if b.kind == "write" and b.end is not None and not b.error: files_.setdefault(file_of(b), []).append(b)
  for path, some in files_.items():
    if not folds.get(name := f"{own}|change {path}"): continue
    if files_.keys() - {path}: made_.append(text(*named(tailed(untemp(inside(path)), within() - 20), lit=True, sign=False), right=[*lines_changed(some), icon(" open")], cut=True, on=f"alters {name}"))  # one alone has its name right above
    made_ += box(column(*[each for b in some for each in changed_by(b)]), edge="none", left=2),
  return [box(column(*made_), edge="none", left=2)] if made_ else []
def shows_too(those, own):
  """What stands below a closed row: how far a stopped command came, what each of several agents found, or the lines of one small change."""
  asked_, (one_, *more_) = [*{agent_of(b): b for b in those if agent_of(b)}.values()], [b for b in those if b.kind == "write"] or [None]
  if those and stopped(those[-1]): return [text((last_line(those[-1]), "dim"), lead="  ", cut=True)] if last_line(those[-1]) else []
  if asked_[1:] or going(asked_):
    most = ROLLS + (len(asked_) == ROLLS + 1)  # no row says that one more is there
    return [*[row_of(b.talk.acts[b.by], b, within() - 4, "") for b in asked_[:most]], *[text(icon("more"), (f"{len(asked_[most:])} more", "faint"))] * bool(asked_[most:])]
  small_ = changed_by(one_) if one_ and not more_ and not one_.error and 0 < (one_.lines or 0) + (one_.gone or 0) <= SMALL else []
  if not small_ or one_.cut or (name := f"{own}|change {file_of(one_)}") in folds or tall(all_ := column(*small_), within()) > SMALL + 4: return []
  by_itself.add(name)
  return [box(all_, edge="none", left=2)]  # one not here whole yet shows another change
def mended(a):
  """The program that went on after this one failed, with a word for it. After a failed command only one that runs a command does."""
  red_ = lambda b: b.kind == "bash" and (wrong(b) or b.exit and checks(b))  # also a check that is green by now
  if not fault_in(a) and not any(map(red_, a.acts)): return None
  tried_ = lambda p, those=lambda b: b.kind == "bash": {ways_of(b)[1] for b in p.acts if those(b)}
  broke = tried_(a, red_)
  rest = came_after(a)
  later = [*itertools.islice((p for p in rest if is_a("reply", p) and p.end is not None and p.code and not fault_in(p)), 30)]
  same = next((p for p in later if tried_(p) & broke), None)
  asks_ = next((s.row for s in rest if isinstance(s, Said) and is_name(s.who)), 1 << 60)  # from there on it did what he asked next
  next_ = same or next((p for p in later if p.row < asks_ and (tried_(p) if broke else any(map(shown, p.acts)) or not any(map(wrong, a.acts)) and not show("empty", p))), None)  # what its own code got wrong is mended by code alone
  return (next_.key, "retried" if same else "went on") if next_ else None
def leads_on(a): return [(f"  {got[1]}", "dim", f"leads {got[0]}")] if (got := mended(a)) else []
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
  top_ = next((node for node in parsed(a.code) or () if node.lineno <= bad <= node.end_lineno), None)
  return range(top_.end_lineno + 1, a.code.count("\n") + 2) if top_ else set()

@functools.lru_cache(200)
def said_lines(code):
  """The lines of a program that say words or only wait: the page shows what comes of them, so no row needs them."""
  if (body := parsed(code)) is None: return frozenset(), False
  calls_ = lambda node: {getattr(c.func, "id", getattr(c.func, "attr", "")) for c in ast.walk(node) if isinstance(c, ast.Call)}
  says = [node for node in body if isinstance(node, ast.Expr) and calls_(node) & {"say", "answer"} and isinstance(call := getattr(node.value, "value", node.value), ast.Call) and getattr(call.func, "id", "") in ("say", "answer")]
  quiet = all(node in says or isinstance(node, (ast.Pass, ast.Expr, ast.Assign, ast.AugAssign, ast.If)) and (any(isinstance(x, ast.Await) for x in ast.walk(node)) and calls_(node) <= {"sleep", "wait", "wait_for", "gather"} or calls_(node) <= {"print", "done", "answer", "tell", "len", "str", "join", "strip", "format", "range", "dedent", "append", "unnamed", "rename"}) for node in body)
  return frozenset(n for node in says for n in range(node.lineno, node.end_lineno + 1)), quiet
@draws("empty")
def empty(below, a):
  """Whether what ended shows him nothing: it only spoke or waited, is a control of his, or a kit told the agent."""
  if a.lost: return not any(map(shown, a.acts))
  if a.kind == "run": return is_control(a)
  return not any(map(shown, a.acts)) and not a.fault and (said_lines(a.code)[1] or stopped(a)) and not wrong(a)

@draws("programs")
def ran(below, those):
  """A stretch of work with no words to him, each an Act or a Said: one row that opens to each."""
  acts_ = [a for a in those if isinstance(a, Act)]
  if len(those) == 1 or acts_ and unwritten(acts_[-1]): last = [*those, *acts_][-1]; last.times = len(acts_); return drawn(last)
  if those[-1] in acts_[-1:] and fault_in(those[-1]) and not passed(those[-1]): return column(show("programs", those[:-1]), drawn(those[-1]))  # nobody went on, so he reads why
  key_ = f"run {key_of(those)}"
  calls_ = telling([b for a in acts_ for b in a.shown])
  open_ = folds.get(key_)
  bad = next((a for a in reversed(acts_) if fault_in(a) or any(map(failing, a.shown))), None)
  if bad and (mended(bad) or ("",))[0] in {a.key for a in acts_}: bad = None  # who opens it sees both
  took = max(a.end or a.at for a in acts_) - acts_[0].at if acts_ else 0
  talked = [s for s in those if is_a("talk", s)]
  words_ = and_then(summed(calls_, key_), [entry([("Talked with ", "dim"), *whom(s.to if s.own else s.who for s in talked)])] if talked else [])
  notes_ = [s.text for s in those if is_a("note", s)]
  some_ = 1 + bool(words_)
  for each in notes_[:some_]: words_ = and_then(words_, [entry(each)])
  words_ = [*words_, *[entry(f" and {len(notes_) - some_} more")] * (len(notes_) > some_)] or [entry(f"{'Failed' if all(map(fault_in, acts_)) else 'Computed'} {len(acts_)} times")]
  right = [*([] if open_ or bad else [("  ", ""), *outcome(calls_), *(for_him(*calls_) if len(calls_) == 1 else [])]), *[(f"  {halted_by(b)}", "dim") for b in calls_[-1:] if stopped(b)], *((leads_on(bad) or [("  " + short((fault_in(bad) or ("", "failed"))[1], within() // 3), red(bad))]) if bad else []), (f"  {seconds(took)}" if took >= 1 else "", "faint"), *[icon(" open")] * bool(open_)]
  sign = "  " if open_ else icon("failed", red(bad)) if bad else icon("folded")
  head = text(*purposed(words_, acts_, within() - 6 - measured(right)), lead=sign, right=right, cut=True, on=f"open {key_}")
  return column("", box(column(head, *altered_below(key_, calls_), *([] if open_ else shows_too(calls_, key_))), edge="none", pad=2), *[box(closer(drawn(a)), edge="none", left=2) for a in those] if open_ else [])
def closer(node): return column(*node[2][1:]) if node and node[2][:1] == [text("")] else node  # rows of one list need no air between them
def in_work(name): own, _, in_ = name.removeprefix("run ").partition("|"); return own, view.talk.acts.get(own), in_
@press("open", tip=lambda name: of_work(name))
def opens_it(name):
  own, a, in_ = in_work(name)
  if in_.isdigit(): folds.setdefault(name, alone(a)); folds[f"{own}|"] = True  # open by itself while it ran, it stays so with a line opened
  holds(key_of(row_) if (row_ := on_page(own)) else own, name)
@press("alters", tip=lambda name: f"{homed(opened(path_in(name)))}   click to {'fold' if folds.get(name, name in by_itself) else 'see'} what changed in it")
def alters(name):
  if name in by_itself: folds.setdefault(name, True)
  holds(key_of(row_) if (row_ := on_page(own := in_work(name)[0])) else own, name)
def path_in(name): return name.partition("|change ")[2]
def alone(a):
  """Whether a program did one thing and ended, so that its line stands open with no press."""
  return [b.end is None for b in a.shown] == [False] and a.wrote is not None
def stands_so(who, **says):
  """Why an agent that somebody waits for does not go on, if it stands as one of these says."""
  return f"{says[does(s)]} {said_.removeprefix('waits for ')}".replace("for until", "until") if (s := session_of(who)) and does(s) in says and (said_ := doing(s)) else ""
def asked_of(those):
  if len(all_ := {*map(agent_of, those)}) > 1 and all(all_): return [(many(len(all_), "agent"), "")]
  return comma([(name_of(who).replace("@people", "you"), "", *[f"goes {who}"] * bool(session_of(who))), (stands_so(who, waits=", which waits for"), "")] for who in dict.fromkeys(b.what for b in those))
def because(a):
  """What made the model be asked for this program, and what was still open then."""
  acts_ = [b for b in a.talk.acts.values() if b.row < a.row]
  since_ = max((b.row for b in acts_ if b.kind == "reply"), default=0)
  heard = lambda sort: [s for s in a.talk.log if is_a(sort, s) and since_ < s.row < a.row]
  came = [f"{'you' if s.who == me.who else s.who} said “{short(unmarked(s.text), 40)}”" for s in heard("talk") if not s.own]
  ends_ = [b for b in acts_ if shown(b) and since_ < b.last and not ((by := a.talk.acts.get(b.by)) and b.end and by.end and b.end <= by.end)]  # what its program did not wait for
  if ends_: came.append(f"{many(len(ends_), 'call')} ended" if ends_[1:] else f"“{ends_[0].question(40)}” was answered" if ends_[0].kind == "ask" else letters(spelled(lowers(lit_words(ends_[0])), 40)) + ", which failed" * wrong(ends_[0]))
  came = came or ["the previous one printed"] * any(b.printed and b.kind in PROGRAMS and since_ <= b.row for b in acts_) or [f"{'the kit ' * (s.who in me.kits)}{s.who} told it something" for s in heard("told")]
  still_ = [worded(b, 40) for b in acts_ if shown(b) and (b.end is None or b.last > a.row)]
  return text(*[("began after ", "faint"), (some_of(came, 3), "dim")] if came else (), ("   still open: " if came else "still open: ", "faint") if still_ else "", (some_of(still_, 3), "dim"), lead="  ") if came or still_ else None
@draws("program")
def program(below, a):
  """Its lines while it runs, then one row. Many tries of a model with no word are one."""
  if a.error and not a.code:
    said_, why_ = f"{model_now((a.words or ['The model'])[0])[0]} didn't answer{f' {a.times} times' * (a.times > 1)}", plain(a.error).removeprefix("cut: ")
    return column("", box(trouble([(f"{halted_by(a)} before it wrote", "dim")], look="stopped") if stopped(a) else trouble([(said_, "dim")], show("went on", a, went) or why_, "stopped") if (went := passed(a)) else trouble(said_, why_, acts=[("another model", "view model")]), edge="none", pad=2))
  if a.end is None and a.wrote is None: return show("writes", a)
  those, bad, runs_ = telling(a.shown), fault_in(a), going(a.shown)
  if not a.code or not those and not bad and said_lines(a.code)[1]: return None
  asks_ = bool(runs_) and all(asks_me(b) or agent_of(b) for b in runs_)  # each has a card or a row, which its code only frames
  open_ = folds.get(f"{a.key}|", bool(runs_) and not asks_ and not me.parts)
  took = max([a.end or me.now, *[b.end or me.now for b in those]]) - min([a.wrote or a.at, *[b.at for b in a.shown]]) - max([b.stood for b in those], default=0)
  culprit = bad[2] if bad and bad[2] in those else None
  odd = [b for b in those if failing(b) and b is not culprit]
  failed, stops_ = bad or odd and not runs_, bool(those) and stopped(those[-1])
  if runs_:
    each_second()
    asks_ = [b for b in runs_ if b.kind == "ask"]
    commands_, done = [b for b in runs_ if b.kind != "ask"], len(those) - len(going(those))
    what = [*([("Paused", "warn")] if is_held(a.name) else shine("Running" if commands_ else "Waiting")), *([(f" {many(len(commands_), 'command') if open_ else letters(spelled(summed(commands_), 66)).partition(' ')[2]}", "")] if commands_ else [(" for ", ""), *asked_of(asks_)]), (f", {done} done before" * bool(done), "dim"), *([(", asking ", ""), *asked_of(asks_)] if asks_ and commands_ else [])]
  elif odd and not bad and those[1:]: what = and_then(lit_words(odd[-1]), summed([b for b in those if b is not odd[-1]], a.key))
  else: what = [*summed(those, a.key), *([entry(", failed" if those else f"Failed at line {bad[0]}")] if bad and getattr(culprit, "kind", "") != "write" else [])] or [entry(short(plain(a.error), 90) if a.error else "Printed " + short(a.printed.strip().split("\n")[-1], 90) if a.printed.strip() else "Computed")]
  if culprit and len(those) == 1: bad = None  # the row of the call says it
  result = [] if open_ or asks_ else (halted_by(those[-1]), "dim") if stops_ else gave(those[0], me.width // 3) if len(those) == 1 and not bad else (", ".join(dict.fromkeys(f"exit {b.exit}" for b in odd)), red(a)) if odd else [] if runs_ or bad else outcome(those)
  if those and those[0].kind == "write" and not (those[1:] or bad) and measured(pieces(result)) + measured(basename(those[0].what)) > within() - 18: result = []  # the name goes before its lines
  right = [("  ", ""), *pieces(result), *leads_on(a) * (not runs_), (f"  {seconds(int(took) if runs_ else took)}" * (took >= 1 and not (runs_ and open_)), "dim" + (glowing(commands_) if runs_ else "")), *controls(a.name, runs_) * bool(runs_), *[icon(" open")] * bool(open_)]
  sign = icon("paused") if runs_ and is_held(a.name) else icon("failed", red(a)) if failed else icon("stopped") if stops_ else "  " if open_ else icon("folded")
  if failed and not runs_ and not open_ and not stops_ and red(a) == "bad" and (why_ := f"{worded(culprit, me.width // 2)}: {bad[1]}" if culprit and bad else bad[1] if bad else because_of(culprit or odd[-1])):  # it waits for him, with why below
    return column("", box(trouble(purpose([a], within()) or spelled(summed(those) or what, within() - 9), short(re.sub(r"\Aexit \d+: ", "", why_), 600), acts=[("open", f"open {a.key}|")], right=seconds(took) * (took >= 1), on=f"open {a.key}|"), edge="none", pad=2))
  if not runs_: what = purposed(what, [a], within() - 6 - measured(right))
  if not open_ and bad and not runs_: what = [*what, ("  " + short(bad[1], 200), "faint")]  # a later one mended it
  head = text(*what, lead=sign, right=right, cut=True, on=f"open {a.key}|")
  if not open_: return column("", box(column(head, *altered_below(a.key, those), *([text((bad[1], red(a)), lead="  ", most=6)] if bad and runs_ else shows_too(those, a.key))), edge="none", pad=2))
  return column("", plate(column(head, *altered_below(a.key, those), because(a) if (his := folds.get(f"{a.key}|")) else None, *lines_of(a, a.shown, runs_, bad, his or not runs_))))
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
  """A pause holds the program and each command of it that runs."""
  if me.may != "command": return []
  if is_ending(name): return ENDS
  way, those = steered(name, runs_)
  return [("  ", ""), (way, "faint", f"{way} {those}"), *stopping(f"stop {name}", ends_with(name)) * (not me.parts or name[:5] != "reply")]  # an app has that stop where he writes
def thing_of(b, n=24):
  return ("the question" if is_name(helper(b)) else name_of(helper(b))) if b.kind == "ask" else short(worded(b, n).partition(" ")[2], n)
def under_it(name=""):
  """What a stop of this ends: what it began, and what that began, or all that runs."""
  those = [name]
  for r in knows("runs", ()): those += [r["name"]] * (not name or r["by"] in those)
  return those
def ends_with(name):
  return some_of([thing_of(b) for b in map(view.talk.acts.get, under_it(name)) if b and b.kind not in PROGRAMS], 2) or "the program"
def for_each(verb, names): return "; ".join(f"{verb}({name!r})" for name in names)
press("stop", tip="click twice to stop it", acts=True)(lambda name: run("stop({name})", name=name) if is_sure(f"stop {name}") else None)
press("pause", tip="click to pause it", acts=True)(lambda names: run(for_each("pause", names.split())))
press("resume", tip="click to resume it", acts=True)(lambda names: run(for_each("resume", filter(is_held, names.split()))))

def lines_of(a, those, runs_, bad, whole, writes_=""):
  """A program by its lines: at the right what came of each call, below it what he opened or runs. writes_: the part that is written."""
  code_ = writes_ or whole_code(a)
  rows, made_, skips = by_line([*code.__wrapped__(writes_[:20000], "py"), [writes_[20000:], ""]] if writes_ else python(code_ if whole else OPTIONS.sub("", code_))), [], wasted(a)
  at = collections.defaultdict(list)
  for b in those: at[min(b.line or len(rows), len(rows))].append(b)
  for t in unsaid(a) if a.end is None and not writes_ else ():  # its words stand below it
    if will_say(a, t): lo, hi = code_.count("\n", 0, t[0]), code_.count("\n", 0, t[1]) + 1; rows[lo:hi] = [None] * (hi - lo)
  said, _ = said_lines(code_)
  last_ = max((b.line or len(rows) for b in runs_), default=len(rows) * bool(writes_))
  if not whole: rows = [None if n in said and n < last_ and n not in at else r for n, r in enumerate(rows, 1)]  # the page has these words
  quiet_ = {n for n in said if n not in at and n - 1 in said}
  words_ = {n for start_, end_, *_ in texts_of(code_) for lo, hi in [(code_[:start_].count("\n") + 1, code_[:end_].rstrip().count("\n") + 1)] if hi - lo > 4 and not folds.get(f"{a.key}|words") for n in range(lo + 1, hi)}  # the page has them as words
  shows_ = [n for n in range(1, len(rows) + 1) if letters(rows[n - 1] or []).strip() and n not in words_ and (whole or n not in quiet_)]
  if not whole and len(shows_) > ROLLS:  # those around the last one that runs
    here_ = max((k for k, n in enumerate(shows_) if n <= last_), default=0)
    lo = max(0, min(here_ - ROLLS + 2, len(shows_) - ROLLS))
    shows_ = shows_[lo:lo + ROLLS]
  wide, before = within() - 12, 0
  gap = lambda n, of="": made_.append(text((f"… {many(n, 'line')}{of and ' of ' + of}", "faint"), lead=("     ", "aside"), on=f"open {a.key}|{of}"))
  for n in shows_:
    if n > before + 1 and not whole and any(rows[before:n - 1]): gap(n - before - 1)
    if n - 1 in words_: gap(n - before - 1, "words")
    before, some = n, at[n]
    each = ((busy := [b for b in going(some) if b.lasted >= 0.3 or again(0.3)]) or some or [None])[-1]  # what ends at once lights nothing
    name = f"{a.key}|{n}"
    opened = folds.get(name, alone(a))
    sign = going_of(busy) if busy else ("✗", "bad") if bad and bad[0] == n or any(map(wrong, some)) else (f"{n:>3}"[-3:], "faint")
    gives = (f"{len(busy)} running", "dim") if len(busy) > 1 else (f"{len(some)} done", "dim") if some[1:] and not busy else gave(each, wide // 3) if some and not (each.kind == "bash" and (busy or opened and not (each.exit or each.fails))) else ("", "")
    expects = usual(each) if len(busy) == 1 else ""
    own, *under = show("line", a, n, rows[n - 1]) or [rows[n - 1]]
    one_ = (runs_ or a.end is None) and len(some) == 1 and each.lasted >= 1  # what runs is read whole, and keeps its rows as it ends
    made_.append(text(*[[s, "faint"] for s, *_ in own] if n in skips else own, lead=[(f"{sign[0]:>3}  ", f"{sign[1]} aside")], role="code", cut=not (one_ or whole and opened), most=4 * (one_ and not opened),
      right=spaced(gives, (f"  {expects}" * bool(expects), "faint"), *lasting(a, some)) if some else None, fill="live" if busy else "", on=f"open {name}" if some else ""))
    if bad and bad[0] == n and not any(b.fails for b in some): made_.append(came_of(text((bad[1], "bad"), most=6)))
    if len(some) > 1 and (busy or opened): made_ += [row_of(a, b, wide) for b in some if whole or b.end is None or agent_of(b)]
    elif some and opened: made_.append(came_of(detail(each)))
    elif busy: made_ += lately(each)
    made_ += under
  if before < len(rows) and not whole and any(rows[before:]): gap(len(rows) - before)
  return made_
def lately(b):
  """The last three rows of a command that runs, none where it ends at once or right behind its first word, or the page jumps."""
  if (early_ := max(0.12 - b.lasted, b.heard + 0.25 - me.now)) > 0: again(early_); return []
  rows = [r for r in rows_of(b.out[-3000:]) if plain(r).strip()][-3:] if b.kind == "bash" and b.end is None else []
  return [came_of(column(*[text(*r, role="code", cut=True) for r in in_inks(rows, "dim")]))] * bool(rows)
def came_of(it, lead="  └  ", w=5): return box(it, edge="quote", grow=True) if me.parts else row(text((lead, "faint aside"), w=w), box(it, edge="none", grow=True))
def not_going(b): return stands_so(agent_of(b), asks="asks", halted="is stuck:", paused="is")
def glowing(those):
  """Only one alone glows, and nothing that asks him or is held."""
  return " glow" * (len(those) == 1 and going_of(those)[0] == spin() and not not_going(those[0]))
def going(those): return [b for b in those if b.end is None]
def lasting(a, those):
  """How long these calls of a program took, and the press that ends the one that runs while others do too."""
  going_, time_ = going(those), max(b.lasted for b in those)
  ends_ = [] if len(going_) != 1 or me.may != "command" or len(going(a.acts)) < 2 or is_ending(a.name) else ENDS if is_ending(going_[0].name) else stopping(f"stop {going_[0].name}", thing_of(going_[0]), "")
  return [*ends_, (f"  {seconds(int(time_) if going_ else time_)}" if time_ >= 1 else "", "accent" + glowing(going_) if going_ else "dim")]
def row_of(a, b, wide, lead="  └ "):
  """An agent stands there by its name, with its work, then what it found."""
  name, who = f"{a.key}|{b.name}", agent_of(b)
  sign, ink = going_of([b]) if b.end is None else (icon("failed" if wrong(b) else "stopped" if stopped(b) else "done")[0][0], red(b) if wrong(b) else "dim") if who else (" ", "")
  lead_, time_, how = [(lead, "faint aside"), (f"{sign} ", f"{ink} aside")], lasting(a, [b]), {"cut": True, "on": f"open {name}"}
  if who:
    most = min(max(measured(name_of(agent_of(each))) for each in a.shown if agent_of(each)), wide * 2 // 5)
    head = row(text((short(name_of(who), most), "keyword" + glowing(going([b])), f"goes {who}"), lead=lead_, cut=True, w=len(lead) + 4 + most), text((not_going(b) or b.question(wide), "dim") if b.end is None else gave(b, wide), right=time_, grow=True, **how), **how)
  else: head = text(*python(f"{b.kind}({short(str(b.words[0] if b.kind != 'ask' else b.words[2]), 200)!r})"), lead=[("  ", ""), (f"  {sign}  ", f"{ink} aside")] if me.parts else lead_, right=spaced(gave(b, wide // 3), *time_), role="code", **how)
  return column(head, came_of(detail(b), "", len(lead) + 3)) if folds.get(name) else head
def usual(b):
  """How long the same command took before, once it takes longer, and how long it may take."""
  took = b.runs.get("usual")
  if not took or b.lasted < max(5, 2 * took): return ""
  return f"usually {seconds(took)}" + (f", may take {seconds(b.runs['limit'])}".replace(" 00s", "") if b.runs.get("limit") else "")

OPENS = re.compile(r"""(?m)^[ \t]*(?:(?:await )?(?P<say>say\()|(?P<name>[A-Za-z_]\w*)\s*\+?=)\s*(?:text=)?[\s(\[]*(?:(?P<join>["'](?:\\n)+["'])\.join\()?[\s(\[]*(?=[rfRF]{0,2}["'])""")
HOLE = r"(?:\{\{|\{(?:[^{}]|\{[^{}]*\})*+\})"  # in an f-string, where it can have the same quotes
LITERAL = re.compile(r"""(?s)([rR]?(?P<f>[fF])?[rR]?)(?P<ends>\"{3}|'{3}|\"|')(?P<in>(?:\\.|(?(f)""" + HOLE + r"""|(?!))|(?!(?P=ends)).)*+)(?P<over>(?P=ends))?""")
LETTERS = {"n": "\n", "t": "  ", "\n": ""}
SAYS = re.compile(r"(?m)(?P<top>^(?:await )?)?\b(?P<say>say\()")
AGENT = re.compile(r""",\s*(?!(?:to\s*=\s*)?["']@|about\s*=)\S""")
@functools.lru_cache(20)
def bare(code_):
  """A program with a blank for each letter of its texts and remarks, but for the code within the braces of a text."""
  blank = lambda m: re.sub(f"({HOLE})" + r"|\{|[^\n{]+" if m["f"] else r"[^\n]+", lambda x: "{" + bare(x[0][1:-1]) + "}" if x.lastindex and x[0][2:] else " " * len(x[0]), m[0])  # by the run, since one program can hold a million letters
  return re.sub(LITERAL.pattern + r"|#[^\n]*", blank, code_)
def call_at(bare_, at):
  """The commas between the words of a call that opens before this place, and where it ends, or None while it has not."""
  deep_, commas = 0, []
  for m in re.compile(r"[()\[\]{},]").finditer(bare_, at):
    deep_ += (m[0] in "([{") - (m[0] in ")]}")
    if deep_ < 0: return commas, m.start()
    if m[0] == "," and not deep_: commas += m.start(),
  return commas, None
def is_prose(said):
  """Whether a text of a program is for people: words in rows, with few signs of a language."""
  full = [r for r in said.split("\n") if r.strip()]
  return bool(full) and len(re.findall(r"[=(){};<>$|\\]", said)) < len(said) / 40 and len(said.split()) >= 3.5 * len(full)
@functools.lru_cache(20)
def texts_of(code_):
  """What he can read of a program as it comes: begin, end, words, whether people hear them ("yet": no say() holds it, "if": under a condition), the end of its say()."""
  made_, at, bare_ = [], 0, bare(code_)
  while m := OPENS.search(code_, at):
    at, said, each, long_, listed = m.end(), "", None, False, "[" in m[0] or m["join"]
    if not bare_[m.start():at].strip(): continue  # it stands in a text
    while each := LITERAL.match(code_, at):
      part_ = each["in"] if "r" in each[1].lower() else re.sub(r"(?s)\\(.)", lambda e: LETTERS.get(e[1], e[1]), each["in"])
      if each["f"]: part_ = re.sub(HOLE + r"|\}\}|\{[^{}]*", lambda e: e[0][0] if e[0] in ("{{", "}}") else "…", part_)
      said += ("\n" if listed and said else "") + part_
      at, long_ = each.end(), each["ends"][1:] or said.count("\n") > 1 or len(said) > 160
      if not each["over"]: break
      if "(" in m[0]: at = re.compile(rf"[ \t\n]*(?:#[^\n]*\n[ \t\n]*)*[+{',' * bool(listed)}]?[ \t\n]*").match(code_, at).end()
    open_, short_, call = each and not each["over"], len(said) < 60, m
    if m["name"]:
      if not long_ or listed or sum(map(bare_[:m.start()].count, '([{')) > sum(map(bare_[:m.start()].count, ')]}')) or (at < len(code_) if short_ else not is_prose(said)): continue
      call = next((c for c in SAYS.finditer(bare_, at) if re.search(rf"(?<!\blen\()\b{m['name']}\b", bare_[c.end():call_at(bare_, c.end())[1]])), None)
    commas, ends_ = call_at(bare_, call.end("say")) if call else ((), None)
    people = None if open_ or not ends_ else not any(AGENT.match(code_, n, ends_) for n in commas)
    made_.append((m.start(), at, re.sub(r"\S+\Z", "", said) if open_ else said, people if call or not short_ else False, "" if call and (call.re is OPENS or call["top"] is not None) else "if" if call else "yet", ends_ or len(code_)))
  return made_
def awaits(a, t, line=1): return "await" in "\n".join(bare(a.code)[:t[5]].split("\n")[line - 1:])  # before these words are said and from this line
def is_late(a, t):
  """Whether these words stand below their program: behind work, or under a name that a later say() can give. What is written after them then moves neither."""
  return t[4] == "yet" or awaits(a, t) or not OPENS.match(a.code, t[0])["say"] and not SAID.match(spoken(a.code[:a.code.rfind("\n", t[1], bare(a.code).rfind("say(", t[1], t[5])) + 1 or t[0]])[0])
@functools.lru_cache(20)
def spoken(code_):
  """A program as it comes, without what only says words, whose lines are empty, and these texts."""
  texts_ = texts_of(code_)
  for start_, end_, *_ in reversed(texts_):
    end_ = (code_ + "\n").index("\n", end_)
    code_ = code_[:start_] + "\n" * code_[start_:end_].count("\n") + code_[end_:]
  code_ = re.sub(r"(?m)^[ \t]*(?:sa?|say(?:\([^\n)]*)?)\Z", "", code_)
  return SAID.sub("", code_), texts_
SAID = re.compile(r"\A(?:\s|#.*)*+\Z")  # nothing but remarks is no code yet, or a card would flash before an answer
def key_in(a, t): return a.talk.kept.get(key_ := f"{a.name}~{t[0]}", key_)
def for_people(a, t):
  """Whether people read these words. Until the `to` of a call has come they show only where a person was the last to speak."""
  if a.asked is None: a.asked = next((is_name(s.who) for s in a.talk.log[::-1] if s.row < a.row and is_a("talk", s) and (is_name(s.who) or is_step(s))), None)  # none when that row has not come yet
  return a.asked is not False if t[3] is None else t[3]
def unsaid(a): return [t for t in texts_of(a.code) if for_people(a, t) and key_in(a, t) not in a.said]
@draws("key")
def _(below, a, said):
  """The key of these words while written, and whether they wait for work: the text that begins so, or the next of unknown beginning."""
  got = [(re.split("…", t[2])[0].strip()[:60], t[5], key_in(a, t), is_late(a, t)) for t in texts_of(a.code) if key_in(a, t) not in a.said]
  one = next((one for one in sorted(got, key=lambda one: not one[0]) if one[0] in said), None)
  if one: a.said += [each[2] for each in got if each[1] == one[1] < len(a.code) and each[0] in said]; return one[2:]  # say() can hold more
def will_say(a, t):
  """Whether a program in writing says this text once what runs before it ended: a line of its own does, and none under a condition."""
  return a.code[t[0]] not in " \t" and not t[4]
@draws("over")
def _(below, a):
  """Whether a program has nothing behind the last words that it said."""
  code_, texts_ = spoken(a.code)
  return bool(texts_) and key_in(a, texts_[-1]) in a.said and ("\n" + code_).rstrip().count("\n") <= a.code.count("\n", 0, texts_[-1][0])
def never_sure(a, t): return a.end is None and {"", a.name} & {*held_of(a.talk.state)} or any((b.end is None or b.halted) and b.line and awaits(a, t, b.line) for b in a.acts)  # its words can change or never come. A paused one says nothing
def stands_half(a, t): return bool(a.talk.half) and a.talk.half.text.startswith(t[2].rstrip())
@draws("again")
def again_(below, a, more):
  """The key of the text in this answer that says what was cut before, and so many letters more."""
  half_ = a.talk.half.text
  return next((key_in(a, t) for t in unsaid(a) if t[2].startswith(half_) and len(t[2].rstrip()) >= len(half_) + more), "")
@draws("lost")
def lost(below, a, under):
  """What an answer had said when it was cut, as no say() brings it any more, with why below where no row says that."""
  texts_ = [t for t in unsaid(a) if t[2].strip() and not never_sure(a, t)]
  a.lost = a.lost or bool(texts_)
  made_ = [Said(a.talk, a.last, a.at, a.talk.name, t[2].rstrip(), by=a.name, own=True, quiet=t[4], key=key_in(a, t), late=is_late(a, t), lost=True) for t in texts_ if not stands_half(a, t)]
  if made_ and not under: w = halted_by(a) if a.halted else plain(a.error).removeprefix("cut: "); made_[-1].why = w[:1].upper() + w[1:]
  return made_
@draws("spread")
def spread(below, a):
  """The rows of a program that runs. Each text for a person has one, and keeps it in the log."""
  if a.end is not None: return [a]
  code_, _ = spoken(a.code)
  above_, below_, stood = [], [], False
  folded_, a.folded = a.folded, []
  for t in unsaid(a):
    if not t[2].strip() or not will_say(a, t) and (a.wrote is not None or never_sure(a, t) and t[4] != "yet"): continue
    if stands_half(a, t): stood = True; continue
    waits_, said_, key_ = never_sure(a, t), t[2], key_in(a, t)
    if waits_ and (b := awaited(a.talk)) and me.now - b.at < 0.5:  # what runs can be over in a moment
      again(0.5)
      if key_ not in me.laid: continue
      waits_ = key_ in folded_
    if waits_: a.folded += key_,
    if waits_ and "…" in said_ and not (said_ := re.match(r"(?s)(?:.*(?:(?<!\d)[.!?](?=\s)|\n))?", said_.partition("…")[0])[0].rstrip()): continue  # no sentence without its end
    late_ = is_late(a, t)
    (below_ if late_ else above_).append(Said(a.talk, a.row, a.at, a.talk.name, said_, by=a.name, own=True, writes=True, quiet=waits_ and "waits" or t[4], key=key_, late=late_))
  return [*above_, *[a] * bool(a.wrote is not None or code_.strip() or not (stood or above_ + below_)), *below_]
def reasons(why):
  """Why no reply comes, as pieces, in which each command that he can give is a press."""
  said = lambda to: "another model" if to == "/model" else to if not me.parts else (show("way", f"orders {to}") or [to])[0]
  return [(said(part_), "accent", f"orders {part_}") if n % 2 else (part_, "dim") for n, part_ in enumerate(re.split(r"(?<![^\s])(/[a-z_]+(?: [\w.-]*[\w-])*)(?=[.,;:]?(?:\s|$))", why)) if part_]
def at_or_in(until): return f"at {clock(until)}" if until - me.now >= 60 else f"in {seconds(max(1, int(until - me.now)))}"
def held_up(a, stuck):
  """Why no reply comes. Where furb goes on itself it says so and when, and a press opens the rest."""
  until, open_ = stuck.get("until"), folds.get(name := f"{a.key}|why")
  why_, stops_ = short(stuck["why"], 600), stopping(f"stop {a.name}", ends_with(a.name)) * (not me.parts)
  tries_ = show("tries again", stuck) or []
  if not until: return text(("Waiting for you", "warn"), *[(": ", "warn"), *reasons(why_), *tries_] * (not stops_here()), lead="  ", right=stops_, most=6)
  more_ = "\nThe answer above broke off. The next try writes it again." * bool(a.talk.half) + f"\nNothing is lost. {why_}" * bool(open_)
  return trouble((short(re.split(r" until |[.;] | \(", why_)[0], 120), "warn"), f"furb tries again by itself {at_or_in(until)}{more_}", right=stops_, acts=[each[::2] for each in [*reasons(why_) * (not open_), *tries_] if each[2:]], lead=icon("open" if open_ else "folded"), most=10, on=f"open {name}")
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
  stuck, open_ = a.runs.get("stuck"), folds.get(f"{a.key}|")
  code_, texts_ = spoken(a.code)
  shut_ = me.parts and not open_ and code_.strip()  # an app says in one row what goes on
  if stuck: head = held_up(a, stuck)
  else: head = text(*[("Paused", "warn")] if is_held(a.name) else shine("Writing code" if code_.strip() else "Writing" if a.code.strip() else "Thinking"), lead=icon("folded") if shut_ else "  ", right=[(f"  {seconds(int(a.lasted))}", "dim" + " glow" * (not is_held(a.name))), *controls(a.name), *[icon(" open")] * bool(open_)] if a.lasted >= 1 else None, cut=True, on=f"open {a.key}|" if open_ or shut_ else "")
  if code_.strip() and not shut_: return column("", plate(column(head, *lines_of(a, a.shown, [], None, open_, code_))))
  if shut_ or not (a.acts or texts_) or a.lasted >= 1 or not all(for_people(a, t) for t in texts_): return column("", box(head, **BARE))

@still
def first_said():
  """The row of the message or program that opened the talk, also behind a /clear. What a person did before it he read over the input of the first page."""
  c = hides(); since = c.row if c else 0
  if not (view.talk.whole or c): return 0
  said = next((s.row for s in view.talk.log if is_a("talk", s) and s.by[:3] != "run" and s.row > since), END)
  return min((a.row for a in view.talk.acts.values() if since < a.row < said and is_a("run", a) and is_name(a.who) and not only_sets(a)), default=said)  # acts of older pages come last
@draws("quiet")
def quiet_(below, a):
  """Whether it is a command of a person that only sets something: it went well, or began just now, and gives nothing to read, or he read it on the first page."""
  if not is_a("run", a) or not is_name(a.who): return False
  read_ = a.end is not None and a.row < first_said() and only_sets(a)
  return (read_ or typed_as(a.code, a.did)[:1] == "/" and not to_read(a)) and not (a.fault or a.halted) and (a.end is not None or a.lasted < 0.3)
def to_read(a): return bool(a.printed.strip() or any(b.kind == "ask" for b in a.acts))
@draws("sets")
def _(below, those):
  """Such commands in a row: one line with the last value of each that sets one, the newest first, since a narrow window cuts the end. It opens to all as he typed them."""
  takes = {f"/{c['name']}": len(c.get("words", [])) for c in commands()}
  key_, last, mine = f"run {those[0].key}", {}, those[0].who == me.who
  if those[-1].end is None: again(0.3)
  row_ = lambda said, at, **how: text(*[(f"{those[0].who}  ", "bold")] * (not mine), (said, "dim"), right=[("  ", ""), (clock(at), "faint"), *how.pop("more", [])], cut=True, **how, **INSET)
  for a in those:
    line = typed_as(a.code, a.did); first, *more = line.split(); keyed = len(more) > 1 and takes.get(first, 2) > 1
    name = (first, *more[:keyed]) if first[0] == "/" and (keyed or verb_of(a.code)[:3] == "me.") else line; last.pop(name, None); last[name] = line
  opens_ = bool(those[1:]) or to_read(those[0])
  if not opens_ or not folds.get(key_): return column("", row_("   ".join([*last.values()][::-1]), those[-1].at, lead=icon("folded") if opens_ else "  ", on=f"open {key_}" * opens_))
  return column("", *[column(row_(typed_as(a.code, a.did), a.at, lead="  ", on=f"open {key_}", more=[icon(" open")] * (not n)), *gave_him(a)) for n, a in enumerate(those)])
def gave_him(a):
  """What a program of a person printed, below what it asked him and what still runs."""
  said, more_ = beyond(re.sub(r"(\A|\n)stopped at line .*\Z" * stopped(a), "", plain(a.printed).strip()), a.key)
  return [*[row_of(a, b, within() - 12) for b in going_in(a)], *["", box(column(markdown(said) if a.end is not None else text(said, role="code"), more_), **BARE)] * bool(said)]
def going_in(a): return [b for b in a.shown if (b.end is None and a.lasted >= 0.3 or b.kind == "ask" and is_name(helper(b)))]  # his answer stays there

@draws("command")
def _(below, a):
  if a.who == "furb": return column("", text((short(a.printed, 400), "dim"), lead=icon("came"), **INSET)) if a.printed.strip() else None  # where a copy begins
  line, mine, bad = typed_as(a.code, a.did), a.who == me.who, fault_in(a)
  body = [text((line, "bold" if line[:1] == "/" else "dim"))] if line[:1] == "/" or a.did else [text(*(row_ or [""]), role="code") for row_ in by_line(python(line))]
  right = [(f"{halted_by(a)}  " * stopped(a), "dim"), (clock(a.at), "faint")] if a.end is not None else [*shine("Running"), (f" {seconds(int(a.lasted))}" if a.lasted >= 1 else "", "faint glow"), *controls(a.name, going_in(a))] if a.lasted >= 0.3 and not each_second() else again(0.3) or None
  head, edge = text((a.who or a.talk.name, "bold"), right=right, cut=True) if not mine else None, edged("you" if mine else "dim")
  if not head: (edge if me.parts else body[0][1])["right"] = pieces(right or [])
  if bad: body += ["", trouble(*whys(bad[1]), acts=[("send again", f"orders {line}")] * (line[:1] == "/") + [("edit", f"writes {'/run ' * (line[:1] != '/')}{line}")])] * (mine or not a.did)
  return column("", plate(column(head, *body), "fill", **edge), *gave_him(a)[:len(going_in(a)) if bad else None])

def adds(said): one("Input").type("type", said)
def copies(said, what="it"): return (f"copy {what}", lambda: copy(said() if callable(said) else said))
def opens_as(it, its, as_): return [("open it", lambda: do("open", it)), copies(it, its), ("add it to my message", lambda: adds(as_ + " "))]
def of_file(path): return opens_as(path, "its path", f'@"{path}"' if " " in path else "@" + path)
@menu("file")
def _(path): return [(tailed(inside(path), 40), None), *of_file(inside(path))]
@menu("link")
def _(u): return [(cut_off(u, (me.height - 9) * 24), None), *opens_as(u, "its address", u)]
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
  if name[:4] == "run " or not b: return [(purpose([a], 40) or f"Program of {clock(a.at)}", None), fold_, copies(whole_code(a) and (lambda: whole_code(a)), "its code"), *[copies(plain(a.printed).strip(), "its output")] * bool(a.printed.strip()), *of_running(a.name, runs_)]
  title, all_ = (short(worded(b, 40), 40), None), lambda: whole_of(b, "value")
  all_()  # here by the time he copies it
  holds_ = of_running(b.name if in_ else a.name, runs_)
  if b.kind in ("read", "write"): (_, opens_), *rest_ = of_file(inside(b.what)); return [title, fold_, ("open the file", opens_), *rest_, *holds_]
  if b.kind == "bash": return [title, fold_, copies(b.what, "the command"), *[copies(lambda: plain(all_() or b.out), "its output")] * bool(b.value or b.out), *holds_]
  return [title, fold_, *[(f"go to {name_of(helper(b))}", lambda: presses(f"goes {helper(b)}"))] * bool(b.kind == "ask" and session_of(helper(b))), *[copies(lambda: told(all_()), "the answer")] * (b.kind == "ask" and b.end is not None), *holds_]
@menu("alters")
def _(name):
  (_, opens_), *rest_ = of_file(inside(path_in(name)))
  return [(tailed(inside(path_in(name)), 40), None), ("fold its change" if folds.get(name, name in by_itself) else "see its change", lambda: alters(name)), ("open the file", opens_), *rest_]
@menu("stop")
def _(name):
  a = view.talk.acts.get(name)
  return [(short(worded(a, 40) if a.kind not in PROGRAMS else "What runs now", 40), None), *of_running(name, [a])] if a else []
