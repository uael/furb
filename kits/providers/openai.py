"""Each service that speaks as OpenAI does, as <service>/<model>: OpenRouter, those that a key is enough for, one that a person names with its url, and as local/<model> what Ollama, LM Studio or llama.cpp has on this machine, or <machine>/<model> on another one of his."""
import hashlib, json, os, re, shlex, subprocess, sys, time, urllib.parse
from common import Account, Fault, HOME, LONG, answers, broken, by_page, got, keyed, listed, lists, parted, refusal, save, secret, side_by_side, stands, stream, theirs

KEEPS = 0
# The address of each, the variable of its key and the page that gives one, by its documents.
SERVICES = {name: more for name, *more in map(str.split, """
openrouter https://openrouter.ai/api/v1 OPENROUTER_API_KEY openrouter.ai/settings/keys
openai https://api.openai.com/v1 OPENAI_API_KEY platform.openai.com/api-keys
anthropic https://api.anthropic.com/v1 ANTHROPIC_API_KEY console.anthropic.com/settings/keys
gemini https://generativelanguage.googleapis.com/v1beta/openai GEMINI_API_KEY aistudio.google.com/apikey
groq https://api.groq.com/openai/v1 GROQ_API_KEY console.groq.com/keys
xai https://api.grok.com/v1 XAI_API_KEY console.x.ai/team/default/api-keys
mistral https://api.mistral.ai/v1 MISTRAL_API_KEY console.mistral.ai/api-keys
together https://api.together.ai/v1 TOGETHER_API_KEY api.together.ai/settings/api-keys
zai https://api.z.ai/api/paas/v4 ZAI_API_KEY z.ai/manage-apikey/apikey-list
cerebras https://api.cerebras.ai/v1 CEREBRAS_API_KEY cloud.cerebras.ai
deepinfra https://api.deepinfra.com/v1/openai DEEPINFRA_API_KEY deepinfra.com/dash/keys
minimax https://api.minimax.io/v1 MINIMAX_API_KEY platform.minimax.io/console/keys
vercel https://ai-gateway.vercel.sh/v1 AI_GATEWAY_API_KEY vercel.com/dashboard/ai-gateway
cohere https://api.cohere.ai/compatibility/v1 COHERE_API_KEY dashboard.cohere.com/api-keys
perplexity https://api.perplexity.ai PERPLEXITY_API_KEY console.perplexity.ai/project/keys
google https://generativelanguage.googleapis.com/v1beta/openai - aistudio.google.com/apikey
togetherai https://api.together.ai/v1 - api.together.ai/settings/api-keys
azure https://$RESOURCE.openai.azure.com/openai/v1 - ai.azure.com
amazon-bedrock https://bedrock-mantle.$REGION.api.aws/v1 - console.aws.amazon.com/bedrock
""".strip().splitlines())}
NONSENSE = (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError)  # what a port with no server of models comes to
LEAST = 16384  # tokens that an agent needs to begin and to go on
# Where each server of this machine says how much a model reads now, and what gives it more. A name of None is each model.
KINDS = {
  "Ollama": ("/api/ps", lambda said: {one["name"]: one["context_length"] for one in said["models"]}, "Set OLLAMA_CONTEXT_LENGTH=64000 for Ollama and start it again"),
  "LM Studio": ("/api/v1/models", lambda said: {one["key"]: one["loaded_instances"][0]["config"]["context_length"] for one in said["models"] if one["loaded_instances"]}, "Load it in LM Studio with a longer context"),
  "llama.cpp": ("/props", lambda said: {None: said["default_generation_settings"]["n_ctx"]}, "Start llama.cpp with --ctx-size 64000")}
TOOL = {"type": "function", "function": {"name": "python", "description": "Runs your reply, which is one Python program.", "parameters": {
  "type": "object", "properties": {"program": {"type": "string", "description": "The whole program"}}, "required": ["program"]}}}
