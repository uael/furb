"""The laws of the kit web, each with its planted fault. With --live it asks the real web."""
import http.server, json, os, pathlib, sys, threading
from kit import Kit, prove

FILL = "<p>" + "Words that say something of the thing. " * 12 + "</p>"
PAGES = {
  "/doc": ("text/html; charset=latin-1", f"<title>Doors</title><nav>Never</nav><ul><li><a href='/a'>Menu</a></ul><main><h1>How a door opens</h1>{FILL}<pre>push()\n  pull()</pre><table><tr><th>One<th>Two</table><ol><li>First</ol><p>Caf\xe9</main><footer>Foot</footer><script>x</script>".encode("latin-1")),
  "/md": ("text/markdown", b"# Plain\n[a](b) `x[k](y)`"),
  "/wall": ("text/html", b"<title>Shop</title><p>Please verify you are human</p>"),
  "/app": ("text/html", b"<title>App</title><p>Loading</p><script>draw()</script>"),
  "/lamp.png": ("image/png", b"\x89PNG"),
  "/all": ("text/plain", b"a" * (10 << 20) + b"b")}  # each other address shows the wall
CODES = {"/moved": 308, "/shut": 403, "/lost": 404}
asked = []

class Web(http.server.BaseHTTPRequestHandler):
  """Each site of the plays, as the proxy of the programs, and the two servers of the search."""
  def log_message(self, *_): pass
  def gives(self, code, kind, body):
    self.send_response(code)
    for name, value in ("Content-Type", kind), ("Content-Length", str(len(body))), ("Location", "http://site.example.com/doc"): self.send_header(name, value)
    self.end_headers()
    self.wfile.write(body)
  def do_GET(self):
    way = "/" + self.path.split("/", 3)[3].partition("?")[0]
    self.gives(CODES.get(way, 200), *PAGES.get(way, PAGES["/wall"]))
  def do_POST(self):
    call = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["params"]
    asked.append({**call["arguments"], "by": call["name"]})
    text = {"web_fetch": json.dumps({"results": [{"title": "Shop", "acquired_at": "2026-12-24T00", "full_content": "Just a moment" if "/both" in str(call) else "A lamp for 9"}]}), "web_search": '{"results": []}', "web_search_exa": "Title: Lamps\nURL: https://lamps.example.com\nPublished: 2026-12-01\nAll of light",
      "web_fetch_exa": "# Talk\nhttps://youtu.be/a\n\n" + ("Just a moment" if "/both" in str(call) else "and ends." if call["arguments"].get("offset") else "It begins \n[Showing characters 0 to 40. The next part begins at 40]")}[call["name"]]
    self.gives(200, "text/event-stream", b"data: " + json.dumps({"error": {"message": "No more today"}} if "refuse" in str(call) else {"result": {"content": [{"text": text}]}}).encode())

def reads(w):
  """A page stands there as Markdown under its last address, what it is about first and its menus last"""
  got = w.go("t = await page('http://site.example.com/moved', span())")
  assert "http://site.example.com/doc, " in got and "# How a door opens" in got and "```\npush()\n  pull()\n```" in got and "| One | Two |\n| --- | --- |" in got and "1. First\n\nCaf\xe9" in got, got
  assert got.index("Caf") < got.index("# Around the page") < got.index("Never") < got.index("- [Menu](http://site.example.com/a)") < got.index("Foot"), got
  assert "[a](http://site.example.com/b) `x[k](y)`" in w.go("await page('http://site.example.com/md', span())"), w.read

def walls(w):
  """A page that a program does not get comes from a reader, which the first line names, and a wall from him too is no answer"""
  got = w.go("await page('http://shop.example.com/wall', span())")
  assert "Read by Parallel on 2026-12-24, since the site lets in no program" in got and "A lamp for 9" in got, got
  for way, why in {"shut": "the site answers 403 to a program", "app": "a program of the page writes its text in a browser"}.items():
    got = w.go(f"await page('http://shop.example.com/{way}', span())")
    assert why in got and "A lamp for 9" in got, got
  assert "no reader has it" in (got := w.go("await page('http://shop.example.com/both', span())")), got

