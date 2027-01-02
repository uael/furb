"""web.py page URL [--alone] | web.py search WORDS: a page as Markdown behind its address, or what a search found. A fault ends it with 1.

A search asks the server of Parallel for agents, and that of Exa when the first gives nothing: neither takes a key. The same two read a public page that a
site shows to no program, that a program of the page draws, or that is a PDF or a video, but with --alone."""
import html.parser, ipaddress, json, os, re, socket, sys, urllib.error, urllib.parse, urllib.request

PARALLEL = os.environ.get("FURB_PARALLEL") or "https://search.parallel.ai/mcp"
EXA = os.environ.get("FURB_EXA") or "https://mcp.exa.ai/mcp"
AGENT = "Mozilla/5.0 (compatible; furb; +https://github.com/uael/furb)"
MOST, EXCERPT, THIN = 10 << 20, 1500, 300  # bytes of a page, letters of one result, and fewer letters beside its links than a page has that a person can read
SHUT = 403, 429, 503, 520, 521, 522, 523, 525, 999  # what a site answers to a program that it does not want
WALL = re.compile(r"(?i)prove your humanity|client challenge|(verify|confirm)( that)? you.{1,5} (are )?(a )?human|are you a robot|not a robot|just a moment|checking your browser|unusual traffic|access (is )?(denied|restricted)|continue shopping|enable javascript and cookies|complete the (challenge|captcha)")
VIDEO = re.compile(r"https?://((www|m)\.)?(youtube\.com/(watch|shorts|live)|youtu\.be/)")
KEY = re.compile(r"(?<![a-z])(api|auth|access|session|secret|private|share|pass)?(tokens?|keys?|sig|signature|secret|auth|pass|password|passwd|code|session|sessionid|jwt|credentials?)(?![a-z])", re.I)  # as a word in the name of a value: who has that address is let in
BEFORE = re.compile(r"(tokens?|keys?|secrets?|passwords?|signatures?|invites?|reset|magic)", re.I)  # a step of a path behind which a key stands, but not a step in words, as /keys/how-to-begin
WORDS = re.compile(r"[a-z]*(-[a-z]+)*(\.\w+)?")
SKIPPED = {"script", "style", "noscript", "template", "svg", "iframe", "canvas"}
BLOCKS = {"p", "div", "section", "article", "main", "header", "footer", "aside", "dl", "dt", "dd", "table", "figure", "figcaption", "form", "blockquote", "details", "summary", "hr"}
MARKS = {"strong": "**", "b": "**", "em": "*", "i": "*", "del": "~~"}
MARK = re.compile(r"\n\0*(-|\d+\.) ")

