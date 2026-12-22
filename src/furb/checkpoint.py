"""The checkpoint of a life, which stands outside the engine: gathered gives the data of a checkpoint at the tip of a
life, and seed gives the entries that a later life boots on from that data, so the build that opens a checkpoint, and
not the one that wrote it, says how its own engine makes each chain again.

This interpreter imports it, and the sandbox of the crate loads it in a module of its own, as it loads the Kernel. Each
call is given the names of its engine, which it reads at each call and never holds, since boot binds the bus into the
engine. No model reads it, so it costs no token of the system prompt, and its contract, checkpoint.pyi, holds its types,
as the contract of the engine holds those of the engine.
"""

import re
from collections import Counter


def seed(names, data):
  root, operator = names["ROOT"], names["OPERATOR"]
  entries, numbers = [], Counter()

  def put(sort, called, *words):
    last = int(called[len(sort) :])
    entries.extend(((sort, f"{sort}{n}", root, ""),) for n in range(numbers[sort] + 1, last))
    numbers[sort] = max(numbers[sort], last - 1) + bool(words)
    words and entries.append(((sort, called, *words),))

  # The journal makes an act again only on a chain or an act that it knows when the entry comes, and each act with a
  # value comes before each open prompt. home gives each act that it makes again the chain that the act is on, a
  # chain being on itself and a chain that jumped on the chain that it went on as, and the facts of each other act, as
  # one with a value on an open prompt, stay in the prefix.
  jumped = data.get("jumped", [])
  went = {c["id"]: c["to"] for c in jumped}
  home = {c["id"]: c["id"] for c in data["chains"]}
  kinds = {c["id"]: "chain" for c in data["chains"]}
  for i in went:
    j = i
    while j in went:
      j = went[j]
    j in kinds and home.update({i: j})
  for x in sorted(data["acts"], key=lambda a: "value" not in a):
    if x["on"] in home:
      home[x["id"]], kinds[x["id"]] = home[x["on"]], x["kind"]
  asking = {home.get(a["id"]) for a in data["acts"] if "value" not in a or a.get("left")}
  # A build before the word left names none. Each prompt that asks for the rest of a cut word takes the next number.
  rest = [a for a in data["acts"] if a.get("left") and a["id"] in home]
  left = {f"prompt{data['taken']['prompt'] + n}": a for n, a in enumerate(rest, 1)}
  # The maker of each chain and each act that the data names stands in the fact carried of the chain that the act is
  # on, or of the first chain, since the seed makes each again as the operator or the journal.
  made = {c["id"]: {} for c in data["chains"]}
  for x in [*data["chains"], *data["acts"]]:
    "by" in x and made[home.get(x["id"], data["chains"][0]["id"])].update({x["id"]: x["by"]})
  for one, x in left.items():
    made[home[x["id"]]][one] = x["left"][0]
  # Each chain is made before any chain holds its prefix, so a chain with a source takes no turn of its source again.
  # A chain that jumped is made too, in the order of the numbers, and goes on as the chain that it jumped to.
  # A chain whose source the data does not make again, as a fork whose source a fault ended, is made with no source,
  # since the journal makes a chain only on a source that it knows: its turns hold what it read of that source.
  born = sorted([*data["chains"], *jumped], key=lambda c: int(c["id"][len("chain") :]))
  for c in born:
    put(
      "chain", c["id"], operator, c["on"], c["label"], c["source"] if any(c["source"] == d["id"] for d in born) else ""
    )
  entries += [(("jumped", c["id"], "journal", c["to"]),) for c in jumped]
  for c in data["chains"]:
    i = c["id"]
    definitions = [d] if isinstance(d := c["definitions"], str) else d
    kept = [
      t for t in c["turns"] if t[1] not in kinds or home[t[1]] != i or t[0] not in ("started", "done", kinds[t[1]])
    ]
    lost = [*c["lost"], *c["values"]]
    extended = [c["extensions"]] if "extensions" in c else []
    rests = [a["id"] for a in data["acts"] if a.get("rests") and home.get(a["id"]) == i]
    carried = ("carried", i, "journal", c["turns"], c["values"], definitions, made[i], lost, c["cut"], *extended, rests)
    entries += [(carried,), (("prefix", i, "journal", kept),)]
    (c["paused"] or i in asking) and entries.append((("pause", i, operator),))
  for x in data["acts"]:
    "value" in x and (
      put(x["kind"], i := x["id"], "journal", x["on"], *x.get("words", ())),
      entries.extend([(("started", i, "journal"),), (("done", i, "journal", x["value"]),)]),
    )
  for x in data["acts"]:
    "value" in x or (
      put("prompt", x["id"], operator, x["on"], x["shape"], x["message"], x["to"]),
      x["held"] and entries.append((("started", x["id"], x["held"]),)),
    )
  for kind, most in data["taken"].items():
    put(kind, f"{kind}{most + 1}")
  for one, x in left.items():
    runs = ", ".join(x["left"])
    note = (
      f"The life that ran {runs} ended before {runs} did, after this prompt closed: go on with what {runs} had left."
    )
    # A prompt on a thread asks the model that the thread asks, so a note that names another drifts from the act.
    put("prompt", one, operator, x["id"], "None", note, "".join(x["words"][2:]))
  # Each life word plays in a rung that the rung of the birth makes before it awaits any, so a life word that never
  # ends, or that a crash cut, holds no life word after it.
  # The numbers of these rungs are taken before the first plays, since its word makes rungs of its own at once, and a
  # rung of a later chain whose number one of them took would never play.
  lives, last = [c for c in data["chains"] if c.get("lives")], numbers["rung"]
  put("rung", f"rung{last + len(lives) + 1}")
  for n, c in enumerate(lives, last + 1):
    word = (
      f"if not get(acting())[5]:\n for __part in [rung(__part) for __part in {c['lives']!r}]:\n"
      "  try: await __part\n  except Exception as __raised: debug(t'{__raised!r}')\n"
      " del __part"
    )
    entries.append((("rung", f"rung{n}", operator, c["id"], word, "", ""),))
  return entries + [(("wake", y["id"], operator),) for y in data["chains"] if y["id"] in asking and not y["paused"]]


