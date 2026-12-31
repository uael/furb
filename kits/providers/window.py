"""/usage and /login: what each account has left, and the sign-in in the same place."""
KNOWN = [["codex", "ChatGPT", "Your plan, with its limits shown"], ["chatgpt", "ChatGPT, second way", "The same plan, if the first doesn't work"], ["anthropic", "Anthropic API key", "Claude, billed by use"], ["openrouter", "OpenRouter", "Many models with one account, billed by use"]]
WIDE = 24
wide = lambda name: (f"{name:<12}", "fills")
OUTSIDE = {"claude": ("Claude Code", "claude-cli")}  # its kit comes by his press alone, since he has to know the terms
served = lambda: {a["of"]: 0 for a in me.accounts}
apart = lambda: {name: its for name, its in OUTSIDE.items() if its[1] not in me.kits and name not in served()}
outside = lambda: {name: its for name, its in apart().items() if name in (look("providers", "here", *OUTSIDE, every=60) or [])}
services = lambda: KNOWN + [[name, title, "Your Claude plan"] for name, (title, _) in apart().items()] + [[of, OUTSIDE.get(of, [of])[0], "Another account beside yours" if serving(of) else "Not signed in yet"] for of in served() if of not in (*(k[0] for k in KNOWN), "local", "another")] + [["another", "Other service", "Any service with an API key"]]

QUIET = {"chatgpt": "chatgpt.com/settings/usage shows its limits", "local": "models of Ollama, LM Studio or llama.cpp while one runs"}  # what tells no limits
NO_LIMIT = {"billed by use": "no limit, each reply is billed"}
serving = lambda of: any(a["of"] == of and not a.get("why") for a in me.accounts)

def ways(begins):
  return [item("at " + name, [cell(title, 21, "fills"), (about, "faint")], does=[("enter", "sign in", lambda name=name: begins(name))]) for name, title, about in services()]
draws("no model")(lambda below: [item("", ("Sign in to use a model", "dim")), *ways(lambda name: order(f"/login {name}"))])

draws("went on")(lambda below, a, b: (found := re.match("# (.+ gives this one reply, since .+)", b.code)) and found[1])