# The part of a JSON string that can be decoded before the rest arrives: it ends before its quote, a cut escape or half of a pair.
WHOLE = re.compile(r'(?:[^"\\]|\\[^u]|\\u(?![dD][89abAB])[0-9a-fA-F]{4}|\\u[dD][89abAB]..\\u[0-9a-fA-F]{4})*')


def here(): return [name for name, (_, variable, _) in SERVICES.items() if os.environ.get(variable)] + ["local"]


def machines(settings):
  """Those that can lend. One whose name differs from that of a provider or of one before it in signs alone would share its list."""
  makers = (os.path.basename(one["path"])[:-3] for one in settings.get("makers") or ())
  had = {stands(one): None for one in (*SERVICES, "local", "codex", "chatgpt", *makers, *(one["of"] for one in settings["accounts"]))}
  return [at for at in settings.get("machines") or [] if had.setdefault(stands(at), at) == at]


def accounts(service, settings): return [{"name": service}] * (service in here()) or [{"name": at, "at": at} for at in machines(settings) if at == service]


def where(account, settings, name=""):
  """The address of a service and its key. The key of a variable goes to its own service alone."""
  given, (url, variable, _) = account.given, SERVICES.get(account.of) or ("", "", "")
  if account.of == "local" and not given.get("url") or "at" in given:
    url = loaded(name, settings, given.get("at", ""))
    return url + "/v1", heads(int(url.rpartition(":")[2])).get("Authorization", "")[7:] if "at" not in given else ""
  if not given.get("url") and (not url or "$" in url): raise Fault("person", f"{account.of} has no address. /login {account.of} finds one")
  try: key = secret(given["key"]) if "key" in given else secret({"env": variable}) if not given.get("url") else ""
  except Fault as no: raise Fault("person", "%s has no key: %s. /login %s" % (account.name, no, account.of))
  return (given.get("url") or url).rstrip("/"), key


def servers(settings):
  """The models of this machine by name: address, kind of server and what each reads now. The first port that has a name counts."""
  found = {}

  def look(port):
    url, kind, reads, key = "http://127.0.0.1:%d" % port, "A server", {}, heads(port)
    try: names = [one["id"] for one in got(url + "/v1/models", heads=key, timeout=1)["data"] or [] if "embed" not in one["id"].lower()]
    except NONSENSE as no:
      if getattr(no, "code", 0) == 401 and not key: found[port] = {"": {"url": url, "reads": None}}
      return
    for name, (path, how, _) in KINDS.items():
      try:
        kind, reads = name, how(got(url + path, heads=key, timeout=1))
        break
      except NONSENSE: pass
    found[port] = {name: {"url": url, "kind": kind, "reads": reads.get(name, reads.get(None))} for name in names}
  ports = [*dict.fromkeys([*settings["ports"], *keyed_ports()])]
  if keyed_ports(): links()
  side_by_side(look, ports, 3)
  return {name: one for port in reversed(ports) for name, one in found.get(port, {}).items()}


def unlocked(found, at=""):
  """The models alone. With none, a server that wants a key says what to type."""
  locked = found.pop("", None)
  if locked and not found:
    port = locked["url"].rpartition(":")[2]
    raise Fault("person", "its server on port %s wants a key. /login local %s%s" % (port, port, at and " on " + at))
  return found


def keyfile(port): return os.path.join(HOME, "keys", "port-%d" % port)
def heads(port): return {"Authorization": "Bearer " + secret({"file": keyfile(port)})} if os.path.exists(keyfile(port)) else {}


def keyed_ports():
  """The ports of this machine for which he gave a key."""
  try: return [int(one[5:]) for one in os.listdir(os.path.join(HOME, "keys")) if one.startswith("port-")]
  except FileNotFoundError: return []


def links():
  """What `furb carries` runs for a keyed port finds this kit by a link, which follows each update."""
  link, here_ = os.path.join(HOME, "kit"), os.path.dirname(os.path.abspath(__file__))
  if not os.path.islink(link) or os.readlink(link) != here_:
    os.symlink(here_, part := "%s.%d" % (link, os.getpid()))
    os.replace(part, link)


