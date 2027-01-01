"""/usage and /login: what each account has left, and the sign-in in the same place."""
KNOWN = [["codex", "ChatGPT", "Your plan, with its limits shown"], ["chatgpt", "ChatGPT, another way", "On OpenAI's page, if ChatGPT above fails"], ["anthropic", "Anthropic API key", "Claude, billed by use"], ["openrouter", "OpenRouter", "Many models, billed by use"]]
WIDE = 24
OUTSIDE = {"claude": ("Claude Code", "claude-cli")}  # its kit comes by his press alone, since he has to know the terms
NAMES = {"openai": "OpenAI", "anthropic": "Anthropic", "openrouter": "OpenRouter", "google": "Gemini", "xai": "xAI", "zai": "Z.ai", "deepseek": "DeepSeek", "opencode": "OpenCode Zen", "opencode-go": "OpenCode Go"}  # of which another program may keep a key
took = types.SimpleNamespace(kit="", at=0, asked={})  # the one that he just installed: a busy window hears of it seconds later, and would install it again
served = lambda: {a["of"]: 0 for a in me.accounts}
here_ = lambda kit: kit in me.kits or kit == took.kit and me.now - took.at < 30
apart = lambda: {name: its for name, its in OUTSIDE.items() if not here_(its[1]) and name not in served()}
def outside():
  """What this machine has for him that furb does not use yet, by service: its name, and which program keeps a key of it."""
  waits = {a["of"] for a in me.accounts} - {a["of"] for a in his()}  # its kit is here, and nobody is signed in
  return {of: (NAMES.get(of) or OUTSIDE.get(of, [of.capitalize()])[0], whose) for of, whose in (look("providers", "here", *OUTSIDE, every=60) or {}).items() if of in {*apart(), *waits} or whose and of not in served()}
def services():
  keys = {of: [of, name, f"Your key from {whose}" + ", billed by use" * (of in ("anthropic", "openrouter"))] for of, (name, whose) in outside().items() if whose}
  return [[of, title, "Add another account" if serving(of) and of != "chatgpt" else about] for of, title, about in [keys.pop(one[0], one) for one in KNOWN] + [*keys.values()] + [[of, its[0], "Your Claude plan"] for of, its in OUTSIDE.items() if of not in served()] + [[of, OUTSIDE.get(of, [NAMES.get(of, of)])[0], "Not signed in yet"] for of in served() if of not in (*(k[0] for k in KNOWN), "local", "another")] + [["another", "Other service", "Any service with an API key"]]]

QUIET = {"chatgpt": "chatgpt.com/settings/usage shows its limits", "local": "Ollama, LM Studio", "billed by use": "no limit, each reply is billed"}  # what tells no limits, by its service or by who it is
def quiets(a):
  """What stands at an account in place of its limits, or since when they are so."""
  if a.get("twin"): return f"one subscription with {a['twin']}, s signs in to another"
  if a["limits"]: return f"limits as of {clock(a['told'])}" if a.get("told") and me.now - a["told"] > 1800 else ""
  return QUIET.get(a["of"]) or QUIET.get(a.get("who"), "limits unknown")
serving = lambda of: any(a["of"] == of for a in ables())  # one at its limit is his too

def called(at):
  of, _, name = at.partition(" ")
  return next((title for one, title, _ in services() if one == of), of) + f", as {name}" * (name not in ("", of))
draws("called")(lambda below, at: called(at))
def ways(begins):
  return [item("at " + name, [cell(title, 22, "fills"), (about, "faint")], does=[("enter", "sign in", lambda name=name: begins(name))]) for name, title, about in sorted(services(), key=lambda one: (not serving(one[0]), one[0] not in outside())) if name != "chatgpt" or not serving(name)]  # OpenAI lets one account come that way
draws("no model")(lambda below: [item("", ("Sign in to use a model", "dim")), *ways(lambda name: order(f"/login {name}"))])

draws("went on")(lambda below, a, b: (found := re.match("# (.+ gives this one reply, since .+)", b.code)) and found[1])

def leads_to(said, **o):
  """Words with their address, which stands whole over its rows, since a phone opens what a tap finds there."""
  return [text(part, **o) for one in re.split(r"(https://\S+) ?", said) if one for part in ([(one, "link", "link " + one), ("copy the address", "accent", "clip " + one)] if one[:8] == "https://" else [(one, "dim")])]
