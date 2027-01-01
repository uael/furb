#!/usr/bin/env python3
"""The way to another machine of his, in the place of ssh: `furb --at NAME` runs it as $FURB_HOME/ways/NAME, a link that look.py lays there. It speaks with `furb link` behind the door of Fleet on that machine, asks nothing, and ends with 255 and why."""
import http.client, json, os, pathlib, secrets, shutil, socket, ssl, subprocess, sys, threading, urllib.parse

OLD, OFF = "its furb is too old. Type /update there", "Fleet is off there, or furb is not on it. Open furb on that machine and type /remote"
over = threading.Event()  # he said his last word, as git does before it has read the answer
NOBODY = ConnectionRefusedError, ConnectionResetError, ssl.SSLEOFError  # the last two by `tailscale nc`
GONE = ConnectionError, ssl.SSLEOFError, http.client.CannotSendRequest, http.client.NotConnected

class Shut(OSError): """Why nobody comes in there, and what he can do."""

def tailscale(): return shutil.which("tailscale") or "/Applications/Tailscale.app/Contents/MacOS/Tailscale"
def asks(it, *of): return json.loads(subprocess.run([tailscale(), it, "--json", *of], capture_output=True, text=True, timeout=5).stdout)
def status():
  try: return asks("status")
  except (OSError, ValueError, subprocess.SubprocessError): return {}
def line(at, port, patient):
  """Where Tailscale has no network card, as in a container, its own program alone reaches another machine."""
  if status().get("TUN", True):
    own = socket.create_connection((at, port), patient)
    own.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
  else:
    own, its = socket.socketpair()
    own.settimeout(patient)
    with its: subprocess.Popen([tailscale(), "nc", at, str(port)], stdin=its, stdout=its, stderr=-3)
  return own
def label(one): return one["DNSName"].partition(".")[0]

class Door:
  """By its number in the network, so it is found also where no name is, and sure by the certificate of its name."""
  def __init__(self, url, at="", patient=15, **_):
    to, own = urllib.parse.urlsplit(url), "/etc/ssl/cert.pem"  # a Python of its own maker finds no list of the system by itself
    def opens():
      way = http.client.HTTPSConnection(to.netloc)
      way.auto_open, way.sock = 0, ssl.create_default_context(cafile=own if os.path.exists(own) else None).wrap_socket(line(at or to.hostname, to.port, patient), server_hostname=to.hostname)
      return way
    self.opens, self.line = opens, None
  def asks(self, path, body=None):
    """Its answer. A line that lay still can be shut by now, so it is opened once more."""
    for again in self.line, None:
      try:
        self.line = again or self.opens()
        self.line.request("GET" if body is None else "POST", path, body)
        got = self.line.getresponse()
        break
      except GONE as x:
        if not again: raise Shut(OFF) if isinstance(x, NOBODY) else x
    if got.status >= 400: raise Shut({401: OLD, 404: OLD, 502: OFF}.get(got.status) or got.read(300).decode(errors="replace"))
    return got

def main(name):
  its, w = json.loads((pathlib.Path(sys.argv[0]).absolute().parents[1] / "remote/machines" / name).read_text()), secrets.token_hex(8)
  told = Door(**its).asks(f"/link?w={w}")
  threading.Thread(target=ends, args=(says, Door(**its), w), daemon=True).start()
  while row := told.readline():
    if row.strip(): sys.stdout.buffer.write(row); sys.stdout.buffer.flush()  # an empty one says that the line still holds
  if not over.is_set(): raise Shut("the line to it ended")
def says(hand, w):
  """Each piece has its number, since one that comes again counts once."""
  n = 0
  while data := os.read(0, 1 << 20): n += 1; hand.asks(f"/link?w={w}&n={n}", data).read()
  over.set()
  hand.asks(f"/link?w={w}", b"").read()
def silent(name, x):
  """Why nothing came back: this machine, that one asleep, or something between them."""
  now = status()
  if now.get("BackendState") != "Running": return "Tailscale is not connected on this machine. Open it"
  one = next((one for one in (now.get("Peer") or {}).values() if label(one) == name), None)
  if not one: return "it is no machine of your Tailscale network any more"
  return f"it is awake and does not answer, so a firewall there may hold furb back: {x or type(x).__name__}" if one["Online"] else "it sleeps"
def ends(does, *words):
  try: return does(*words)
  except Shut as x: why = str(x)
  except (OSError, http.client.HTTPException) as x: why = silent(pathlib.Path(sys.argv[0]).name, x)
  print(why, file=sys.stderr, flush=True)
  os._exit(255)
if __name__ == "__main__": ends(main, pathlib.Path(sys.argv[0]).name)
