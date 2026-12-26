"""The models of a ChatGPT subscription. The source of truth for each address and field of codex/<model> is the open program codex: github.com/openai/codex. That of chatgpt/<model>, whose sign-in holds a `client`, is developers.openai.com/siwc/token-sharing-open-source."""
import base64, datetime, hashlib, json, os, re, time, urllib.error, urllib.parse, urllib.request, uuid
from openai import priced, provider
from common import HOME, LOST, Fault, answers, by_page, got, listed, lists, load, locked, parted, proved, refusal, save, stream, touched

KEEPS = 0
STAND_IN = os.environ.get("FURB_OPENAI_URL")
API, AUTH = (STAND_IN or "https://chatgpt.com") + "/backend-api", STAND_IN or "https://auth.openai.com"
CLIENT, VERSION, PORT = "app_EMoamEEZ73f0CkXaXp7hrann", "0.179.0", 1455  # those that OpenAI gave to the program codex
THEIRS = "~/.codex/auth.json"
OPEN, PLAN = (STAND_IN or "https://api.openai.com") + "/v1", "chatgpt.tokens.use.direct"
HIM = "@" + os.environ.get("USER", "owner")  # as the daemon names him
# These models are trained to act by a call. Asked for a program as text, 7 of 16 first replies of gpt-6-luna gave none, and as a call 1 of 16.
TOOL = {"type": "custom", "name": "furb", "description": "Runs your reply: one Python program, as the instructions say. Each reply is one call of it."}


def accounts(service, settings):
  if service == "chatgpt": return []
  mine = os.path.join(HOME, "keys", "chatgpt.json")
  return [{"name": "chatgpt", "login": {"file": mine if os.path.exists(mine) or not os.path.exists(os.path.expanduser(THEIRS)) else THEIRS}}]


def claims(token):
  part = token.split(".")[1]
  return json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))


def signed(path):
  """The sign-in of a file: that of furb, or that of the program codex, which alone renews its own."""
  held = load(path)
  try:
    access = held["tokens"]["access_token"]
    return {"access": access, "expires": claims(access)["exp"] * 1000, "account": claims(access)["https://api.openai.com/auth"]["chatgpt_account_id"]}
  except (KeyError, IndexError, TypeError, ValueError): return held if "access" in held else {}


def place(account): return (account.given.get("login") or {}).get("file") or os.path.join(HOME, "keys", "plan" if account.of == "chatgpt" else "", account.name + ".json")


def credential(account, refused=None):
  """The sign-in that serves now. One that ended, or that OpenAI refused, is renewed by one process, and the others take what it got."""
  path, way = os.path.expanduser(place(account)), "/login %s %s" % (account.of, account.name)
  serves = lambda one: one and one["expires"] / 1000 > time.time() + 60 and one["access"] != refused
  held = signed(path)
  if serves(held): return held
  if not held: raise Fault("person", "nobody is signed in to ChatGPT there. " + way)
  with locked(os.path.splitext(path)[0]):
    held = signed(path)
    if serves(held): return held
    if not held.get("refresh"): raise Fault("person", "the sign-in to ChatGPT has ended. " + way)
    try: return trades(path, held.get("client"), grant_type="refresh_token", refresh_token=held["refresh"])
    except urllib.error.HTTPError as no: raise Fault("person" if no.code in (400, 401, 403) else "busy", "OpenAI does not renew the sign-in (%d). %s" % (no.code, way))