def leads(said): return [text((part, "link", "link " + part) if part[:8] == "https://" else (part, "dim")) for line in said.split("\n") for part in re.split(r"(https://\S+) ?", line) if part or not line]
class Accounts(Sheet):
  title, empty, doing = "Accounts, used in this order", "No account yet", None  # doing: the sign-in that runs
  def rows(self):
    if d := self.doing: return [item("doing", ("Sign in at " + d.at, "bold"), below=[*leads(d.says) * bool(d.page or not self.field), *leads(d.page) * bool(d.page), *leads("\n".join(["", d.other][not d.page:]))])]
    given("models", 10)  # the daemon then tells how they stand
    made, own = [], serves()
    able = ables()
    then_ = next((a["name"] for a in able if a["name"] != own and not a.get("why") and any(b["name"] == own and b["of"] == a["of"] for b in able)), "")
    for a in his():
      made.append(item("", [(a["name"], "bold"), ("  " + a["of"] * (a["of"] != a["name"]) + "  " + a.get("who", ""), "faint")], ("in use here", "good") if a["name"] == own else ("next", "dim") if a["name"] == then_ else ""))
      name = f"{a['of']} {a['name']}" * (a["of"] != "local")  # there is nothing to press
      does = [*[("enter", *use(a["name"]))] * (a in able), ("s" if a in able else "enter", "sign in again", lambda a=a: self.begins(a["of"], a["name"])), ("delete", "sign out", lambda a=a: self.asks(f"Sign out of {a['name']}?", lambda _: self.signs_out(a))), *[("f", "free reset", lambda a=a: self.asks("Last day of its free reset, as 2026-12-31, or none", lambda day: first(a["name"], day), text=""))] * (a in able and a["of"] != "codex")]
      if (why := a.get("why")) or not a["limits"]: made.append(item(name, (why or QUIET.get(a["of"], NO_LIMIT.get(a.get("who"), "limits unknown")), "warn" if why else "faint"), (f"back at {clock(a['until'])}" if a.get("until") else "", "bold"), does, [text((said, "faint"))] if why and (said := a.get("said")) and said not in why else None))
      for limit, share, until in a["limits"]:
        full, look_ = round(min(share, 1) * WIDE), "bad" if share >= 1 else "warn" if share > 0.8 else "accent"
        if limit == "free reset": made.append(item(f"{name} {limit}", [wide(limit), (f"until {clock(until)}", "good")], does=does)); continue
        made.append(item(f"{name} {limit}", [wide(limit), ("━" * full, look_), ("━" * (WIDE - full), "line"), (f" {share:>4.0%} used", look_)], (f"new at {clock(until)}" if until else "", "faint"), does))
    return [*made, item("", ("Sign in", "bold")), *ways(self.adds)]
  def adds(self, service):
    if serving(service): self.asks("A name for the account beside yours", lambda name: self.begins(service, name.strip()), text="")
    else: self.begins(service)
  def begins(self, service, name="", came=False):  # came: its kit, of which this window may not know yet
    if service == "another" and not name: return self.asks("Its name, such as mistral", lambda said: self.adds("-".join(re.findall(r"\w+", said.lower())) or service), text="")
    if not came and service in apart(): return takes(OUTSIDE[service][1], service, name)
    if service in OUTSIDE and not me.kits.get(kit := OUTSIDE[service][1], {"on": True})["on"]: return order(f"/kits {kit}")
    self.leaves(); self.sought = ""
    self.doing = d = types.SimpleNamespace(at=f"{service} {name}".strip(), key="", page="", other="", says="Asking for the page")
    send("login", "", then=lambda value, why: self.came(d, value, why), service=service, name=name)
    d.key = f"{me.id}.{me.count}"  # that of this line
  def signs_out(self, a): send("login", "", then=lambda value, why: self.came(None, value, why), service=a["of"], name="-" + a["name"])
  def came(self, d, value, why):
    if self.doing is not d: return
    self.doing = self.field = None
    seen.clear()
    self.at = "" if not d else "at " + d.at.split()[0] if why else d.at if " " in d.at else f"{d.at} {d.at}"  # enter retries, or chooses it
    notice(value or f"not signed in: {why}", "good" if value else "bad", 30)
  def types(self, said):
    if not said.strip(): raise ValueError("nothing is typed, and esc gives the sign-in up")
    self.doing.says = "One moment"
    send("types", "", of=self.doing.key, text=said)
  def leaves(self):
    d, self.doing, self.field = self.doing, None, None
    if d and d.key: send("types", "", of=d.key, text="")
  def ends(self): self.leaves() if self.doing else super().ends()

def first(name, free=""): run("await first_account({name}, {free})", then=lambda got, why: (setattr(me, "did", me.now), keys.on == "Accounts" and notice(why or got, "bad" if why else "good", 30, "first")), says=f"Free reset of {name}: {free}" if free else f"Use {name} first", name=name, free=free)
draws("way")(lambda below, line: (f"Sign in{' again' * (line.count(' ') > 2)}", line[14:]) if line[:13] == "orders /login" else None)  # an order as a choice of the card
draws("tries again")(lambda below, one: [("  ", ""), ("try again now", "accent", "again")] * bool(re.search("No word from|[(]since", one["why"])))
press("again", acts=True)(lambda _: run("await call('look', 'providers', 'again', [])", says="Try again now"))
def ables(): return [a for a in his() if a["of"] != "local" and (a.get("until") or not a.get("why"))]
def use(name, side=False):
  """What enter on an account does, and a press on its name at the side."""
  a = next((a for a in his() if a["name"] == name), {})
  if "/login" in (a.get("why") or ""): return "sign in", lambda: order(f"/login {a['of']} {name}")
  if a not in ables() or side and name == serves(): return "see all accounts", lambda: show_view("Accounts")
  if sum(b["of"] == a["of"] for b in ables()) > 1: return "use it first", lambda: first(name)
  now = view.talk.state.get("model", "").partition("/")[0]
  return "choose its model", lambda: show_view("Model", at=min((m["name"] for m in given("models", 10) or [] if m.get("by") == name), key=lambda n: (n != now, n == "cheap"), default=""))
