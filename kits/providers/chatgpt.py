"""ChatGPT by a subscription: codex/<model>, or chatgpt/<model> with a `client` in its sign-in. AGENTS.md names the source of each field."""
import base64, contextlib, datetime, hashlib, json, os, re, time, urllib.error, urllib.parse, uuid
from openai import priced, provider, spent
from common import HOME, LONG, Fault, answers, broken, by_page, got, listed, lists, load, locked, opened, parted, private, proved, refusal, save, say, stream, tidy

KEEPS, STAND_IN = 0, os.environ.get("FURB_OPENAI_URL")
API, AUTH = (STAND_IN or "https://chatgpt.com") + "/backend-api", STAND_IN or "https://auth.openai.com"
CLIENT, VERSION, PORT = "app_EMoamEEZ73f0CkXaXp7hrann", "0.179.0", 1455  # those that OpenAI gave to the program codex
THEIRS, HIM = "~/.codex/auth.json", os.environ.get("FURB_OWNER")
OPEN, PLAN = (STAND_IN or "https://api.openai.com") + "/v1", "chatgpt.tokens.use.direct"
TOOL = {"type": "custom", "name": "furb", "description": "Runs your reply: one Python program, as the instructions say. Each reply is one call of it."}


def accounts(service, settings):
  if service == "chatgpt": return []
  mine = os.path.join(HOME, "keys", "codex.json")
  return [{"name": "codex", "login": {"file": mine if os.path.exists(mine) or not os.path.exists(os.path.expanduser(THEIRS)) else THEIRS}}]


def claims(token): return json.loads(base64.urlsafe_b64decode(token.split(".")[1] + "=="))  # what is too much of `=` is passed over


def whose(token): return claims(token)["https://api.openai.com/auth"]["chatgpt_account_id"]


def signed(path):
  """The sign-in of a file: that of furb, or that of the program codex, which alone renews its own."""
  held = load(path)
  try:
    access = held["tokens"]["access_token"]
    return {"access": access, "expires": claims(access)["exp"] * 1000, "account": whose(access)}
  except (KeyError, IndexError, TypeError, ValueError): return held if held.get("access") and isinstance(held.get("expires"), (int, float)) and {"client", "account"} & held.keys() else {}


def place(account): return (account.given.get("login") or {}).get("file") or os.path.join(HOME, "keys", "plan" if account.of == "chatgpt" else "", account.name + ".json")


def credential(account, refused=None):
  """The sign-in that serves now. One that ended, or that OpenAI refused, is renewed by one process, and the others take what it got."""
  path, way = os.path.expanduser(place(account)), "/login " + account.of + (" " + account.name) * (account.name != account.of)
  if "login" in account.given and "file" not in account.given["login"]: raise Fault("person", "the login of %s needs a file, as { file = \"~/.codex/auth.json\" }" % account.name)
  serves = lambda one: one and one["expires"] / 1000 > time.time() + 60 and one["access"] != refused
  if serves(held := signed(path)): return held
  if not held:
    try: why = os.stat(path) and "%s is there, and no sign-in to ChatGPT can be read in it. Mend it, or sign in anew: " % path
    except (FileNotFoundError, NotADirectoryError): why = "not signed in to ChatGPT. "
    except OSError as no: why = "furb may not read %s: %s. Mend it, or sign in anew: " % (path, no.strerror)
    raise Fault("person", why + way)
  with locked(os.path.splitext(path)[0]):
    if serves(held := signed(path)): return held
    if not held.get("refresh"): raise Fault("person", "the sign-in to ChatGPT has ended. " + way)
    try: return trades(path, held.get("client"), grant_type="refresh_token", refresh_token=held["refresh"])
    except urllib.error.HTTPError as no: raise Fault("person" if no.code in (400, 401, 403) else "busy", "OpenAI does not renew the sign-in (%d). %s" % (no.code, way))