def trades(path, client=None, nonce="", **fields):
  """Put what OpenAI gives for a code, or for what renews a sign-in, into its file. That serves once, so it has its room on the disk before OpenAI is asked: one that could not be kept signed a person out for good."""
  part = "%s.%d" % (os.path.realpath(path), os.getpid())
  url, more = ("/api/accounts/oauth/token", {"client_id": client, "resource": OPEN}) if client else ("/oauth/token", {"client_id": CLIENT})
  os.makedirs(os.path.dirname(part), mode=0o700, exist_ok=True)
  try:
    with open(os.open(part, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as file:
      file.write(" " * 32768)
      file.flush()
      os.fsync(file.fileno())
      with urllib.request.urlopen(urllib.request.Request(AUTH + url, urllib.parse.urlencode(dict(fields, **more)).encode()), timeout=20) as answer: new = json.load(answer)
      held = {"access": new["access_token"], "refresh": new.get("refresh_token") or fields.get("refresh_token"), "expires": int(time.time() + new["expires_in"]) * 1000, **({"client": client} if client else {"account": claims(new["access_token"])["https://api.openai.com/auth"]["chatgpt_account_id"]})}
      if nonce:  # OpenAI itself gave it by TLS, which stands for its signature: OpenID Connect Core, 3.1.3.7
        said = claims(new["id_token"])
        if [said["iss"], said["nonce"]] != ["https://auth.openai.com", nonce] or said["aud"] not in (client, [client]): raise Fault("refused", "that sign-in was not for furb")
        if PLAN not in new["scope"].split(): raise Fault("person", "furb got no leave to use your plan on that page")
      file.seek(0)
      json.dump(held, file)
      file.truncate()
    os.replace(part, os.path.realpath(path))
    return held
  finally:
    if os.path.exists(part): os.remove(part)


def heads(held): return {"Authorization": "Bearer " + held["access"], "User-Agent": "furb", **({} if "client" in held else {"chatgpt-account-id": held["account"], "originator": "furb"})}


def base(held): return held.get("url") or OPEN if "client" in held else API + "/codex"


def begin(t, held=None):
  """All agents with the same instructions share one session, since OpenAI looks for its cache there alone. The system text is the first message: in the field `instructions` gpt-6.3-astra read none of it from the cache."""
  t.held, t.beside_it, session = held or credential(t.account, getattr(t.way, "refused", None)), "", hashlib.sha256(t.system.encode()).hexdigest()[:32]
  said = [name for _, read in t.turns for name, _ in read if name[:1] == "@"]
  if t.held.get("client") and said and said[-1] != HIM: raise Fault("refused", "%s said the last word, and OpenAI lets this plan answer %s alone. He can say it himself, or take another model by /model" % (said[-1], HIM))
  parts = lambda rows: [{"type": "input_text", "text": one} if isinstance(one, str) else {"type": "input_image", "image_url": "data:image/%s;base64,%s" % one} for one in t.pieces(rows)]
  said = [{"type": "message", "role": "developer", "content": [{"type": "input_text", "text": t.system}]}]
  for n, (words, read) in enumerate(t.turns):
    data, spoken = parted(read) if words else ([], read)
    if words:
      said += t.before(n).get("thought") or []
      said.append({"type": "custom_tool_call", "call_id": "call_%d" % n, "name": TOOL["name"], "input": words})
      said.append({"type": "custom_tool_call_output", "call_id": "call_%d" % n, "output": parts(data)})
    if spoken: said.append({"type": "message", "role": "user", "content": parts(spoken)})
  if held and "marks" not in t.way.without:  # by a key its cache finds only what ends at a mark or with a last message, and new agents share the system text and the row `first`
    for one in [one for one in said if "role" in one][:2]: one["content"][0]["prompt_cache_breakpoint"] = {"mode": "explicit"}
  body = {"model": t.name, "input": said, "tools": [TOOL], "tool_choice": "auto", "parallel_tool_calls": False, "store": False, "stream": True, "include": ["reasoning.encrypted_content"], "prompt_cache_key": session,
    "reasoning": dict({} if "summary" in t.way.without else {"summary": "auto"}, **{"effort": t.effort} if t.effort else {}), "text": {"format": {"type": "text"}, "verbosity": "low"}}
  more = {"session-id": session, "x-client-request-id": session, **({"session_id": session} if "client" in t.held else {"openai-beta": "responses=experimental"}), "Accept": "text/event-stream", "Content-Type": "application/json"}
  yield from stream(t, urllib.request.Request(base(t.held) + "/responses", json.dumps(body).encode(), dict(heads(t.held), **more)), lambda headers: limits(t.account, headers))


def hear(t, event):
  kind, answer = event.get("type") or "", event.get("response") or {}
  if kind == "response.created": yield "used", {"model": answer.get("model") or t.name}
  elif kind == "response.custom_tool_call_input.delta":
    t.beside_it = None
    yield "text", event["delta"]
  elif kind == "response.output_text.delta" and t.beside_it is not None: t.beside_it += event["delta"]  # words beside a call are no program, and they are one when no call comes
  elif kind == "response.output_item.done" and event["item"].get("type") == "reasoning" and event["item"].get("encrypted_content"): yield "thought", {key: event["item"][key] for key in ("type", "summary", "encrypted_content") if key in event["item"]}
  elif kind.startswith("response.reasoning"): yield "thinks", event.get("delta") if kind.endswith("_text.delta") else "\n\n" if kind.endswith("_summary_part.added") and event.get("summary_index") else ""
  elif kind in ("response.failed", "error"): raise refusal(500, json.dumps({"error": answer.get("error") or event.get("error") or event}))
  elif kind == "response.incomplete":
    why = (answer.get("incomplete_details") or {}).get("reason")
    raise Fault("too much", "it was longer than the model may write") if why == "max_output_tokens" else Fault("refused", "it stopped: %s" % why)
  elif kind in ("response.completed", "response.done"):
    used = answer.get("usage") or {}
    details = used.get("input_tokens_details") or {}
    read, written = details.get("cached_tokens") or 0, details.get("cache_write_tokens") or 0
    if t.beside_it: yield "text", t.beside_it
    yield "used", {"read": read, "written": written, "new": (used.get("input_tokens") or 0) - read - written, "out": used.get("output_tokens") or 0}
    yield "end", None


def refuses(t, status, body, headers):
  limits(t.account, headers)
  if status == 401 and not hasattr(t.way, "refused"): t.way.refused = t.held["access"]  # another process may have renewed it, or this one does
  elif status == 400 and "thought" not in t.way.without and re.search("encrypted|reasoning", body): t.way.without.add("thought")  # what another account thought is no use here
  elif status == 401: return Fault("person", "OpenAI refuses the sign-in. /login %s %s" % (t.account.of, t.account.name))
  else: return refusal(status, body, headers)


def limits(account, headers):
  """Each answer says how much of each limit is used."""
  windows = {}
  for which in "primary", "secondary":
    used, minutes, resets, after = (headers.get("x-codex-%s-%s" % (which, key)) for key in ("used-percent", "window-minutes", "reset-at", "reset-after-seconds"))
    hours = int(minutes or 0) // 60  # a plan with one limit names the other with 0 minutes
    if used and hours and (resets or after): windows["%d h" % hours if hours < 24 else "week" if hours == 168 else "%d days" % (hours // 24)] = float(used) / 100, float(resets or time.time() + float(after))
  if windows:
    with account.changes() as known: known.update(limits=windows, resets=max(end for _, end in windows.values()))


def looks(account):
  """The models of the account, and until when each free reset stands that he has not used. A person alone uses one up."""
  held, known, costs = credential(account), listed(account.of), {}
  said = got(base(held) + "/models" + ("" if "client" in held else "?client_version=" + VERSION), heads=heads(held))["models"]
  if any(not (known.get(one["slug"]) or {}).get("price") for one in said) and time.time() - account.known().get("priced", 0) > 86400:
    try: costs = provider("openai")["models"]
    except (*LOST, ValueError, KeyError): pass
    with account.changes() as kept: kept.update(priced=time.time())
  lists(account.of, {one["slug"]: {"reads": (one.get("context_window") or one.get("max_context_window") or 0) * (one.get("effective_context_window_percent") or 95) // 100 or None,
    "efforts": [level["effort"] for level in one.get("supported_reasoning_levels") or []], "takes": one.get("input_modalities") or ["image"], "price": priced(costs.get(one["slug"]) or {}) or (known.get(one["slug"]) or {}).get("price")} for one in said if one.get("visibility") == "list"})
  free = [] if "client" in held else [one.get("expires_at") for one in got(API + "/wham/rate-limit-reset-credits", heads=heads(held)).get("credits") or [] if one["status"] == "available"]
  with account.changes() as known: known.update(looked=time.time(), who="your subscription", free=sorted(datetime.datetime.fromisoformat(end.replace("Z", "+00:00")).timestamp() for end in free if end))


def tends(t):
  if time.time() - t.account.known().get("looked", 0) > 3600: looks(t.account)


def models(account, settings):
  credential(account)
  if time.time() - account.known().get("looked", 0) > 600:
    try: looks(account)
    except (*LOST, KeyError):
      if not listed(account.of): raise
  return listed(account.of)


def joins(account, settings):
  """Sign in by the way for open tools. Its terms want his yes for work without him and one account of his: openai.com/policies/sign-in-with-chatgpt-terms."""
  others = [one["name"] for one in settings["accounts"] if one.get("of", one["name"]) == "chatgpt" and one["name"] != account.name]
  if others: raise Fault("person", "OpenAI lets furb use one account this way, and that is %s" % others[0])
  if answers("furb asks ChatGPT for its agents while you are away too, such as at night. Write yes to allow that").lower() != "yes": raise Fault("person", "without your yes furb does not use your plan this way")
  file = os.path.join(HOME, "host.json")
  host = load(file) or {"id": "urn:uuid:%s" % uuid.uuid4()}
  save(file, dict(host, client=None))  # one registration serves each sign-in, since the limit that he gives furb at ChatGPT hangs on it, but none that did not end well
  who = {"client_id": host["client"]} if host.get("client") else {"client_id": "dynamic_agent_client", "agent_name_hint": "furb"}
  page = lambda back, state, challenge: AUTH + "/api/accounts/authorize?" + urllib.parse.urlencode(dict(who, ext_agent_host_id=host["id"], response_type="code", redirect_uri=back,
    scope="openid profile email offline_access resource.invoke " + PLAN, resource=OPEN, state=state, nonce=challenge, code_challenge=challenge, code_challenge_method="S256"))
  words, proof, back = by_page(page, host="127.0.0.1")
  client = words.get("client_id") or host.get("client")
  trades(os.path.expanduser(place(account)), client, proved(proof), grant_type="authorization_code", code=words["code"], code_verifier=proof, redirect_uri=back)
  save(file, dict(host, client=client))
  return place(account)


def login(name, account, settings):
  if account.of == "chatgpt": return dict(account.given, login={"file": joins(account, settings)})
  path = place(account)
  path = os.path.join(HOME, "keys", name + ".json") if path == THEIRS else path  # that of the program codex stays as it is
  page = lambda back, state, challenge: AUTH + "/oauth/authorize?" + urllib.parse.urlencode({"response_type": "code", "client_id": CLIENT, "redirect_uri": back, "scope": "openid profile email offline_access",
    "code_challenge": challenge, "code_challenge_method": "S256", "state": state, "id_token_add_organizations": "true", "codex_cli_simplified_flow": "true", "originator": "furb"})
  words, proof, back = by_page(page, PORT)
  trades(os.path.expanduser(path), grant_type="authorization_code", code=words["code"], code_verifier=proof, redirect_uri=back)
  return dict(account.given, login={"file": path})


def first():
  """The model and the effort that a person had set in the program codex."""
  try:
    with open(os.path.join(os.path.expanduser(os.environ.get("CODEX_HOME") or "~/.codex"), "config.toml")) as file: kept = dict(re.findall(r'(?m)^(model|model_reasoning_effort)\s*=\s*"([^"]+)"', file.read().split("\n[")[0]))
  except OSError: return ""
  return "/".join(filter(None, ("codex", kept["model"], kept.get("model_reasoning_effort")))) if kept.get("model") in listed("codex") else ""


def cheap(names):
  prices = {of: listed(of) for of in ("codex", "chatgpt")}
  return min((name for name in names if name.partition("/")[0] in prices), key=lambda name: (prices[name.partition("/")[0]].get(name.partition("/")[2]) or {}).get("price") or [9e9])