def unlocks(name):
  """Take the key of the server on a port of this machine, or take it back with -PORT."""
  port = int(name.lstrip("-"))
  way, kept = os.path.join(os.path.dirname(HOME), "ports", str(port)), keyfile(port)
  def gone():
    for one in way, kept:
      if os.path.lexists(one): os.remove(one)
  if name[:1] == "-": gone(); return "port %d has no key any more" % port
  if not (key := answers("The key of the server on port %d, or the file that holds it" % port)): raise Fault("person", "no key was given")
  gone()
  os.makedirs(os.path.dirname(kept), 0o700, True)
  if os.path.isfile(path := os.path.expanduser(key)): os.symlink(os.path.abspath(path), kept)
  else: save(kept, key)
  try: got("http://127.0.0.1:%d/v1/models" % port, heads=heads(port))
  except NONSENSE as no:
    gone()
    raise Fault("person", "the server on port %d does not list its models with this key: %s" % (port, no))
  links()
  os.makedirs(os.path.dirname(way), 0o700, True)
  save(way, "#!/bin/sh\nFURB_HOME=%s exec python3 -BS %s relay %d\n" % (shlex.quote(os.path.dirname(HOME)), shlex.quote(os.path.join(HOME, "kit", "start.py")), port))
  os.chmod(way, 0o700)
  return "the server on port %d is used with its key, here and by your other machines" % port


def relay(port):
  """One request of another machine of his, with the key added here, so it never leaves. A stop ends stdin, and this with it."""
  import socket, threading
  head = b""
  while b"\r\n\r\n" not in head:
    if not (more := os.read(0, 65536)): return
    head += more
  head, rest = head.split(b"\r\n\r\n", 1)
  first, *lines = head.split(b"\r\n")
  lines = ["%s: %s" % one for one in heads(port).items()] + [line.decode("latin-1") for line in lines if not line.lower().startswith(b"authorization:")]
  its = socket.create_connection(("127.0.0.1", port))
  its.sendall(b"\r\n".join([first, *(line.encode("latin-1") for line in lines), b"", rest]))
  def back():
    while more := its.recv(65536):
      while more: more = more[os.write(1, more):]
    os._exit(0)
  threading.Thread(target=back, daemon=True).start()
  while more := os.read(0, 65536): its.sendall(more)