def private(w):
  """An address at home, or one that lets in who has it, is told to nobody"""
  asked.clear()
  for at, why in {"docs.example.com/d/a1b2c3d4e5f6a7b8c9": "a key", "docs.example.com/a?access_token=1": "a key", "docs.example.com/shut?apiKey=1": "a key", "docs.example.com/a?X-Amz-Signature=1": "a key", "docs.example.com/reset/token/SECRET": "a key", "wiki.corp/a": "of your own", "127.0.0.1/a": "of your own"}.items():  # made up, furb: public
    got = w.go(f"await page('http://{at}', span())")
    assert not asked and "no reader was asked, since" in got and why in got and 'web.py", line' not in got, (at, asked, got)
  for at in "docs/keys/how-to-begin", "a?keyword=lamp&author=ada", "a?design=red&monkey=1&postcode=75001":
    w.go(f"await page('http://docs.example.com/{at}', span())")
    assert asked, f"{at} holds no key"
    asked.clear()

def says(w):
  """What is no page says what it is and how to take it, and one that is gone is gone"""
  asked.clear()
  for way, why in {"lamp.png": "it is no text but image/png. Take it with a command: curl -L -o FILE http", "all": "it is larger than 10485760 bytes. Take it with a command: curl -L -o FILE http", "lost": "(404)"}.items():
    got = w.go(f"await page('http://site.example.com/{way}', span())")
    assert why in got and not asked, (asked, got)

def video(w):
  """The words of a video come whole, from the server that has them"""
  asked.clear()
  got = w.go("await page('https://www.youtube.com/watch?v=a', span())")
  assert "Read by Exa, since it is a video" in got and "# Talk\n\nIt begins and ends." in got and [one["by"] for one in asked] == ["web_fetch_exa"] * 2, (asked, got)

def alone(w):
  """A person who wants no reader gets none"""
  asked.clear()
  w.load("web", (w.kits["web"] / "agent.py").read_text(), reader=False)
  got = w.go("await page('http://shop.example.com/wall', span())")
  assert not asked and "since the setting Read blocked pages is off" in got, (asked, got)

def searches(w):
  """A search finds, by the second server when the first has nothing, and its words are no command"""
  got = w.go("await search_web(\"lamps'; echo $HOME\")")
  assert "## Lamps\nhttps://lamps.example.com, 2026-12-01\n\nAll of light" in got and asked[-1]["query"] == "lamps'; echo $HOME", (got, asked)
  assert "Parallel: No more today. Exa: No more today" in (got := w.go("await search_web('refuse')")), got

def picks(w):
  """A search that a program keeps in a name is read by what it shows alone"""
  assert "All of light" not in (got := w.go("t = await search_web('lamps')")), got
  assert "All of light" in (got := w.go("t = await search_web('lamps', span())")), got

here = str(pathlib.Path(__file__).parent)
if "--live" in sys.argv:
  w = Kit(here)
  for step in "await search_web('python 3.14 release notes free threading', span(1, 12))", "await page('docs.python.org/3/library/tomllib.html', grep('^#'))", "await page('https://stackoverflow.com/questions/11227809', span(1, 8))", "await page('https://arxiv.org/pdf/1706.03762', span(1, 8))", "await page('https://www.youtube.com/watch?v=jNQXAC9IVRw', span(1, 8))": print(w.go(step), "\n")
  sys.exit()
served = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Web)
threading.Thread(target=served.serve_forever, daemon=True).start()
own = f"http://127.0.0.1:{served.server_port}"
os.environ.update(http_proxy=own, FURB_PARALLEL=own + "/parallel", FURB_EXA=own + "/exa")
prove(here, {reads: ("self.main, self.since = tag, len(self.out)", "pass"), walls: ("bool(WALL.search(text))", "False"), private: ("or lets_in(at)", ""), alone: ("' --alone'", "''"), says: ("if code and code not in SHUT: raise", "pass"), video: ("(exa, parallel) if VIDEO.match(url) else (parallel, exa)", "(parallel, exa)"), searches: ("by_parallel, by_exa:", "[by_parallel]:"), picks: ("Out, show)", "Out, show or span())")})