class Markdown(html.parser.HTMLParser):
  """The text of a page of HTML. A tag that a page never closes costs no text after it."""
  def __init__(self, url):
    super().__init__()
    self.url, self.out, self.skips, self.pre, self.lists, self.links, self.rows, self.cells = url, [], [], False, [], [], 0, None
    self.main, self.since, self.until, self.deep = "", 0, None, 0  # the tag that holds what the page is about, and where that stands in out

  def gap(self):
    """Begin a new block, but not between the mark of an item and its first words."""
    if not (self.out and MARK.fullmatch(self.out[-1])): self.out.append("\n\n")

  def closes(self):
    """End a row of a table, which a page need not do itself."""
    if self.cells:
      self.rows += 1
      self.out.append(" |" + ("\n|" + " --- |" * self.cells) * (self.rows == 1))
    self.cells = None

  def handle_starttag(self, tag, attrs):
    has, put = dict(attrs), self.out.append
    if tag in SKIPPED: self.skips.append(tag)
    if self.skips: return
    if not self.main and (tag == "main" or has.get("role") == "main"): self.main, self.since = tag, len(self.out)
    self.deep += tag == self.main
    if tag == "title": put("\n\n# ")
    elif re.fullmatch("h[1-6]", tag): put("\n\n" + "#" * int(tag[1]) + " ")
    elif tag == "pre": self.pre = True; put("\n\n```\n")
    elif tag == "code": put("`" * (not self.pre))
    elif tag == "br": put("\n")
    elif tag in ("ul", "ol"): put("" if self.lists else "\n\n"); self.lists.append(0 if tag == "ol" else None)
    elif tag == "li":
      numbered = self.lists and self.lists[-1] is not None
      if numbered: self.lists[-1] += 1
      put("\n" + "\0" * (len(self.lists) - 1) + (f"{self.lists[-1]}. " if numbered else "- "))
    elif tag == "tr": self.closes(); self.cells = 0; put("\n|")
    elif tag in ("td", "th") and self.cells is not None: put(" |" * bool(self.cells) + " "); self.cells += 1
    elif tag == "img" and has.get("alt"): put(f"![{has['alt']}]({urllib.parse.urljoin(self.url, has.get('src') or '')})")
    elif tag == "a": self.links.append((len(self.out), has.get("href")))
    elif tag in MARKS: put(MARKS[tag])
    elif tag in BLOCKS and self.cells is None: self.rows *= tag != "table"; self.gap()

  def handle_startendtag(self, tag, attrs): tag in SKIPPED or self.handle_starttag(tag, attrs)

  def handle_endtag(self, tag):
    put = self.out.append
    if tag in self.skips: del self.skips[self.skips.index(tag):]; return
    if self.skips: return
    if tag == "pre": self.pre = False; put("\n```\n\n")
    elif tag == "code": put("`" * (not self.pre))
    elif tag in ("ul", "ol") and self.lists: self.lists.pop(); put("" if self.lists else "\n\n")
    elif tag in ("tr", "table"): self.closes(); put("\n\n" * (tag == "table"))
    elif tag == "a" and self.links:
      at, href = self.links.pop()
      text = " ".join("".join(self.out[at:]).split())
      if text == "\u00b6": del self.out[at:]  # the sign with which a page links to its own heading
      elif href and text and not href.startswith(("javascript:", "#")): self.out[at:] = [f"[{text}]({urllib.parse.urljoin(self.url, href)})"]
    elif tag in MARKS: put(MARKS[tag])
    elif tag == "title" or re.fullmatch("h[1-6]", tag) or tag in BLOCKS and self.cells is None: self.gap()
    if tag == self.main and self.until is None:
      self.deep -= 1
      if not self.deep: self.until = len(self.out)

  def handle_data(self, data):
    if not self.skips and (self.pre or data.strip() or not (self.out and MARK.fullmatch(self.out[-1]))): self.out.append(data if self.pre else re.sub(r"\s+", " ", data))

  def text(self):
    """What the page is about comes first, and what stands around that, such as its menus, comes last."""
    if not self.since: return tidy(self.out)
    head = next((n + 2 for n, one in enumerate(self.out[:self.since]) if one == "\n\n# "), 0)
    around = tidy([*self.out[head:self.since], "\n\n", *(self.out[self.until:] if self.until else [])])
    return tidy([*self.out[:head], "\n\n", *self.out[self.since:self.until]]) + f"\n# Around the page\n\n{around}" * bool(around.strip())

def tidy(out):
  """These pieces as lines, with no empty item and no two empty lines."""
  lines, fenced = [], False
  for line in "".join(out).split("\n"):
    fenced ^= line == "```"
    line = line.rstrip() if fenced else line.strip(" ").rstrip().replace("\0", "  ")
    if re.fullmatch(r"\s*(-|\d+\.|\|)", line): continue
    if fenced or line.strip("# "): lines.append(line)
    elif lines and lines[-1]: lines.append("")
  return "\n".join(lines).strip("\n") + "\n"

class Follow(urllib.request.HTTPRedirectHandler):
  """The Python 3.9 of macOS knows no 308, which moves a page for good."""
  def http_error_308(self, req, fp, code, msg, headers): return self.http_error_302(req, fp, 307, msg, headers)

