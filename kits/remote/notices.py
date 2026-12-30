"""Tells his devices of each question that waits for him, also while they are locked, by Web Push: RFC 8188, 8291 and 8292 by plain Python and openssl, since the Python of a person has no cipher.

The bell of page.html leaves in `notices/` where a device is reached, under the name that it has in `devices/`. `told` holds there which open questions it knows, so a restart tells none twice, and `why` what the service of the phone refused."""
import base64, contextlib, hashlib, hmac, json, os, pathlib, queue, re, struct, subprocess, threading, time, traceback, urllib.error, urllib.parse, urllib.request
from look import KEPT, kept, puts

P, N = 2**256 - 2**224 + 2**192 + 2**96 - 1, 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
G = 0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296, 0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5
def adds(a, b):
  if not a or not b: return a or b
  if a[0] == b[0] and (a[1] + b[1]) % P == 0: return None
  m = (3 * a[0] * a[0] - 3) * pow(2 * a[1], -1, P) if a == b else (b[1] - a[1]) * pow(b[0] - a[0], -1, P)
  x = (m * m - a[0] - b[0]) % P
  return x, (m * (a[0] - x) - a[1]) % P
def times(k, at=G):
  all = None
  while k: all, at, k = adds(all, at) if k & 1 else all, adds(at, at), k >> 1
  return all
def num(raw): return int.from_bytes(raw, "big")
def raw(n, size=32): return n.to_bytes(size, "big")
def point(at): return b"\4" + raw(at[0]) + raw(at[1])
def b64(data): return base64.urlsafe_b64encode(data).rstrip(b"=").decode()
def un64(text): return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
def key(): return num(os.urandom(32)) % (N - 1) + 1
def mac(own, said): return hmac.new(own, said, hashlib.sha256).digest()

def ctr(own, iv, said): return subprocess.run(["openssl", "enc", "-aes-128-ctr", "-K", own.hex(), "-iv", iv.hex()], input=said, stdout=-1, check=True).stdout
def gcm(own, nonce, said):
  """What the command of openssl does not have, though each Mac has that one."""
  h, tag, out = num(ctr(own, bytes(16), bytes(16))), 0, ctr(own, nonce + raw(1, 4), bytes(16) + said)
  first, out = num(out[:16]), out[16:]
  for block in [*(out[n:n + 16].ljust(16, b"\0") for n in range(0, len(out), 16)), raw(8 * len(out), 16)]:
    tag ^= num(block); x, v = 0, h
    for n in range(127, -1, -1):
      if tag >> n & 1: x ^= v
      v = v >> 1 ^ (0xE1 << 120 if v & 1 else 0)
    tag = x
  return out + raw(tag ^ first, 16)

def seals(said, salt, mine, to, auth, own, other):
  prk = mac(salt, mac(mac(auth, raw(times(own, (num(other[1:33]), num(other[33:])))[0])), b"WebPush: info\0" + to + mine + b"\1"))
  return gcm(mac(prk, b"Content-Encoding: aes128gcm\0\1")[:16], mac(prk, b"Content-Encoding: nonce\0\1")[:12], said)
def hides(said, to, auth, own=None, salt=None):
  """What only this page can read: its key and its secret come from the subscription."""
  own, salt = own or key(), salt or os.urandom(16)
  mine = point(times(own))
  return salt + struct.pack(">IB", 4096, 65) + mine + seals(said + b"\2", salt, mine, to, auth, own, to)
def signs(own, at):
  """That it is this machine which sends, for half a day."""
  at = urllib.parse.urlsplit(at)
  said = b64(b'{"typ":"JWT","alg":"ES256"}') + "." + b64(json.dumps({"aud": f"{at.scheme}://{at.netloc}", "exp": int(time.time()) + 43200, "sub": "https://github.com/uael/furb"}).encode())
  k = key(); r = times(k)[0] % N; s = pow(k, -1, N) * (num(hashlib.sha256(said.encode()).digest()) + r * own) % N
  return f"vapid t={said}.{b64(raw(r) + raw(s))}, k={b64(point(times(own)))}"
def own():
  """The key by which the service of a phone knows this machine again."""
  if not kept("key"): puts("key", {"key": key()})
  return kept("key")["key"]
def sends(to, said, topic):
  """What the service answers: 201 once it has it, 404 or 410 once the page is gone. One that the phone did not get yet goes for a newer one of its topic."""
  head = {"TTL": "604800", "Content-Encoding": "aes128gcm", "Content-Type": "application/octet-stream", "Authorization": signs(own(), to["endpoint"]), "Urgency": "high", "Topic": hashlib.sha256(topic.encode()).hexdigest()[:32]}
  try:
    said = hides(json.dumps(said, ensure_ascii=False).encode(), *(un64(to["keys"][one]) for one in ("p256dh", "auth")))
    with urllib.request.urlopen(urllib.request.Request(to["endpoint"], said, head), timeout=20) as got: return got.status, ""
  except urllib.error.HTTPError as x: return x.code, x.read(300).decode(errors="replace")
  except OSError as x: return 0, str(x)