def trades(path, client=None, nonce="", **fields):
  """Put what OpenAI gives for a code or a renewal into its file. Each serves once, so the disk has room for it before OpenAI is asked."""
  part = "%s.%d" % (path := os.path.realpath(os.path.expanduser(path)), os.getpid())
  url, more = ("/api/accounts/oauth/token", {"client_id": client, "resource": OPEN}) if client else ("/oauth/token", {"client_id": CLIENT})
  try:
    with private(part) as file:
      file.write(" " * 32768)
      file.flush()
      os.fsync(file.fileno())
      with opened(AUTH + url, urllib.parse.urlencode(dict(fields, **more)).encode(), {"Content-Type": "application/x-www-form-urlencoded"}, 20) as answer: new = json.load(answer)
      held = {"access": new["access_token"], "refresh": new.get("refresh_token") or fields.get("refresh_token"), "expires": int(time.time() + new["expires_in"]) * 1000, **({"client": client} if client else {"account": whose(new["access_token"])})}
      if nonce:  # OpenAI itself gave it by TLS, which stands for its signature: OpenID Connect Core, 3.1.3.7
        said = claims(new["id_token"])
        if [said["iss"], said["nonce"]] != ["https://auth.openai.com", nonce] or said["aud"] not in (client, [client]): raise Fault("refused", "that sign-in was not for furb")
        if PLAN not in new["scope"].split(): raise Fault("person", "furb got no leave to use your plan on that page")
      file.seek(0)
      json.dump(held, file)
      file.truncate()
    os.replace(part, path)
    return held
  finally:
    if os.path.exists(part): os.remove(part)


def heads(held): return {"Authorization": "Bearer " + held["access"], **({} if "client" in held else {"chatgpt-account-id": held["account"], "originator": "furb"})}


def base(held): return held.get("url") or OPEN if "client" in held else API + "/codex"


def begin(t, held=None):
  """All agents with the same instructions share one session, and the system text is the first message: OpenAI caches nothing else."""
  t.held, t.beside_it, session = held or credential(t.account, getattr(t.way, "refused", None)), "", hashlib.sha256(t.system.encode()).hexdigest()[:32]
  said = [name for _, read in t.turns for name, _ in read if name[:1] == "@"]
  if t.held.get("client") and said and said[-1] != HIM: raise Fault("refused", "%s said the last word, and OpenAI lets this plan answer %s alone. He can say it himself" % (said[-1], HIM))
  parts = lambda rows: [{"type": "input_text", "text": one} if isinstance(one, str) else {"type": "input_image", "image_url": "data:image/%s;base64,%s" % one} for one in t.pieces(rows)]
  said, heard = [{"type": "message", "role": "developer", "content": [{"type": "input_text", "text": t.system}]}], []
  for n, (words, read) in enumerate(t.turns):
    data, spoken = parted(read) if words else ([], read)
    if words:
      said += t.before(n).get("thought") or []
      said.append({"type": "custom_tool_call", "call_id": "call_%d" % n, "name": TOOL["name"], "input": words})
      said.append({"type": "custom_tool_call_output", "call_id": "call_%d" % n, "output": parts(data)})
    if spoken: said.append({"type": "message", "role": "user", "content": parts(spoken)})
    heard.append(said[-1].get("output") or said[-1]["content"])
  if held and "marks" not in t.without:  # by a key its cache finds only what ends at a mark or with a last message
    for one in said[0]["content"], *map(heard.__getitem__, t.heads.values()): one[-1]["prompt_cache_breakpoint"] = {"mode": "explicit"}
  body = {"model": t.name, "input": said, "tools": [TOOL], "tool_choice": "auto", "parallel_tool_calls": False, "store": False, "stream": True, "include": ["reasoning.encrypted_content"], "prompt_cache_key": session,
    "reasoning": dict({} if "summary" in t.without else {"summary": "auto"}, **{"effort": t.effort} if t.effort else {}), "text": {"format": {"type": "text"}, "verbosity": "low"}}
  more = {"session-id": session, "x-client-request-id": session, **({"session_id": session} if "client" in t.held else {"openai-beta": "responses=experimental"}), "Accept": "text/event-stream"}
  yield from stream(t, base(t.held) + "/responses", body, dict(heads(t.held), **more), lambda headers: limits(t.account, headers))