class Accounts(Sheet):
  title, empty, doing, new = "Accounts, in this order", "No account yet", None, False  # doing: the sign-in that runs, new: one came
  def rows(self):
    self.title = "Sign in to " + called(self.doing.at) if self.doing else Accounts.title
    if d := self.doing: return [*[item("", "")] * bool(d.offer), item("yes", (d.offer, "bold"), does=[("enter", d.offer.partition(" ")[0].lower(), lambda: self.types("yes"))]) if d.offer else item("", ""), *[item("above", "OpenAI refuses this way: sign in the usual way", does=[("enter", "sign in", lambda: (setattr(self, "doing", None), self.adds("codex")))])] * (d.at[:7] == "chatgpt" and "(40" in d.says)]
    given("models", 10)  # the daemon then tells how they stand
    made, own, able = [], serves(), ables()
    then_ = next((a["name"] for a in able if a["name"] != own and not a.get("why") and any(b["name"] == own and b["of"] == a["of"] for b in able)), "")
    for a in his():
      name, why, who = f"{a['of']} {a['name']}" * (a["of"] != "local"), a.get("why") or "", a.get("who") or ""  # a local one takes no press
      quiet = quiets(a)
      does = [*[("enter", *use(a["name"]))] * (a in able), ("s" if a in able else "enter", "sign in again", lambda a=a: self.begins(a["of"], a["name"])), ("delete", "sign out", lambda a=a: self.asks(f"Sign out of {a['name']}?", lambda _: self.signs_out(a))), *[("f", "free reset", lambda a=a: self.asks("Last day of its free reset, as 2026-12-31, or none", lambda day: first(a["name"], day), text=""))] * (a in able and a["of"] != "codex")]
      now_ = ", ".join(["connected"] * (a in able) + ["in use here"] * (a["name"] == own) + ["next"] * (a["name"] == then_))
      if not name: now_ = many(n, "model") if (n := sum(m.get("by") == a["name"] and "/" in m["name"] for m in given("models", 10) or [])) else "not running"
      now_ = (f"back at {clock(a['until'])}", "bold") if a.get("until") else (now_, "good" if a["name"] == own else "dim")
      whose, told_ = quiet * (not why) if not name else f"{a['of']}  {who}".rstrip() if a["of"] != a["name"] else who, a.get("said") or ""
      told_ = f"{why}. {told_}" if told_ not in why else why * (len(why) > 60)  # whole, once lit
      made.append(item(name, [cell(a["name"] + "  ", 14 * (bool(name) or not is_slim()), "fills"), (whose + "  " * bool(whose and why), "faint"), (why, "warn")], now_, does, [text((told_, "faint"))] if why and told_ else None, said="" if why and told_ else why or quiet))
      for limit, share, until in a["limits"]:
        look_ = "bad" if share >= 1 else "warn" if share > 0.8 else "accent"
        bar = [(f"{share:>4.0%} used  ", look_), *show("limit bar", a, WIDE, f"sheet {name} {limit}", (limit, share, until))[2], ("", "")]  # the last piece of a cut row stands below it, once lit, and there a bar says nothing
        if limit == "free reset": bar, until = [(f"until {clock(until)}", "good")], 0
        made.append(item(f"{name} {limit}", [cell(f"  {limit}  ", 14, "fills"), *bar], (f"reset{'s' * (until > me.now)} at {clock(until)}" if until else "", "faint"), does))
    return [*[item("go", "Choose a model" if self.picks() else "Continue", does=[("enter", "choose" if self.picks() else "continue", lambda: show_view("Model") if self.picks() else self.ends())])] * self.new, *made, item("", ("Add an account" if able else "Sign in", "bold")), *ways(self.adds)]
  def picks(self):
    """Whether he has yet to say which model answers, as with a key that is billed by use."""
    return bool(ables()) and not view.talk.state.get("model")
  def leads(self, **o):
    if not (d := self.doing): return super().leads(**o)
    return column(*leads_to(d.says, **o) * bool(d.page or not self.field), *leads_to(d.page, **o), *[""] * bool(d.page and d.other), *leads_to(d.other, **o))
  def head(self): return text((self.title, "bold"), right=way_out((self.step, "dim")), left=2, cut=True) if self.doing else super().head()
  def lies(self):  # a sign-in is no list
    if not self.doing or self.doing.offer: return super().lies()
    self.here(self.all_())
    head_, foot = [self.head(), ""], [*(["", self.drawn_field()] if self.field else []), "", show("foot")]
    return column(*head_, box(column(self.leads(), most=max(3, me.height - me.around - tall(column(*head_, *foot), me.width - 4)), named="under", **{"from": self.past}), **BARE), *foot)
  def type(self, name, said):  # what he types while nothing is asked would seek in the list behind it
    if not self.doing or self.field: super().type(name, said)
  def drawn_field(self, each=None):
    if self.doing and self.field: self.field.hidden = not re.match(r"\s*([~/.$]|\w+://)", self.field.text) and "The address" not in self.field.said  # all that keyed() takes for a key, or a code
    return super().drawn_field(each)
  def moves(self, by, turns=False):
    if not self.doing or self.doing.offer: return super().moves(by, turns)
    self.past = read_on("under", self.past, by)
  def adds(self, service):
    if not serving(service) or service == "chatgpt": return self.begins(service)
    had = {a["name"].lower() for a in me.accounts}  # a Mac keeps the keys of Work and work in one file
    next_ = next(one for n in range(2, 99) if (one := f"{service}-{n}") not in had)
    def named(name):
      if name.strip().lower() in had: raise ValueError(f"{name.strip()} is the name of an account that you have")
      self.begins(service, name.strip() or next_)
    self.asks(f"A name for it, such as work, or enter for {next_}", named, text="")
  def begins(self, service, name="", came=False):  # came: its kit, of which this window may not know yet
    if service == "another" and not name: return self.asks("Its name, such as mistral", lambda said: self.adds("-".join(re.findall(r"\w+", said.lower())) or service), text="")
    if not came and service in apart():
      if not setting("kits.store.on"): return notice(f"{OUTSIDE[service][0]} comes by a kit of the kit store, which is off. /kits turns it on", "warn", 20)
      took.asked[OUTSIDE[service][1]] = service, name, me.now
      return presses(f"takes {OUTSIDE[service][1]}")
    if service in OUTSIDE and not me.kits.get(kit := OUTSIDE[service][1], {"on": True})["on"]: return order(f"/kits {kit}")
    self.leaves(); self.sought = ""
    self.doing = d = types.SimpleNamespace(at=f"{service} {name}".strip(), key="", page="", other="", offer="", says="Asking for the page")
    send("login", "", then=lambda value, why: self.came(d, value, why), service=service, name=name)
    d.key = f"{me.id}.{me.count}"  # that of this line
  def signs_out(self, a): send("login", "", then=lambda value, why: self.came(None, value, why), service=a["of"], name="-" + a["name"])
  def came(self, d, value, why):
    if self.doing is not d: return
    self.field = None
    seen.clear()
    if d and why:  # it stays till he tries again or closes it
      d.key = d.page = d.other = ""; d.offer, d.says = "Try again", f"not signed in: {why}"
      return
    self.doing, self.at, self.new = None, "go" if d else "", self.new or bool(value)
    notice(value or f"not signed in: {why}", "good" if value else "bad", 30, "signed in" * bool(value))
  def types(self, said):
    if not said.strip(): raise ValueError("nothing is typed, and esc gives the sign-in up")
    if not self.doing.key: return self.begins(*self.doing.at.split(" ", 1))
    self.doing.says, self.doing.offer = "One moment" if self.doing.offer else "Trying what you sent", ""
    send("types", "", of=self.doing.key, text=said)
  def leaves(self):
    d, self.doing, self.field = self.doing, None, None
    if d and self.new: self.at = "go"  # what he has already stands in sight
    if d and d.key: send("types", "", then=lambda *_: None, of=d.key, text="")  # it can be over by now
  def ends(self):
    if self.doing: return self.leaves()
    self.new = False
    is_past("signed in")
    one("Answer").passes(vars(self).get("since", 0))
    super().ends()