def ask(url, data=None, kinds="text/markdown, text/html;q=0.9, */*;q=0.5"):
  """What stands at an address: where it was found, its kind, its charset and its bytes. A site of documents gives its own Markdown."""
  asked = urllib.request.Request(url.partition("#")[0], data, {"User-Agent": AGENT, "Accept": kinds, **({"Content-Type": "application/json"} if data else {})})
  with urllib.request.build_opener(Follow).open(asked, timeout=60) as answer:
    body = answer.read(MOST + 1)
    if len(body) > MOST: raise ValueError(f"it is larger than {MOST} bytes. Take it with a command: curl -L -o FILE {url}")
    return answer.geturl(), answer.headers.get_content_type() if answer.headers.get("Content-Type") else "", answer.headers.get_content_charset(), body

def own(url):
  """A page as this machine gets it: its address, its text, and why somebody else has to read it, or nothing."""
  try: url, kind, charset, body = ask(url)
  except urllib.error.HTTPError as x:
    if x.code not in (404, 406): raise
    url, kind, charset, body = ask(url, kinds="text/html, */*;q=0.8")  # it has no page for the word Markdown
  if kind == "application/pdf": return url, "", "it is a PDF"
  if kind and not re.search("^text/|json|xml|javascript|yaml|toml", kind): raise ValueError(f"it is no text but {kind}. Take it with a command: curl -L -o FILE {url}")
  said = re.search(rb"<meta[^>]*charset=[\"']?([\w-]+)", body[:4096])
  try: text = body.decode(charset or (said[1].decode() if said else "utf-8"), "replace")
  except LookupError: text = body.decode("utf-8", "replace")
  if kind == "text/markdown": text = re.sub(r"(?s)((`+|~~~+).*?\2)|(?:(?<=\]\()|(?<=\]\(<))[^)\s<>]+", lambda m: m[1] or urllib.parse.urljoin(url, m[0]), text)
  if "html" not in kind and (kind or not text.lstrip().startswith("<")): return url, text, ""
  made = Markdown(url)
  made.feed(text)
  made.close()
  said = made.text()
  if walled(said): return url, "", "the site lets in no program and asks for a person"
  bare = " ".join(re.sub(r"!?\[[^\]]*\]\([^)]*\)|(?m:^#.*$)", "", said).split())
  return url, said if bare else "", "a program of the page writes its text in a browser" if not bare or "<script" in text and len(bare) < THIN else ""

def walled(text): return len(text) < 1000 and bool(WALL.search(text))

def page(url, alone):
  url = url if "://" in url else "https://" + url
  at, text, why = url, "", "it is a video"
  try:
    if alone or not VIDEO.match(url): at, text, why = own(url)
  except OSError as x:
    code = getattr(x, "code", 0)
    if code and code not in SHUT: raise
    why = f"the site answers {code} to a program" if code else f"the site gives a program no answer: {getattr(x, 'reason', x)}"
  shared = url if re.search("#!?/", url) else url.partition("#")[0]  # a site is told nothing behind #, where some have their key. A way as #/docs/a names the page
  if why:
    if not (no := "the setting Read blocked pages is off" if alone else kept(shared)): text = max(lent(shared, why), text, key=len)
    if not text: raise ValueError(f"{why}, and no reader {'was asked, since ' + no if no else 'has it'}")
  return f"{at}\n{text}"

def kept(url):
  """Why no other server may be told of this address, or nothing where anybody can open it."""
  at, home = urllib.parse.urlsplit(url), "it stands in a network of your own"
  name = at.hostname or ""
  if at.username or lets_in(at): return "its address holds what looks like a key"
  if re.fullmatch(r"[\d.]+|.*:.*|[^.]*|.*\.(local|localhost|internal|intranet|lan|home|corp|test)\.?", name) or at.port not in (None, 80, 443): return home
  try: return "" if all(ipaddress.ip_address(one[4][0].split("%")[0]).is_global for one in socket.getaddrinfo(name, 443)) else home
  except OSError: return "" if urllib.request.getproxies() else "no site of this name is found"  # behind a proxy this machine may know no names