def birth(names):
  module, transcript, get = (names[x] for x in ("module", "transcript", "get"))
  notes = {}
  while True:
    match (yield {"carried", "module", "prefix", "jumped"}):
      case ("jumped", about, _, to):
        names["jumped"][about] = to
      case ("carried", about, _, _, values, definitions, _, lost, cut, *extended, _):
        bind(module(about), about, values, definitions, names, *extended)
        lost = [n for n in lost if n not in module(about)]
        note = f"The life goes on from a checkpoint. It lost {lost or 'no name'}, and it cut {cut or 'no act'}."
        notes[about] = (lost or cut) and note
      case ("prefix", about, *_) if notes.get(about):
        yield "tell", about, [notes.pop(about)]
      case ("module", about, _, held):
        # The program of a born chain starts with its birth, so each module that a chain makes again, as a fork of a
        # born chain makes its own, takes the bind of the last fact carried of that chain, or of the chain it forks.
        born = about
        while not transcript(born, "carried") and get(born)[5]:
          born = get(born)[5]
        for x in transcript(born, "carried")[-1:]:
          x[5:] and bind(held, about, x[4], x[5], names, *x[9:-1])


def bind(module, about, values, definitions, names, extended=None):
  # The module of a chain at the tip, made again as data: each value from its text, each definition, then each value
  # that a definition bound again, while a value whose object the module still holds stays that object, which a
  # definition took. A value or a definition that raises loses only itself. The module of the kits of the chain
  # is made first, as the engine makes it, and each name of it but a name of the engine is bound in the module of the
  # chain, as a rung of a text binds it, so a value or a definition of the chain itself wins over it.
  held = {}
  if extended:
    held = module.setdefault("__kits__", {**names})
    bind(held, about, extended["values"], extended["definitions"], names)
    module.update({k: v for k, v in held.items() if k not in names})
    definitions = [d for d in definitions if d not in extended["definitions"]]
  bound = {}
  for word in [None, *definitions, None]:
    for k, text in values.items() if word is None else ():
      if k not in bound or module.get(k) is not bound[k]:
        try:
          module[k] = bound[k] = eval(text, module)  # noqa: S307
        except Exception:  # noqa: S110
          pass
    try:
      word and eval(compile(word, about, "exec"), module)  # noqa: S307
    except Exception:  # noqa: S110
      pass
  for k in (extended or {}).get("shared", ()):
    k in held and module.update({k: held[k]})