def first(name, free=""): run("await first_account({name}, {free})", then=lambda got, why: (setattr(me, "did", me.now), keys.on == "Accounts" and notice(why or got, "bad" if why else "good", 30, "first")), says=f"Free reset of {name}: {free}" if free else f"Use {name} first", name=name, free=free)
draws("way")(lambda below, line: (f"Sign in{' again' * (line.count(' ') > 2)}", line[14:]) if line[:13] == "orders /login" else None)  # an order as a choice of the card
draws("tries again")(lambda _, one: [("  ", ""), ("try again now", "accent", "again")] * bool(re.search("No word|[(]since", one["why"])))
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

@on("took")
def _(kit, on_):
  """He signs in at once behind the kit for which he pressed here."""
  if on_: took.kit, took.at = kit, me.now
  of, name, since = took.asked.pop(kit, ("", "", 0)) if on_ else ("", "", 0)  # a no of before can end behind his next press
  if of and here_(kit): show_view("Accounts", since=since); one("Accounts").begins(of, name, True)  # what it said goes with the page

draws("outside")(lambda below: outside())
draws("maker")(lambda below, name: NAMES.get(name) or below())
@draws("begins")
def _(below):  # False until it is known, so no row moves when they come
  if look("providers", "here", *OUTSIDE, every=60) is None: return False
  return [*(below() or []), *[text((f"Use your {title} key from {whose}" if whose else f"Sign in with {title}", "accent"), lead="  ", on=f"orders /login {of}") for of, (title, whose) in [*outside().items()][:2]]]