press("account", tip=lambda name: "click to " + use(name, True)[0])(lambda name: use(name, True)[1]())

@press("takes", tip="click to read what it can do")
def takes(kit, of="", name=""):
  """As his command, so its question stands at his input. of: where he signs in at once behind it."""
  keys.on = ""
  def came(got, why):
    if why: notice(why, "bad", 30)
    emit("took")
    if of and " is on" in (got or ""): show_view("Accounts"); one("Accounts").begins(of, name, True)
  run("await install({kit})", then=came, says=f"Add the kit {kit}", kit=kit)

draws("outside")(lambda below: outside())
@draws("begins")
def _(below): return [*(below() or []), *[text((f"Sign in with {title}", "accent"), lead="  ", on=f"orders /login {name}", cut=True) for name, (title, _) in outside().items()]]

def serves(): return show("model now").get("by")  # the account that answers here
def his():
  named = [one["name"] for one in setting("kits.providers.accounts") or []]
  return [a for a in me.accounts if not a.get("why") or a.get("who") or a["name"] in named]
@draws("accounts")
def _(below, wide):
  if (made := below()) or serves() or not me.accounts: return made
  return column(text(("Accounts", "bold")), text(("none yet", "dim"), right=("/login", "accent"), on="orders /login", cut=True), "")
@draws("account")
def _(below, a, wide):
  """What stands at one with no limits: a press to sign in, or why it does not answer."""
  if a not in his(): return
  why = a.get("why") or ""
  if "/login" in why: return text(("not signed in", "warn"), right=("  /login", "accent") if wide >= 21 else None, on=f"orders /login {a['of']} {a['name']}", cut=True)
  if not a["limits"] and (why or a.get("who") and a["name"] != serves()): return text((f"until {clock(a['until'])}" if a.get("until") else why.partition(" since ")[0], "warn") if why else (a["who"] if a["who"] in NO_LIMIT else "limits unknown", "faint"), cut=True)

@on("signs")
def _(x):
  v = one("Accounts")
  if not (d := v.doing) or d.key != x["key"]: return send("types", "", then=lambda *_: None, of=x["key"], text="")  # one that he left before it was there, or that is over
  d.says = x["says"] or d.says
  if x["open"]: d.page = x["open"]; do("open", x["open"])
  if x["asks"]:
    d.other, said = re.fullmatch(r"(?:(.*https://\S+) (?:and )?)?(.*)", x["asks"]).groups("")  # the address for another device, its field
    v.asks(said[:1].upper() + said[1:], v.types, text="")
@command
def usage():
  """See how much of each limit is used, when it resets, and which account answers."""
  show_view(show("usage") or "Accounts")
@command
def login(service: "service" = "", name=""):
  """Sign in to a model provider: ChatGPT, OpenRouter, or any with an API key."""
  show_view("Accounts")
  if service: one("Accounts").begins(service, name)
@command
def logout(name: "account"):
  """Sign out of an account. Other programs stay signed in."""
  show_view("Accounts")
  those = [a for a in me.accounts if a["name"] == name]
  one("Accounts").signs_out(*those) if len(those) == 1 else notice(f"{len(those)} accounts are named {name}", "bad")
completes("service")(lambda word: [[name, f"{title}. {about}"] for name, title, about in services()])
completes("account")(lambda word: [[a["name"], a["of"]] for a in me.accounts])