def hear(t, event):
  kind, answer = event.get("type") or "", event.get("response") or {}
  if kind == "response.created": yield "used", {"model": answer.get("model") or t.name}
  elif kind == "response.custom_tool_call_input.delta":
    t.beside_it = None
    yield "text", event["delta"]
  elif kind == "response.output_text.delta" and t.beside_it is not None: t.beside_it += event["delta"]  # words beside a call are no program
  elif kind == "response.output_item.done" and event["item"].get("type") == "reasoning" and event["item"].get("encrypted_content"): yield "thought", {key: event["item"][key] for key in ("type", "summary", "encrypted_content") if key in event["item"]}
  elif kind.startswith("response.reasoning"): yield "thinks", event.get("delta") if kind.endswith("_text.delta") else "\n\n" if kind.endswith("_summary_part.added") and event.get("summary_index") else ""
  elif kind in ("response.failed", "error"): raise broken({"error": answer.get("error") or event.get("error") or event})
  elif kind == "response.incomplete":
    why = (answer.get("incomplete_details") or {}).get("reason")
    raise Fault("too much", LONG) if why == "max_output_tokens" else Fault("refused", "it stopped: %s" % why)
  elif kind in ("response.completed", "response.done"):
    if t.beside_it: yield "text", t.beside_it
    yield "used", spent(answer.get("usage") or {}, "input_tokens", "output_tokens")
    yield "end", None


def refuses(t, status, body, headers):
  limits(t.account, headers)
  if status == 401 and not hasattr(t.way, "refused"): t.way.refused = t.held["access"]  # another process renewed it, or this one does
  elif status == 400 and "thought" not in t.without and re.search("encrypted|reasoning", body): t.without.add("thought")  # another account
  elif status == 401: return Fault("person", "OpenAI refuses the sign-in")
  else: return refusal(status, body, headers)


def limits(account, headers):
  """Each answer says how much of each limit is used."""
  keeps_limits(account, [[headers.get("x-codex-%s-%s" % (which, key)) for key in ("used-percent", "window-minutes", "reset-at", "reset-after-seconds")] for which in ("primary", "secondary")])


