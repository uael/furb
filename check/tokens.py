"""What the replies of real sessions cost: how much of the input came from the cache, why the rest did not, and on which texts the dollars went.

python3 -B check/tokens.py [HOURS] [FURB_HOME]..    the sessions of these homes with a reply in these hours: 24, and $FURB_HOME or ~/.furb, without words
python3 -B check/tokens.py FOLDER                   each reply of one session: the silence before it, its account, the tokens read, written, paid to keep the cache and out, and why it paid again

It reads the logs and writes nothing. The dollars are those that the provider told, at list price also on a subscription. How they fall on what was read, written and answered follows from the prices of their maker, and on which text from the length
of each, so a share is close and not exact. It ends with 1 when of 20 replies or more less than 95 of 100 tokens came from the cache."""
import collections, glob, json, os, re, sqlite3, sys, time

ENGINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../crates/furb-agent/text/engine.min.py")
KINDS = {"^first$": "what the kits say at the start", "^@": "words of people", "^program ": "its own programs", "^by the hand ": "programs of people and kits", r"^(reply|bash|read|write|run)\d": "what programs brought", r"ask\d+$": "asks and answers", "^kit ": "kits that changed", "^skill": "skills", "^past$": "what a compact kept", "^turn$": "turns"}
ENOUGH, LEAST, LIFE = 0.95, 20, 300  # of the input from the cache, replies that show it, and the seconds for which Claude keeps what nobody reads again


def size(used): return used["read"] + used["written"] + used["new"]


def whole(db, said):
  """The words of a row. A long text stands apart from it, once for all rows that say it."""
  return json.loads(re.sub(r'{"the text":"(\w{64})"}', lambda one: json.dumps(*db.execute("select text from text where sha = ?", one.groups()).fetchone()), said))


def replies(log):
  """Each reply of a session that ended: when it was asked, what it used, its past as (name, length), what is new in that, and why it paid again. A session at rest holds no shared memory, so it opens as a file that nobody changes."""
  for how in "mode=ro", "immutable=1":
    try: rows = (db := sqlite3.connect("file:%s?%s" % (log, how), uri=True, timeout=9)).execute("select row, at, kind, said from log where kind = 'reply' or kind = 'done' and substr(said, 1, 14) = '[\"done\",\"reply' order by row").fetchall()
    except sqlite3.OperationalError: continue
    asked, past, last = {}, [], None
    for row, at, kind, said in rows:
      said = whole(db, said)
      if kind == "reply":
        new = [(name, len(text)) for name, text in said[3]]
        cut, past = said[2] < len(past), past[:said[2]] + new
        asked["reply%d" % row] = dict(at=at, past=past, fresh=new, cut=cut)
      elif isinstance(said[2], dict) and "read" in said[2] and size(said[2]) and said[1] in asked:
        one = dict(asked.pop(said[1]), end=at, used=said[2])
        one["silence"] = one["at"] - last["end"] if last else 0
        one["again"], one["why"] = lost(last, one)
        yield one
        last = one
    return


def lost(last, one):
  """The tokens that a reply paid again though the one before had sent them, and why."""
  used = one["used"]
  if not last: return size(used) - used["read"], "a first request"
  had = last["used"]
  missed = min(size(had), size(used)) - used["read"]
  if missed <= 0.02 * size(had): return 0, ""
  return missed, "a past that was made shorter" if one["cut"] else "another model" if had["model"] != used["model"] else "another account" if had["by"].split(" (")[0] != used["by"].split(" (")[0] else "a rest past the life of the cache" if one["at"] - last["at"] > LIFE else "a past that changed"


def prices(model):
  """What a token costs that is new, written into the cache, read from it and answered, against a new one. Those of Claude stand in the kit that asks it too."""
  if not re.search("claude|opus|sonnet|haiku|fable|mythos", model): return 1, 1, 0.1, 6
  return 1, 1.25, 0.025 if re.search(r"(fable|mythos)-5-[1-9]", model) else 0.05 if re.search(r"(opus|sonnet)-5-[5-9]", model) else 0.1, 5


