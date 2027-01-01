#!/usr/bin/env python3
"""The way to another machine of his, in the place of ssh: `furb --at NAME` runs it as $FURB_HOME/ways/NAME, a copy that look.py lays there. It speaks with `furb link` behind the door of /remote on that machine, asks nothing, and ends with 255 and why."""
import http.client, json, os, pathlib, secrets, ssl, sys, threading, urllib.parse

WHY = {401: "it does not know this machine any more. Leave /remote on here and there, and they join again", 404: "its furb is too old. Type /update there", 502: "/remote is off there. Type it on that machine"}
over = threading.Event()  # he said his last word, as git does before it has read the answer
GONE = ConnectionError, http.client.RemoteDisconnected, http.client.CannotSendRequest

class Shut(OSError): """Why nobody comes in there, and what he can do."""

class Door:
  def __init__(self, url, secret="", patient=15):
    at, own = urllib.parse.urlsplit(url), "/etc/ssl/cert.pem"  # a Python of its own maker finds no list of the system by itself
    self.opens = lambda: http.client.HTTPConnection(at.netloc, timeout=patient) if at.scheme == "http" else http.client.HTTPSConnection(at.netloc, timeout=patient, context=ssl.create_default_context(cafile=own if os.path.exists(own) else None))
    self.secret, self.line = secret, None
  def asks(self, path, body=None):
    """Its answer. A line that lay still can be shut by now, so it is opened once more."""
    for again in self.line, None:
      try:
        self.line = again or self.opens()
        self.line.request("GET" if body is None else "POST", path, body, {"Cookie": f"furb_remote={self.secret}"})
        got = self.line.getresponse()
        break
      except ConnectionRefusedError: raise Shut(WHY[502])
      except GONE:
        if not again: raise
    if got.status >= 400: raise Shut(WHY.get(got.status) or got.read(300).decode(errors="replace"))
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
def ends(does, *words):
  try: return does(*words)
  except Shut as x: why = str(x)
  except (OSError, http.client.HTTPException) as x: why = f"it does not answer: {x or type(x).__name__}"
  print(why, file=sys.stderr, flush=True)
  os._exit(255)
if __name__ == "__main__": ends(main, pathlib.Path(sys.argv[0]).name)