def serves(): return show("model now").get("by")  # the account that answers here
unread = lambda a: re.search("Mend it, or|keychain", a.get("why") or "")  # a sign-in that is there and fails
def his():
  named = [one["name"] for one in setting("kits.providers.accounts") or []]
  return [a for a in me.accounts if not a.get("why") or a.get("who") or a["name"] in named or unread(a)]
@draws("accounts")
def _(below, wide):
  if (made := below()) or serves() or not me.accounts: return made
  return column(text(("Accounts", "bold")), text(("none yet", "dim"), right=("/login", "accent"), on="orders /login", cut=True), "")
@draws("account")
def _(below, a, wide):
  """What stands at one with no limits: a press to sign in, or why it does not answer."""
  if a not in his(): return
  why = a.get("why") or ""
  if "/login" in why: return text(("cannot be read" if unread(a) else "not signed in", "warn"), right=("  /login", "accent") if wide >= 21 else None, on=f"orders /login {a['of']} {a['name']}", cut=True)
  if not a["limits"] and (why or a.get("twin") or a.get("who") and a["name"] != serves()): return text((f"until {clock(a['until'])}" if a.get("until") else why.partition(" since ")[0], "warn") if why else (a["who"] if a["who"] in QUIET else f"limits of {a['twin']}" if a.get("twin") else "limits unknown", "faint"), cut=True)

@on("signs")
def _(x):
  v = one("Accounts")
  if not (d := v.doing) or d.key != x["key"]: return send("types", "", then=lambda *_: None, of=x["key"], text="")  # one that he left before it was there, or that is over
  d.says = x["says"] or d.says
  if x["open"]: d.page = x["open"]; do("open", x["open"])
  if yes := re.fullmatch("Enter yes to (.+)", x["asks"]): d.offer, v.at = yes[1][:1].upper() + yes[1][1:], "yes"  # by one press
  elif x["asks"]:
    d.other, said = re.fullmatch(r"(?:(.*https://\S+) (?:and )?)?(.*)", x["asks"], re.S).groups("")  # the address for another device, its field
    if d.page and d.page in d.other: d.other = ""
    v.asks(said[:1].upper() + said[1:], v.types, text="", hidden=True)  # so what he leaves there is kept nowhere
@command
def usage():
  """See how much of each limit is used, when it resets, and which account answers."""
  show_view(show("usage") or "Accounts")
@command
def login(service: "service" = "", name=""):
  """Sign in to a model provider: ChatGPT, OpenRouter, or any with an API key."""
  show_view("Accounts")
  if service:
    lost = [a["name"] for a in his() if a["of"] == service and a not in ables()] * (not name and serving(service))  # a fault says /login SERVICE also where another account serves
    one("Accounts").begins(service, name or lost[0]) if name or lost else one("Accounts").adds(service)
@command
def logout(name: "account"):
  """Sign out of an account. Other programs stay signed in."""
  show_view("Accounts")
  those = [a for a in me.accounts if a["name"] == name]
  one("Accounts").signs_out(*those) if len(those) == 1 else notice(f"{len(those)} accounts are named {name}", "bad")
completes("service")(lambda word: [[name, f"{title}. {about}"] for name, title, about in services()])
completes("account")(lambda word: [[a["name"], a["of"]] for a in me.accounts])