asked, later, calling = None, {}, threading.Lock()  # each question that waits for him, once furb said all of them, when a device that refused is tried again, and what door.py takes before it ends

def words(ask):
  """A question with its answers, in the 4 kB that a push holds."""
  said = "\n".join([ask["text"][:600], *("• " + one["label"] for one in ask["form"].get("options", ()))])
  return re.sub(r"\*\*|`|(?m:^#+ )", "", said).encode()[:1500].decode(errors="ignore")

def tells(url, names, here, seen):
  """Each question goes once to each device where he does not look: at once when he looks at no furb, else after a minute. It says whether one is held back."""
  now, held = time.time(), False
  for at in [one for one in (KEPT / "notices").glob("*") if not one.suffix]:
    id, one = at.name, kept(f"notices/{at.name}")
    if not (KEPT / "devices" / id).exists(): at.unlink(missing_ok=True)
    if not one or now < later.get(id, 0): continue
    told, where, name = {**one.get("told", {})}, kept(f"devices/{id}").get("name"), lambda tag: names[tag.split()[0]]
    new = [tag for tag in asked if tag not in told]
    if "told" not in one: told, due = {tag: name(tag) for tag in new}, [("on", "Notices are on", "A question that waits for you reaches you here, also on the locked screen", False)]
    else:
      due = [(tag, f"{name(tag)} asks you", words(asked[tag]), False) for tag in new if where not in seen and (not here or now - asked[tag]["at"] > 60)]
      held |= len(due) < len(new)
      due += [(tag, f"{told[tag]} no longer waits for you", "", True) for tag in told if tag not in asked]
    for tag, title, body, over in due:
      if over: del told[tag]
      elif tag in asked: told[tag] = name(tag)
      if not over or where not in seen:  # a page that he has open takes them away itself
        to = url + (f"/?s={tag.split()[0]}" if tag in asked else "/")
        code, why = sends(one["to"], {"web_push": 8030, "mutable": True, "notification": {"title": title, "body": body, "navigate": to, "tag": tag, "silent": over, "data": {"open": [*told][-40:], "to": to}}}, tag)
        if code in (404, 410): at.unlink(missing_ok=True); break
        if code // 100 != 2: rest = min(2 * one.get("rest", 1), 60); later[id] = time.time() + rest; puts(f"notices/{id}", {**one, "why": f"{code} {why}", "rest": rest}); break
      puts(f"notices/{id}", one := {"to": one["to"], "told": {**told}})
  return held

def hears(site, windows):
  """One line to furb gives the sessions, and all that one asks from its first question on."""
  global asked
  link, lines = subprocess.Popen([kept("on")["furb"], "link"], stdin=-1, stdout=-1, stderr=-3, text=True), queue.Queue()
  def wants(do, **more): print(json.dumps({"key": f"{do}{time.time_ns()}", "do": do, **more}), file=link.stdin, flush=True)
  threading.Thread(target=lambda: ([lines.put(one) for one in link.stdout], lines.put("")), daemon=True).start()
  names, waits, opened, sure, you, here, looked = {}, {}, set(), False, "", True, 0
  try:
    wants("sessions")
    while not site.over and any((KEPT / "notices").glob("*")):
      line = '{"": 0}'
      with contextlib.suppress(queue.Empty): line = lines.get(timeout=1)
      if not line: return
      if line.startswith(('{"rows"', '{"grows"')): continue
      (kind, said), = json.loads(line).items()
      if kind == "given": kind, said = said["key"].rstrip("0123456789"), said["value"]; sure |= kind == "sessions"
      if kind == "hello": you = said["you"]
      elif kind == "people": here = any(one["here"] for one in said if one["name"] == you)
      elif kind == "removed": waits[said] = {}
      elif kind == "state": id = said["id"]; waits[id] = {f"{id} {one['name']}": one for one in said["asks"] if one["to"] in ("@people", you)}
      elif kind == "sessions":
        for one in said:
          id = one["id"]; names[id] = f"{one['name']} in {pathlib.Path(one['top']).name}"
          if not one["question"]: waits[id] = {}
          elif id not in opened: opened.add(id); wants("open", **{"in": id, "most": 0})
      if sure and opened <= waits.keys(): asked = {tag: one for all in waits.values() for tag, one in all.items()}
      with calling: held = asked is not None and site.url and tells(site.url, names, here, {kept(f"devices/{one.device}").get("name") for one in [*windows.values()] if not one.left})
      if held and time.time() > looked + 5: looked = time.time(); wants("people")
  finally: asked = None; link.kill(); link.wait()

def follows(site, windows):
  """It has that line only while a device wants to be told, and begins it again after each end."""
  while not site.over:
    try:
      if any((KEPT / "notices").glob("*")): hears(site, windows)
    except Exception: traceback.print_exc()
    time.sleep(1)