def adds(sums, one):
  """Puts the dollars of a reply where they went."""
  used, usd = one["used"], one["used"].get("usd") or 0
  new, write, read, out = prices(used["model"])
  parts = {"read from the cache": used["read"] * read, "paid again": one["again"] * (write - read) * bool(one["why"]), "answered": used["out"] * out, "paid to keep the cache": (used.get("kept") or 0) * new}
  parts["new"] = used["written"] * write + used["new"] * new - parts["paid again"]
  whole = usd / (sum(parts.values()) or 1)
  for name, part in parts.items(): sums["use"][name] += part * whole
  if one["why"]: sums["why"][one["why"]] += parts["paid again"] * whole
  if one["why"]: sums["times"][one["why"]] += 1
  engine = [("engine", os.path.getsize(ENGINE))]
  for those, part in (engine + one["past"], parts["read from the cache"]), (engine + one["past"] if one["again"] else one["fresh"], parts["new"] + parts["paid again"]):
    for name, n in those: sums["text"][next((what for how, what in KINDS.items() if re.search(how, name)), re.sub(r"\d+", "", name))] += part * whole * n / (sum(n for _, n in those) or 1)
  for word in "read", "written", "new", "out": sums["tokens"][word] += used[word]
  sums["tokens"]["replies"] += 1
  sums["tokens"]["anew"] += used["written"] > used["read"] and one["why"] != "a first request"


def summed(homes, since=0):
  """The sums of all sessions of these homes, and the share of each one. A copy holds each reply of its source, which counts once."""
  sums, seen, each = collections.defaultdict(collections.Counter), set(), []
  for home in homes:
    for log in glob.glob(os.path.expanduser(home) + "/sessions/*/log"):
      if max(map(os.path.getmtime, glob.glob(log + "*"))) < since: continue
      own = collections.defaultdict(collections.Counter)
      for one in replies(log):
        key = one["at"], one["end"], size(one["used"])
        if one["end"] < since or key in seen: continue
        seen.add(key)
        adds(sums, one)
        adds(own, one)
      if own: each.append((own["tokens"]["read"] / max(1, size(own["tokens"])), own["tokens"]["replies"], sum(own["use"].values()), own["why"].most_common(1), os.path.dirname(log)))
  return sums, sorted(each)


def told(sums, each):
  """What a person reads of it."""
  count, usd = sums["tokens"], sum(sums["use"].values())
  if not count["replies"]: return ["no reply that told its tokens stands here"]
  lines = ["%d replies in %d sessions for $%.2f at list price. %.1f of 100 tokens of the input came from the cache, and %d replies wrote their past anew" % (count["replies"], len(each), usd, 100 * count["read"] / size(count), count["anew"])]
  for head, name in ("What it went on", "use"), ("On which texts, without what was answered", "text"), ("Why something was paid again", "why"):
    lines += [head + ":"] + ["  $%8.2f  %4.1f of 100  %s%s" % (part, 100 * part / (usd or 1), what, ", %d times" % sums["times"][what] if name == "why" else "") for what, part in sums[name].most_common() if part > 0]
  return lines + ["Sessions of %d replies or more with the least from the cache:" % LEAST] * any(n >= LEAST for _, n, *_ in each) + ["  %.1f of 100, %d replies, $%.2f%s: %s" % (100 * share, n, cost, "".join(", most of it by " + what for what, _ in most), at) for share, n, cost, most, at in each if n >= LEAST][:5]


def row(one):
  used = one["used"]
  return "%s  after %5d s  %-10s %-18s read %7d  written %6d  kept %5d  out %5d  $%.3f%s" % (time.strftime("%d %H:%M:%S", time.localtime(one["at"])), one["silence"], used["by"][:10], used["model"][-18:], used["read"], used["written"] + used["new"], used.get("kept") or 0, used["out"], used.get("usd") or 0, "  %d again by %s" % (one["again"], one["why"]) if one["why"] else "")


def main(*words):
  if words and os.path.exists(words[0] + "/log"): return print("\n".join(map(row, replies(words[0] + "/log"))))
  hours = next((float(one) for one in words if re.fullmatch(r"[\d.]+", one)), 24)
  sums, each = summed([one for one in words if not re.fullmatch(r"[\d.]+", one)] or [os.environ.get("FURB_HOME") or "~/.furb"], time.time() - 3600 * hours)
  print("\n".join(told(sums, each)))
  return sums["tokens"]["replies"] >= LEAST and sums["tokens"]["read"] < ENOUGH * size(sums["tokens"])


if __name__ == "__main__": sys.exit(main(*sys.argv[1:]))