def lets_in(at):
  """Whether an address holds a key: a word such as token before a value or a step, or a step that a machine made, as in the link of a shared document."""
  way, _, more = at.fragment.partition("?")
  steps = at.path.split("/") + way.split("/")
  made = lambda part: len(part) > 15 and sum(a.isalnum() and b.isalnum() and a.isdigit() != b.isdigit() for a, b in zip(part, part[1:])) > 3
  return any(KEY.search(re.sub("(?<=[a-z])(?=[A-Z])", "-", name)) for name, _ in urllib.parse.parse_qsl(f"{at.query}&{more}", True)) or any(BEFORE.fullmatch(one) and not WORDS.fullmatch(then) for one, then in zip(steps, steps[1:])) or any(made(part) for one in steps for part in re.split(r"[^\w-]", one))

def lent(url, why):
  """The text of a page as one of the two servers has it, with its day, or nothing when neither has more than a wall."""
  for read in (exa, parallel) if VIDEO.match(url) else (parallel, exa):
    try: name, day, title, text = read(url)
    except (OSError, ValueError, KeyError, IndexError): continue
    if text.strip() and not walled(text): return f"Read by {name}{day and ' on ' + day}, since {why}.\n\n# {title or url}\n\n{text.strip()}\n"
  return ""

def parallel(url):
  [one] = json.loads(tool(PARALLEL, "web_fetch", urls=[url], full_content=True))["results"]
  return "Parallel", (one.get("acquired_at") or "")[:10], one.get("title"), one["full_content"]

def exa(url):
  """It gives a page in parts. Each begins with the title and the address, and says at its end where the next one begins."""
  whole, at = "", 0
  while at < 480_000:
    head, _, part = tool(EXA, "web_fetch_exa", urls=[url], maxCharacters=40000, offset=at).partition("\n\n")
    if whole and part.startswith("[Offset "): break  # the page ended just there
    more = re.search(r"\n\[Showing characters \d+ to (\d+)\..*\]\s*\Z", part)
    whole += part[:more.start()].rstrip("\n") if more else part
    if not more or int(more[1]) <= at: break
    at = int(more[1])
  title = head.partition("\n")[0].lstrip("# ")
  return "Exa", "", title, re.sub(r"\A\s*# %s\n" % re.escape(title), "", whole)

def tool(server, name, **words):
  """The text that a tool of a server gives."""
  body = ask(server, json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": words}}).encode(), "application/json, text/event-stream")[3].decode()
  got = json.loads(body if body.lstrip().startswith("{") else re.findall(r"(?m)^data: *(.+)$", body)[-1])
  said = "".join(one.get("text", "") for one in (got.get("result") or {}).get("content", []))
  if "error" in got or got["result"].get("isError"): raise ValueError(said or got["error"].get("message"))
  return said

def by_parallel(words):
  for one in json.loads(tool(PARALLEL, "web_search", objective=words, search_queries=[words])).get("results", []): yield one.get("title"), one["url"], one.get("publish_date"), "\n\n".join(one.get("excerpts") or [])

def by_exa(words):
  said = tool(EXA, "web_search_exa", query=words, numResults=8)
  return re.findall(r"(?s)(?:\A|\n---\n\n)Title: ([^\n]*)\nURL: (\S+)\n(?:Published: (\S+)\n)?(.*?)(?=\n---\n\nTitle: |\Z)", said)

def search(words):
  faults = []
  for finds in by_parallel, by_exa:
    try:
      if told := [f"## {title or url}\n{url}{', ' + day[:10] if day else ''}\n\n{text[:EXCERPT].strip()}{' [...]' * (len(text) > EXCERPT)}\n" for title, url, day, text in finds(words)]: return "\n".join(told)
    except (OSError, ValueError, KeyError, IndexError) as x: faults.append(str(x))
  if len(faults) == 2: raise ValueError("Parallel: %s. Exa: %s" % tuple(faults))
  return "The search found nothing. Try other words.\n"

if __name__ == "__main__":
  what, about, *how = sys.argv[1:]
  sys.stdout.reconfigure(encoding="utf-8")
  try: sys.stdout.write(page(about, bool(how)) if what == "page" else search(about))
  except (OSError, ValueError, KeyError, IndexError) as x: sys.exit(f"{about}: {getattr(x, 'reason', x)}" + (f" ({x.code})" if hasattr(x, "code") else ""))