def gathered(names, define, floor):
  get, peek, over, scope, question, prompted, lineage, paused, root, operated = (
    names[x] for x in ("get", "peek", "over", "scope", "question", "prompted", "lineage", "paused", "ROOT", "operated")
  )
  transcript, module, program, standing, listening, refused = (
    names[x] for x in ("transcript", "module", "program", "standing", "listening", "Refused")
  )

  def literal(v, into=None, out=None):
    # Whether eval makes v again, with its text added to out in parts when out is given. A test of a fact makes no
    # text: the turns of the chains hold each text that the life read, and monty makes the repr of a large text by
    # doubling a buffer, whose blocks the allocator of the system keeps.
    isinstance(v, str) and get(v) and into is not None and into.add(v)
    if isinstance(v, names["Act"]):
      out is None or out.append(f"Act({str(v)!r})")
      return into is not None
    if isinstance(v, BaseException) or v is None or isinstance(v, (int, float, str, names["Text"], names["Exit"])):
      plain = literal(v.args) if isinstance(v, BaseException) else not (isinstance(v, float) and v - v)
      plain and out is not None and out.append(repr(v))
      return plain
    if not isinstance(v, (dict, list, tuple, set)):
      return False
    if isinstance(v, set) and not v:
      out is None or out.append("set()")
      return True
    ends = "[]" if isinstance(v, list) else "()" if isinstance(v, tuple) else "{}"
    out is None or out.append(ends[0])
    for n, pair in enumerate(v.items() if isinstance(v, dict) else ((y,) for y in v)):
      for m, y in enumerate(pair):
        out is None or out.append(": " if m else ", " if n else "")
        if not literal(y, into, out):
          return False
    out is None or out.append("," * (ends == "()" and len(v) == 1) + ends[1])
    return True

  def number(called):
    return int(called[len(get(called)[0]) :])

  went = names.get("jumped", {})
  chains = [x for x in listening() if get(x) and get(x)[0] == "chain" and x not in went and not over(x)]

  def parent(c):
    # The seed makes the chains before the prompts, so a chain on a thread names that thread's chain.
    on = get(c)[3]
    while (a := get(on)) and a[0] != "chain":
      on = a[3]
    return on if on in chains or on in went else ""

  made = {k: v for c in chains for x in transcript(c, "carried") for k, v in (x[6:] or [{}])[0].items()}

  def maker(called):
    return made.get(called, get(called)[2])

  asked = [*map(get, chains)] + [x for h in chains for x in transcript(h) if x is get(x[1])]
  cut = sorted((x[1] for x in asked if x[0] == "run" and not over(x[1]) and get(x[4])), key=number)
  gone = {
    x[4]
    for x in asked
    if x[0] == "wants"
    and x[2] in cut
    and prompted(x[4])
    and scope(x[4]) == scope(x[2])
    and names["under"](x[4], get(x[2])[4])
    and not operated(get(x[4])[6] or module(x[4]).get("actor", ""))
    and not over(x[1])
  }
  # A word that goes on after it closed its prompt, as a loop, has nobody to start it again once the checkpoint cuts it.
  left = {}
  for one in (get(r)[4] for r in cut):
    thread = next((g for g in lineage(one) if prompted(g)), "")
    if thread and over(thread) and not get(one)[5] and paused(one) == paused(scope(one)):
      operated(get(thread)[6] or module(thread).get("actor", "")) or left.setdefault(thread, []).append(one)
  # A rung that waits, as for an act, never ran its word, and no later life makes that rung again.
  ran = {x[4] for x in asked if x[0] == "run"}
  waits = (x[1] for x in asked if x[0] == "rung" and x[4] and x[1] not in ran and not over(x[1]))
  cut += sorted(waits, key=number)
  named = {*left, *(x[1] for x in asked if x[0] in ("prompt", "bash"))}

  def kept(held):
    got, gone = {}, []
    for key, value in held.items():
      if isinstance(key, str) and not (key.startswith("__") or callable(value) or names.get(key, got) is value):
        try:
          text = "".join(parts) if literal(value, found := set(), parts := []) else ""
        except RecursionError:
          text = ""
        if text:
          got[key] = text
          named.update(found)
        else:
          gone.append(key)
    return got, gone

  # The word of each kit that the life enabled, as its definitions: an engine before the module of the
  # kits ran it in the module of the chain, and a later life moves it to the module of the kits.
  given = [x for c in {root, scope(root)} for x in transcript(c, "enable")]
  enabled = [x[4] for x in given if isinstance(x[4:5] and x[4], str)]
  kits = {d for d in map(define, enabled) if d}

  values, lost, extended = {}, {}, {}
  for c in chains:
    values[c], lost[c] = kept(module(c))
    last = transcript(c, "carried")[-1:]
    played = [
      w for r, w in program(c).items() if get(r) and (isinstance(get(r)[4], names["Text"]) or define(w) in kits)
    ]
    definitions = [
      *[
        d
        for x in last
        for d in (x[9]["definitions"] if isinstance([*x[9:], 0][0], dict) else [d for d in x[5] if d in kits])
      ],
      *filter(None, map(define, played)),
    ]
    # An engine before the word kit held the module of the kits under __extensions__.
    held = module(c).get("__kits__", module(c).get("__extensions__"))
    if isinstance(held, dict):
      mine, missing = kept(held)
      shared = [k for k, v in module(c).items() if k in values[c] and held.get(k, held) is v]
    else:
      # An engine before the module of the kits held what the word of a kit assigns in the module of
      # the chain.
      assigned = {k for w in [*played, *enabled] for k in re.findall(r"(?m)^([A-Za-z_]\w*)\s*(?::[^=\n]+)?=(?!=)", w)}
      mine = {k: v for k, v in values[c].items() if k in assigned}
      missing, shared = [k for k in lost[c] if k in assigned], [*mine]
    lost[c] += [k for k in missing if k not in lost[c]]
    if definitions or mine:
      extended[c] = {"definitions": definitions, "values": mine, "shared": shared}
  # The last read or write of each path on a chain holds the text that the chain holds there, which catchup and memory
  # compare with the file, so it stays known after a crossing. The last cd that gave a folder holds the folder of the
  # chain, which cwd reads and each relative path takes, so it stays known too, though no name holds it. A read or a cd
  # of the setup stays a carried turn, which a chain with a source holds whole whatever its filter. The last load of a
  # skill that told its text stays known, so a later load tells that text no more, and a compaction keeps it.
  loads = set()
  for c in chains:
    facts = transcript(c)
    setup = next((n for n, x in enumerate(facts) if x[0] == "setup"), -1)
    texts = [
      x
      for x in facts[setup + 1 :]
      if x[0] in ("read", "write") and x is get(x[1]) and isinstance(peek(x[1]), names["Text"])
    ]
    named |= {*{peek(x[1]).path: x[1] for x in texts}.values()}
    told = {
      x[1] for x in facts if x[0] == "tell" and question(("skill", x[1])) and f"{x[1]}_text" in "".join(map(str, x[3]))
    }
    loads |= {*{x[4:5]: x[1] for x in facts if x[1] in told and x is get(x[1])}.values()}
    named |= {
      x[1]
      for x in [x for x in facts[setup + 1 :] if x[0] == "cd" and x is get(x[1]) and isinstance(peek(x[1]), str)][-1:]
    }
  taken = dict(floor)
  for one in asked:
    taken[one[0]] = max(taken.get(one[0], 0), number(one[1]))
  # A kit that a word loaded, as skill() loads one, stands in no standing: its fact enable gives its life word.
  words = {y[2] for y in (standing()[4:5] or [()])[0]} | {x[5] for x in given if x[5:]}
  borne = sorted(
    (
      x
      for x in (named | loads) - gone
      if get(x)[0] in ("prompt", "bash", "read", "write", "wait", "cd", "chance") or x in loads
    ),
    key=lambda r: (get(r)[0], number(r)),
  )
  acts = []
  # The chain that the root jumped to holds each stand and clock that a birth made again, and the root itself none.
  for one in [
    *[x[1] for c in (root, scope(root)) for x in transcript(c, "stand") if over(x[1])][-1:],
    *[x[1] for c in (root, scope(root)) for x in transcript(c, "clock") if isinstance(peek(x[1]), float)][-1:],
    *borne,
  ]:
    a = get(one)
    on = a[3]
    while on in gone:
      on = get(on)[3]
    d = {"kind": a[0], "id": one, "on": on, "by": maker(one)}
    if prompted(one) and not over(one) and d["by"] != "watch":
      steps = [x[1] for x in transcript(scope(one), "rung") if x[2] == one]
      acts.append(
        {
          **d,
          "shape": a[4],
          "message": a[5],
          "to": a[6],
          "held": next((x[2] for x in transcript(scope(one), "started") if x[1] == one and get(x[2]) is None), ""),
          "rests": bool(steps) and all(map(over, steps)) and not paused(one),
        }
      )
    elif over(one):
      literal(peek(one), set()) and acts.append(
        {**d, "words": a[4:], "value": peek(one), **({"left": left[one]} if one in left else {})}
      )
    elif prompted(one):
      # The watch of a host tells the acts that hang in its life, each of which this checkpoint ends.
      acts.append({**d, "words": a[4:], "value": None})
    else:
      cut.append(one)
      acts.append({**d, "value": refused(one + " was interrupted: the life that ran it ended before it did")})
  out = []
  for c in chains:
    a, ended = get(c), {y[1] for y in transcript(c, "done")}
    saved = [
      x
      for x in transcript(c)
      if x[0] not in ("module", "carried", "made")
      and literal(x, set())
      and (
        not question(x)
        or (x[0] == "reply" and x[1] in ended)
        or x[1] in borne
        or (x[0] == "run" and x[4][-5:] == "_told")
      )
    ]
    held = {*chains, *borne, *(x[1] for x in saved if question(x))}
    out.append(
      {
        "id": c,
        "by": maker(c),
        "on": parent(c),
        "label": a[4],
        "source": a[5],
        "paused": paused(c),
        "turns": [x for x in saved if x[0] not in ("started", "done") or x[1] in held],
        "definitions": [
          *filter(None, [define(d) for x in transcript(c, "carried")[-1:] for d in (x[5:] or [()])[0]]),
          *filter(None, [define(w) for r, w in program(c).items() if get(r)]),
        ],
        "values": values[c],
        **({"extensions": extended[c]} if c in extended else {}),
        "lost": lost[c],
        "cut": [x for x in cut if scope(x) == c],
        "lives": [
          *dict.fromkeys(
            w
            for x in listening()
            if scope(x) == c
            for r in lineage(x)
            if question(("rung", r))
            for w in words
            # The ear of the kits runs the word of a kit and its life word in one rung on a chain that
            # lacks the kit.
            if w and ((ran := str(getattr(get(r)[4], "content", get(r)[4]))) == w or ran.endswith("\n\n" + w))
          )
        ],
      }
    )
  jumped = [
    {"id": c, "by": maker(c), "on": parent(c), "label": get(c)[4], "source": get(c)[5], "to": went[c]}
    for c in sorted(filter(get, went), key=number)
  ]
  return {"taken": taken, "chains": out, "acts": acts, "jumped": jumped}