def keeps_limits(account, told):
  windows = {}
  for used, minutes, resets, after in told:
    hours = int(minutes or 0) // 60  # a plan with one limit names the other with 0 minutes
    if used is not None and hours and (resets or after): windows["%d h" % hours if hours < 24 else "week" if hours == 168 else "%d days" % (hours // 24)] = float(used) / 100, float(resets or time.time() + float(after))
  if windows: account.learns(limits=windows, resets=max(end for _, end in windows.values()))


def looks(account):
  """The models of the account, what is left, and until when each free reset stands that he has not used. A person alone uses one up."""
  held, known, costs = credential(account), listed(account.of), {}
  said = got(base(held) + "/models" + ("" if "client" in held else "?client_version=" + VERSION), heads=heads(held))["models"]
  if any(not (known.get(one["slug"]) or {}).get("price") for one in said) and time.time() - account.known().get("priced", 0) > 86400:
    tidy(lambda: costs.update(provider("openai")["models"]))
    account.learns(priced=time.time())
  lists(account.of, {one["slug"]: {"reads": (one.get("context_window") or one.get("max_context_window") or 0) * (one.get("effective_context_window_percent") or 95) // 100 or None,
    "efforts": [level["effort"] for level in one.get("supported_reasoning_levels") or []], "effort": one.get("default_reasoning_level"), "takes": one.get("input_modalities") or ["image"], "price": priced(costs.get(one["slug"]) or {}) or (known.get(one["slug"]) or {}).get("price")} for one in said if one.get("visibility") == "list"})
  if "client" not in held:
    plan = got(API + "/wham/usage", heads=heads(held)).get("rate_limit") or {}
    keeps_limits(account, [[one.get("used_percent"), (one.get("limit_window_seconds") or 0) / 60, one.get("reset_at"), one.get("reset_after_seconds")] for one in (plan.get("primary_window") or {}, plan.get("secondary_window") or {})])
    if plan.get("allowed"): account.answers(time.time(), "")  # a limit that OpenAI lifted before its day
  free = [] if "client" in held else [one.get("expires_at") for one in got(API + "/wham/rate-limit-reset-credits", heads=heads(held)).get("credits") or [] if one["status"] == "available"]
  account.learns(looked=time.time(), who="your ChatGPT plan", whose=held.get("account"), free=sorted(datetime.datetime.fromisoformat(end.replace("Z", "+00:00")).timestamp() for end in free if end))


def tends(t):
  if t.account.stale(3600): looks(t.account)


def models(account, settings):
  credential(account)
  if account.stale(600):
    try: looks(account)
    except (OSError, KeyError):
      if not listed(account.of): raise
  return listed(account.of)


def joins(account, settings):
  """Sign in as an open tool. Its terms want his yes for work without him, and one account."""
  others = [one["name"] for one in settings["accounts"] if one["of"] == "chatgpt" and one["name"] != account.name and not one.get("off")]
  if others: raise Fault("person", "OpenAI lets furb use one account this way, and that is %s" % others[0])
  say(says="OpenAI wants your yes: may furb's agents use your plan while you are away too? Your browser opens next. Esc says no.")
  if answers("Enter yes to allow it").lower() != "yes": raise Fault("person", "without your yes furb does not use your plan this way")
  host = load(file := os.path.join(HOME, "host.json")) or {"id": "urn:uuid:%s" % uuid.uuid4()}
  save(file, dict(host, client=None))
  who = {"client_id": host["client"]} if host.get("client") else {"client_id": "dynamic_agent_client", "agent_name_hint": "furb"}
  words, gives = by_page(lambda asks: AUTH + "/api/accounts/authorize?" + urllib.parse.urlencode(dict(asks, **who, ext_agent_host_id=host["id"], nonce=asks["code_challenge"], scope="openid profile email offline_access resource.invoke " + PLAN, resource=OPEN)), host="127.0.0.1")
  client = words.get("client_id") or host.get("client")
  trades(place(account), client, proved(gives["code_verifier"]), **gives)
  save(file, dict(host, client=client))
  return place(account)


def by_code():
  """OpenAI leads back to this machine alone, so on another device he writes a code."""
  with contextlib.suppress(OSError, LookupError, ValueError):  # who may not do so has the address of the page
    one = got(AUTH + "/api/accounts/deviceauth/usercode", {"client_id": CLIENT})
    yield "On another device, open %s/codex/device and enter %s" % (AUTH, one["user_code"])
    while True:
      time.sleep(float(one["interval"]))
      with contextlib.suppress(OSError, ValueError):  # until he did, it refuses, and a network that is away comes back
        two = got(AUTH + "/api/accounts/deviceauth/token", {name: one[name] for name in ("device_auth_id", "user_code")})
        return (yield {"grant_type": "authorization_code", "code": two["authorization_code"], "code_verifier": two["code_verifier"], "redirect_uri": AUTH + "/deviceauth/callback"})


def login(name, account, settings):
  if account.of == "chatgpt": return dict(account.given, login={"file": joins(account, settings)})
  path = place(account) if place(account) != THEIRS else os.path.join(HOME, "keys", name + ".json")  # that of codex itself stays as it is
  trades(path, **by_page(lambda asks: AUTH + "/oauth/authorize?" + urllib.parse.urlencode(dict(asks, client_id=CLIENT, scope="openid profile email offline_access", id_token_add_organizations="true", codex_cli_simplified_flow="true", originator="furb")), PORT, other=by_code())[1])
  return dict(account.given, login={"file": path})


def first():
  """The model and the effort that a person had set in the program codex."""
  try:
    with open(os.path.join(os.path.expanduser(os.environ.get("CODEX_HOME") or "~/.codex"), "config.toml"), encoding="utf-8") as file: text = file.read()
    try:
      try: import tomllib
      except ImportError: __import__("site").main(); from pip._vendor import tomli as tomllib  # before 3.11, with no site
      kept = tomllib.loads(text)
    except (ImportError, ValueError): kept = dict(re.findall(r'(?m)^(model|model_reasoning_effort)\s*=\s*"([^"]+)"', text.split("\n[")[0]))  # no pip either, or a file half written: the form that Codex itself writes
  except (OSError, ValueError): return ""
  return "/".join(filter(None, ("codex", kept["model"], kept.get("model_reasoning_effort")))) if kept.get("model") in listed("codex") else ""


def cheap(names):
  prices = {of + "/" + name: one.get("price") or [9e9] for of in ("codex", "chatgpt") for name, one in listed(of).items()}
  return min((name for name in names if name in prices), key=prices.get)
