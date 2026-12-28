"""/usage and /login: what each account has left, and the sign-in in the same place."""
KNOWN = [["codex", "Your ChatGPT plan. The usual choice, which shows your limits"], ["chatgpt", "Your ChatGPT plan by the sign-in for open source tools. Shows no limits"], ["anthropic", "Claude with an Anthropic API key, billed by use"], ["openrouter", "Models of many providers with one account, billed by use"]]
WIDE = 24
wide = lambda name: (f"{name:<11}", "fills")
outside = lambda: {name: (title, kit) for name, title, kit in look("providers", "outside", every=60) or [] if kit.partition("/furb-")[2] not in me.kits}  # each program here that only a kit asks which he lacks
services = lambda: KNOWN + [[name, f"Your {title} on this machine, with the kit {kit.partition('/')[2]}"] for name, (title, kit) in outside().items()] + [[of, "another account beside yours"] for of in dict.fromkeys(a["of"] for a in me.accounts) if of not in dict(KNOWN) and of != "local"]  # of kits and his own

def quiet(a):
  """What stands at an account that tells no limits."""
  if a["of"] != "local": return "chatgpt.com/settings/usage shows its limits" if a["of"] == "chatgpt" else "limits unknown"
  return "a model server runs on this machine" if any(m.get("by") == a["name"] for m in given("models", 10) or []) else "no model server runs. Start Ollama, LM Studio or llama.cpp"

class Accounts(Sheet):
  title, empty, doing = "Accounts, used in this order", "No account yet", None  # doing: the sign-in that runs
  def rows(self):
    if d := self.doing: return [item("doing", ("Sign in at " + d.at, "bold"), below=[*[text(one) for one in ((d.page and d.says if self.field else d.says, "dim"), (d.page, "link", "link " + d.page)) if one[0]], ""])]
    made, model = [], view.talk.state.get("model", "") + "/"
    serves = max(((len(m["name"]), m.get("by")) for m in given("models", 10) or [] if model.startswith(m["name"] + "/")), default=(0, ""))[1]
    for a in me.accounts:
      made.append(item("", [(a["name"], "bold"), ("  " + a["of"] * (a["of"] != a["name"]) + "  " + a.get("who", ""), "faint")], ("in use here", "good") if a["name"] == serves else ""))
      does, name = [*[("enter", "sign in again", lambda a=a: self.begins(a["of"], a["name"]))] * (a["of"] != "local"), ("delete", "sign out", lambda a=a: self.asks(f"Sign out of {a['name']}?", lambda _: self.signs_out(a)))], f"{a['of']} {a['name']}"
      back = f"back at {clock(a['until'])}" if a.get("until") else ""
      if a.get("why") or not a["limits"]: made.append(item(name, (a.get("why") or quiet(a), "warn" if a.get("why") else "faint"), (back, "bold"), does))
      for limit, share, until in a["limits"]:
        full, look_ = round(min(share, 1) * WIDE), "bad" if share >= 1 else "warn" if share > 0.8 else "accent"
        if limit == "free reset": made.append(item(f"{name} {limit}", [wide(limit), (f"until {clock(until)}", "good")], does=does)); continue
        made.append(item(f"{name} {limit}", [wide(limit), ("━" * full, look_), ("━" * (WIDE - full), "line"), (f" {share:>4.0%} used", look_)], (f"new at {clock(until)}" if until else "", "faint"), does))
    return [*made, item("", ("Sign in", "bold")), *[item("at " + name, [wide(name), (about, "faint")], does=[("enter", "sign in", lambda name=name: self.adds(name))]) for name, about in services()],
      item("at", ("Any other service with an API key: type /login and its name, such as /login groq", "faint"))]
  def adds(self, service):
    if any(a["of"] == service and not a.get("why") for a in me.accounts): self.asks("A name for the account beside yours", lambda name: self.begins(service, name.strip()), text="")
    else: self.begins(service)
  def begins(self, service, name=""):
    if service in outside(): return takes(outside()[service][1])
    self.leaves()
    self.doing = d = types.SimpleNamespace(at=f"{service} {name}".strip(), key="", page="", says="Asking for the page")
    send("login", "", then=lambda value, why: self.came(d, value, why), service=service, name=name)
  def signs_out(self, a): send("login", "", then=lambda value, why: self.came(None, value, why), service=a["of"], name="-" + a["name"])
  def came(self, d, value, why):
    if self.doing is not d: return
    self.doing = self.field = None
    seen.clear()
    notice(value or f"not signed in: {why}", "good" if value else "bad", 30)
  def types(self, said):
    if not said.strip(): raise ValueError("nothing is typed, and esc gives the sign-in up")
    self.doing.says, self.doing.page = "One moment", ""
    send("types", "", of=self.doing.key, text=said)
  def leaves(self):
    d, self.doing, self.field = self.doing, None, None
    if d and d.key: send("types", "", of=d.key, text="")
  def ends(self): self.leaves() if self.doing else super().ends()

@press("takes", tip="click to read what it can do")
def takes(kit):
  """The same as his command, so its question stands at his input."""
  keys.on = ""
  run("await install({kit})", kit=kit)

@draws("begins")
def _(below): return [*(below() or []), *[text((f"Use the {title} on this machine", "accent"), lead="  ", on=f"takes {kit}", cut=True) for title, kit in outside().values()]]

@draws("account")
def _(below, a, wide):
  """The one row of an account with no limits: the press to sign in, or why it does not answer."""
  why = a.get("why") or ""
  if way := re.search(r"/login( [\w.-]*[\w-]){1,2}", why): return text(("not signed in", "warn"), right=("  /login", "accent") if wide >= 21 else None, on=f"orders {way[0]}", cut=True)
  if not a["limits"] and (why or a.get("who") not in (None, "", "billed by use")): return text((why, "warn") if why else ("limits unknown", "faint"), cut=True)

@on("signs")
def _(x):
  v = one("Accounts")
  if not v.doing: return
  v.doing.key = x["key"]
  if x["open"]: v.doing.page, v.doing.says = x["open"], x["says"]; do("open", x["open"])
  if x["asks"]: v.asks(x["asks"], v.types, text="")
@command
def usage():
  """See how much of each limit is used, which account serves, and when it resets."""
  show_view(show("usage") or "Accounts")
@command
def login(service: "service" = "", name=""):
  """Sign in with ChatGPT, OpenRouter or an API key."""
  show_view("Accounts")
  if service: one("Accounts").begins(service, name)
@command
def logout(name: "account"):
  """Sign out of an account. What another program keeps of it stays."""
  show_view("Accounts")
  for a in me.accounts:
    if a["name"] == name: return one("Accounts").signs_out(a)
  notice(f"no account is named {name}", "bad")
completes("service")(lambda word: services())
completes("account")(lambda word: [[a["name"], a["of"]] for a in me.accounts])