def lent(at):
  """The same of another machine of his, by the furb there, or None when it lends none."""
  with subprocess.Popen([os.environ["FURB"], "link"], env=dict(os.environ, FURB_AT=at), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8") as link:
    def asks(**line):
      print(json.dumps(dict(line, key=line["do"])), file=link.stdin, flush=True)
      for said in map(json.loads, link.stdout):
        if "given" in said: return said["given"]["value"]
        if "refused" in said: raise OSError(said["refused"]["why"])
      raise OSError(link.stderr.read().strip())
    try:
      its = {one["key"]: one["value"] for one in asks(do="settings")["keys"]}
      if "kits.providers.lends" not in its: raise Fault("person", "it lends no models: update furb there")
      found = asks(do="look", kit="providers", name="servers", words=its["kits.providers.ports"]) if its["kits.providers.lends"] else None
    finally: link.kill()
  import afar  # here, since it rests on the same files
  afar.learns(at, its["kits.providers.lends"])
  Account(at, {"name": at}).learns(heard=time.time())
  found = found and {name: dict(one, url="furb://%s:%s" % (at, one["url"].rpartition(":")[2])) for name, one in found.items()}
  keeps(at, {name: one for name, one in (found or {}).items() if name})
  return found and unlocked(found, at)


def keeps(at, found):
  """Keeps what is there. One that Ollama let go reads as much as before once it is asked again."""
  was = listed(at)
  lists(at, {name: dict(one, reads=one["reads"] or (was.get(name) or {}).get("reads"), price=[0, 0, 0, 0]) for name, one in found.items()})


def renews(at):
  """Learns what another machine lends. While it is away its models stay in the list."""
  no, said = "", ""
  try: lent(at)
  except Fault as old: no = str(old)
  except OSError as gone: no, said = "%s doesn't answer" % at if listed(at) else "", str(gone)
  Account(at, {"name": at}).learns(looked=time.time(), no=no, said=said)


def looks_round(settings):
  """Asks each other machine anew, beside this program, since one that sleeps answers after half a minute or never. The first answer is worth a wait."""
  asked = [(Account(at, {"name": at}).known(), at) for at in machines(settings)]
  asked = [(known, subprocess.Popen([sys.executable, "-BS", os.path.join(os.path.dirname(__file__), "start.py"), "lent", at], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)) for known, at in asked if time.time() - known.get("looked", 0) > 50]
  end = time.time()
  for known, one in asked:
    try: one.wait(max(0, end + (0 if known.get("no") else 2 if known.get("looked") else 10) - time.time()))
    except subprocess.TimeoutExpired: pass


def loaded(name, settings, at=""):
  """The address of a model of this machine, or of another one. Ollama loads it first, says only then how much it reads, and cuts the rest in silence."""
  here_, finds = at or "this machine", lambda: lent(at) if at else unlocked(servers(settings))
  all_ = listed(at) if at and name in listed(at) and time.time() - Account(at, {"name": at}).known().get("heard", 0) < 50 else finds()  # it can have been shut meanwhile
  if all_ is None: raise Fault("person", "it lends no models to other machines, by /config there")
  if not all_: raise Fault("busy", "no model server runs there. Start Ollama, LM Studio or llama.cpp" if at else "no model server runs here. Start Ollama, LM Studio or llama.cpp. Ports tried: %s" % settings["ports"])
  if name not in all_: raise Fault("person", "%s is no model of %s. There are: %s" % (name, here_, ", ".join(all_)))
  one = all_[name]
  if one["kind"] == "Ollama" and not one["reads"]:
    got(one["url"] + "/api/generate", {"model": name}, timeout=settings["stall"])
    all_ = finds() or all_
    one = all_.get(name) or one
  if one["reads"] and one["reads"] < LEAST: raise Fault("person", "%s reads only %d tokens there, and an agent needs %d. %s" % (name, one["reads"], LEAST, KINDS[one["kind"]][2]))
  keeps(at or "local", all_)
  return one["url"]


def begin(t):
  (url, key), t.hears = where(t.account, t.settings, t.name), None
  if t.service == "openai" and "responses" not in t.without:
    import chatgpt  # here, since it rests on this file
    t.hears = chatgpt.hear
    return (yield from chatgpt.begin(t, {"access": key, "client": "", "url": url}))
  router, claude, without = t.service == "openrouter", t.name.startswith("anthropic/"), t.without
  if not router: yield b""  # a server of his own can think with no sign
  calls = not claude and "tool" not in without  # Claude writes a program as text, and refuses a forced call while it thinks
  parts = lambda rows: [{"type": "text", "text": one} if isinstance(one, str) else {"type": "image_url", "image_url": {"url": "data:image/%s;base64,%s" % one}} for one in t.pieces(rows)]
  said = [{"role": "system", "content": [{"type": "text", "text": t.system}] if claude else t.system}]
  for n, (words, read) in enumerate(t.turns):
    data, spoken = parted(read) if words and calls else ([], read)
    if words:
      kept = (t.before(n).get("thought") or [{}])[0]
      id = kept.get("id") or "call_%d" % n
      said.append(dict({"role": "assistant"}, **{"content": None, "tool_calls": [{"id": id, "type": "function", "function": {"name": "python", "arguments": json.dumps({"program": words})}}]} if calls else {"content": words}, **{word: kept[own] for word, own in (("reasoning_details", "details"), ("reasoning_content", "aloud")) if kept.get(own)}))
    looks = parts(data)
    if words and calls: said.append({"role": "tool", "tool_call_id": id, "content": "".join(one["text"] for one in looks if one["type"] == "text")})  # a result takes text alone
    more = [one for one in looks if one["type"] != "text"] + (parts(spoken) if spoken else [])
    if more: said.append({"role": "user", "content": more if claude or any(one["type"] != "text" for one in more) else "".join(one["text"] for one in more)})
  if claude:
    heard = [one["content"] for one in said if one["role"] == "user"]
    for one in said[0]["content"][-1], *[heard[n - len(t.turns)][at] for n, at in t.marks()]: one["cache_control"] = {"type": "ephemeral"}
  effort = "effort" not in without and t.effort
  body = {"model": t.name, "messages": said, "stream": True, "tools": calls and [TOOL], "tool_choice": calls and {"type": "function", "function": {"name": "python"}}}
  body.update({"usage": {"include": True}, "reasoning": effort and {"effort": effort}, "provider": t.account.given.get("hosts") and {"order": t.account.given["hosts"], "allow_fallbacks": False},
    "session_id": hashlib.sha256((t.agent + t.system).encode()).hexdigest()} if router else {"stream_options": {"include_usage": True}, "reasoning_effort": effort})  # the session keeps an agent on the host that holds its cache
  t.id, t.details, t.raw, t.opened, t.index, t.why, t.beside_it, t.counts, t.calls, t.aloud = None, [], "", False, 0, None, "", {}, calls, ""
  yield from stream(t, url + "/chat/completions", {word: value for word, value in body.items() if value}, {"X-Title": "furb", **({"Authorization": "Bearer " + key} if key else {})})
  yield b'{"over": true}'


def spent(used, read, wrote):
  """The tokens of a reply, by the words that an API has for what was read and written."""
  parts = used.get(read + "_details") or {}
  kept, new = parts.get("cached_tokens") or 0, parts.get("cache_write_tokens") or 0
  return {"read": kept, "written": new, "new": (used.get(read) or 0) - kept - new, "out": used.get(wrote) or 0}


def hear(t, event):
  if t.hears: return (yield from t.hears(t, event))
  if event.get("error"): raise broken(event)
  if event.get("over"):
    if t.why == "length": raise Fault("too much", LONG)
    if t.why not in ("stop", "tool_calls"): raise Fault("cut" if t.why in (None, "error") else "refused", "the connection broke off" if t.why is None else "it stopped: %s" % t.why)
    if t.beside_it: yield "text", t.beside_it  # no call came, so the words are the program
    elif t.calls and not t.opened:  # another key than `program`, or no JSON
      try: one = json.loads(t.raw or '""', strict=False)
      except ValueError: one = t.raw
      if isinstance(one, dict) and len(one) < 2: one = next(iter(one.values()), "")
      if isinstance(one, str) and one.strip(): yield "text", one
      elif "empty" in t.without: yield "text", "raise TypeError(\"python() missing 1 required argument: 'program', such as say('Done')\")"  # it shows nothing of what came, since a model repeats it
      else: raise Fault("again", t.without.add("empty") or "an empty call", said=t.raw[:200])
    if t.details or t.aloud: yield "thought", {"id": t.id, "details": t.details, "aloud": t.aloud}  # DeepSeek and GLM ask for their reasoning_content of each turn
    yield "used", dict(spent(t.counts, "prompt_tokens", "completion_tokens"), usd=t.counts.get("cost"))
    yield "end", None
    return
  if not t.used: yield "used", {"model": event.get("model") or t.name}
  t.counts = event.get("usage") or t.counts
  for choice in event.get("choices") or []:
    delta, t.why = choice.get("delta") or {}, choice.get("finish_reason") or t.why
    details = delta.get("reasoning_details") or []
    for one in details: joined(t.details, one)
    t.aloud += delta.get("reasoning_content") or ""
    words = delta.get("reasoning") or delta.get("reasoning_content") or "".join(one.get("text") or one.get("summary") or "" for one in details)  # OpenRouter says the same words in two fields
    if words: yield "thinks", words
    for call in delta.get("tool_calls") or []:
      t.id, t.beside_it = t.id or call.get("id"), None
      piece = argued(t, call.get("index") or 0, (call.get("function") or {}).get("arguments") or "")
      if piece: yield "text", piece
    if delta.get("content") and not t.calls: yield "text", delta["content"]
    elif delta.get("content") and t.beside_it is not None: t.beside_it += delta["content"]


def argued(t, index, piece):
  """What a piece of the argument of a call adds to the program. A second call goes on in the same one."""
  before = "\n" * (index != t.index)
  if before: t.index, t.raw, t.opened = index, "", False
  t.raw += piece
  if not t.opened: t.raw, t.opened = re.subn(r'\A\s*\{\s*"program"\s*:\s*"', "", t.raw)
  part = WHOLE.match(t.raw).group() if t.opened else ""
  t.raw = t.raw[len(part):]
  return before + json.loads('"%s"' % part, strict=False)


def joined(blocks, piece):
  """Take a piece of what the model thought. A stream cuts a text, and its signature comes with the last piece."""
  last, key = blocks[-1] if blocks else {}, {"reasoning.text": "text", "reasoning.summary": "summary"}.get(piece.get("type"))
  if not key or (last.get("type"), last.get("index")) != (piece["type"], piece.get("index")) or last.get("signature"): blocks.append(dict(piece))
  else: last.update({one: it for one, it in piece.items() if it is not None}, **{key: (last.get(key) or "") + (piece.get(key) or "")})


def refuses(t, status, body, headers):
  """A model that takes no effort, thought back or tool is asked at once without it, and one that Responses refuses by Chat Completions."""
  no = refusal(status, body, headers)
  if t.hears and status in (400, 404, 422) and no.kind in ("refused", "person") and not re.search("image|policy", body):
    return t.without.add(next((what for what, word in (("summary", "summar"), ("marks", "breakpoint"), ("thought", "encrypted")) if word in body and what not in t.without), "responses"))
  for what, words in ("effort", "effort|reasoning value|support thinking") if t.effort else ("", "$^"), ("thought", "reasoning|thinking|signature|thought"), ("tool", "tool"):
    if status in (400, 404, 422) and what not in t.without and re.search(words, body): return t.without.add(what)
  return Fault("person", "%s answers: %s" % (where(t.account, t.settings, t.name)[0], no)) if status == 404 and no.kind == "person" else no


def provider(service, url=""):
  """What the open list models.dev says of a service: its address, its variable, and of each model what it reads and costs."""
  all_, variable = got((os.environ.get("FURB_OPENAI_URL") or "https://models.dev") + "/api.json", timeout=60), (SERVICES.get(service) or ["", None])[1]
  return next((one for one in all_.values() if url and (one.get("api") or "").rstrip("/") == url or variable in (one.get("env") or [])), None) or all_.get(service) or {}


def priced(one):
  """Its price as listed() has it. OpenRouter says it for one token, and -1 where it differs."""
  own = one.get("pricing") or {}
  cost = one.get("cost") or {to: round(float(own[word]) * 1e6, 4) for to, word in (("input", "prompt"), ("output", "completion"), ("cache_read", "input_cache_read"), ("cache_write", "input_cache_write")) if float(own.get(word, -1)) >= 0}
  return [cost["input"], cost["output"], cost.get("cache_read", cost["input"]), cost.get("cache_write", cost["input"])] if "input" in cost and "output" in cost else None


def most(one):
  """How much a model reads, by the word that its service has for it."""
  return next((one[word] for word in ("context_length", "max_input_tokens", "max_model_len", "context_window", "max_context_length", "context_size") if one.get(word)), None) or (one.get("meta") or {}).get("n_ctx")


def looks(account, settings):
  """What a service has, once a day. Its own word goes before that of models.dev."""
  url, key = where(account, settings)
  claude, said, known = account.of == "anthropic", {}, {}
  try: said = got(url + "/models" + "?limit=1000" * claude, heads=dict({"Authorization": "Bearer " + key} if key else {}, **{"anthropic-version": "2026-10-21"} if claude else {}))
  except OSError as no:
    if getattr(no, "code", 0) not in (404, 405): raise  # no list, so he names a model himself
  if (account.of in SERVICES or url.startswith("https://")) and account.of != "openrouter":
    try: known = provider(account.of, url).get("models") or {}
    except NONSENSE: pass
  found = {}
  for one in said if isinstance(said, list) else said.get("data") or []:
    name = re.sub("^models/", "", one["id"])
    more, thinks = known.get(name) or {}, account.of == "openrouter" and one.get("reasoning") or {}
    limit = more.get("limit") or {}
    found[name] = {"reads": most(one) or limit.get("input") or limit.get("context"), "efforts": (thinks.get("supported_efforts") or [])[::-1] or next((how["values"] for how in more.get("reasoning_options") or [] if how.get("values")), []), "effort": thinks.get("default_effort") if thinks.get("mandatory") or thinks.get("default_enabled") else None, "price": priced(one if account.of == "openrouter" else more), "takes": (one.get("architecture") or {}).get("input_modalities") or (more.get("modalities") or {}).get("input")}
  if found: lists(account.of, found)
  account.learns(looked=time.time(), who="billed by use" if key else "")
  return found


def proves(account, settings):
  """Whether the key serves, by the list of models. A refused one raises, and a list for nobody or for all proves nothing: OpenRouter tells it elsewhere."""
  if account.of == "openrouter": return bool(got("%s/key" % (its := where(account, settings))[0], heads={"Authorization": "Bearer " + its[1]}))
  if not looks(account, settings): return False
  try: got(where(account, settings)[0] + "/models")
  except OSError: return True


def tends(t):
  if "at" in t.account.given: return t.account.stale(50) and renews(t.account.of)
  if t.service != "local" and t.account.stale(86400): looks(t.account, t.settings)


def models(account, settings):
  if account.of == "local" and not account.given.get("url"): return {name: {"reads": one["reads"], "efforts": []} for name, one in unlocked(servers(settings)).items()}
  if "at" in account.given: return listed(account.of)
  where(account, settings)
  if account.stale(86400): looks(account, settings)
  return listed(account.of)


def login(name, account, settings):
  """By a key: that of OpenCode or Pi for his first account there, while it serves. OpenRouter gives one on its page, and a service that furb does not know has its address at models.dev, or he names it."""
  given, service, told = dict(account.given), account.of, ""
  if service == "local" and not given.get("url"): return given  # the servers of this machine ask for no key
  url, _, page = SERVICES.get(service) or ("", "", "")
  if not given.get("url") and (not url or "$" in url):
    one = {} if url else provider(service)
    url, page = url or (one.get("api") or "").replace("/anthropic", ""), page or re.sub("^https://", "", one.get("doc") or "")
    given["url"] = url if re.fullmatch(r"https://[^$\s]+", url) else answers("The address of %s, such as %s" % (service, re.sub(r"\$(\w+)", lambda at: "your-" + at[1].lower(), url) or "https://api.example.com/v1"))
  whose, key = name == service and "key" not in given and theirs().get(service) or ("", "")
  if key:
    os.environ["THEIRS"] = key
    try: proves(type(account)(service, dict(given, key={"run": key[1:]} if key[0] == "$" else {"env": "THEIRS"})), settings)
    except (OSError, Fault) as no:
      if isinstance(no, OSError) and getattr(no, "code", 0) not in (401, 403): raise
      told = "The key from %s no longer works. " % whose
    else: return keyed(given, "", key)
  if service != "openrouter": return keyed(given, page, told=told)
  gives = by_page(lambda asks: "https://openrouter.ai/auth?" + urllib.parse.urlencode(dict(asks, key_label="furb")).replace("redirect_uri", "callback_url"), far=True, told=told)[1]
  return keyed(given, "", got("https://openrouter.ai/api/v1/auth/keys", {"code": gives["code"], "code_verifier": gives["code_verifier"], "code_challenge_method": "S256"})["key"])
