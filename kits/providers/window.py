"""/usage and /login: what each account has left, and the sign-in in the same place."""
KNOWN = [["codex", "Your ChatGPT plan. The usual choice, which shows your limits"], ["chatgpt", "Your ChatGPT plan by the sign-in for open source tools. Shows no limits"], ["anthropic", "Claude with an Anthropic API key, billed by use"], ["openrouter", "Models of many providers with one account, billed by use"]]
WIDE = 24
wide = lambda name: (f"{name:<11}", "fills")
outside = lambda: {name: (title, kit) for name, title, kit in look("providers", "outside", every=60) or [] if kit.partition("/furb-")[2] not in me.kits}  # programs of this machine whose kit he lacks
services = lambda: KNOWN + [[name, f"Your {title} on this machine, with the kit {kit.partition('/')[2]}"] for name, (title, kit) in outside().items()] + [[of, "another account beside yours"] for of in dict.fromkeys(a["of"] for a in me.accounts) if of not in dict(KNOWN) and of != "local"]

QUIET = {"chatgpt": "chatgpt.com/settings/usage shows its limits", "local": "the models of Ollama, LM Studio or llama.cpp while one runs here"}  # what tells no limits

class Accounts(Sheet):
  title, empty, doing = "Accounts, used in this order", "No account yet", None  # doing: the sign-in that runs
  def rows(self):
    if d := self.doing: return [item("doing", ("Sign in at " + d.at, "bold"), below=[*[text(one) for one in ((d.page and d.says if self.field else d.says, "dim"), (d.page, "link", "link " + d.page)) if one[0]], ""])]
    made, own = [], serves()
    for a in his():
      made.append(item("", [(a["name"], "bold"), ("  " + a["of"] * (a["of"] != a["name"]) + "  " + a.get("who", ""), "faint")], ("in use here", "good") if a["name"] == own else ""))
      does, name = [*[("enter", "sign in again", lambda a=a: self.begins(a["of"], a["name"]))] * (a["of"] != "local"), ("delete", "sign out", lambda a=a: self.asks(f"Sign out of {a['name']}?", lambda _: self.signs_out(a)))], f"{a['of']} {a['name']}"
      if (why := a.get("why")) or not a["limits"]: made.append(item(name, (why or QUIET.get(a["of"], "limits unknown"), "warn" if why else "faint"), (f"back at {clock(a['until'])}" if a.get("until") else "", "bold"), does))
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
    self.at = "at " + d.at.split()[0] if d and why else ""  # enter tries it again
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

def serves():  # the account that answers here
  model = view.talk.state.get("model", "") + "/"
  return max(((len(m["name"]), m.get("by") or "") for m in given("models", 10) or [] if model.startswith(m["name"] + "/")), default=(0, ""))[1]
def his():
  """The accounts that answer or that he set up. Any other stands only where he signs in."""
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
