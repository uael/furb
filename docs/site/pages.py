"""The pages Start, Functions and Kits of the website, made from start.md, functions.md and kits.md, and its blog, made from blog/ beside them, in the frame of index.html: python3 pages.py DOCS OUT, with the folder docs of furb and the library markdown."""
import base64, json, datetime, html, os, pathlib, re, shutil, sys, urllib.request
import markdown
from inks import code, field, shown
docs, out = map(pathlib.Path, sys.argv[1:3])
first = (pathlib.Path(__file__).resolve().parent / "index.html").read_text()
frame = lambda name: re.search(rf"<{name}>.*?</{name}>", first, re.S)[0]
BLOB = "https://github.com/uael/furb/blob/main/"
KIT = os.environ.get("KITS", "https://raw.githubusercontent.com/uael/furb-{}/main/")  # where a kit lies, as KITS="file:///../furb-{}/" for what is not out yet
slug = lambda text, _="-": re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")  # as GitHub names a heading, so its links hold here too
dated = lambda day: f"{int(day[8:])} {datetime.date.fromisoformat(day):%B %Y}"  # as an article says its day

def link(found):
  to = found[1]
  if to.startswith("../README.md"): to = "https://github.com/uael/furb" + to[12:]
  elif to.split("#")[0] in ("start.md", "functions.md", "kits.md"): to = to.replace(".md", ".html")
  elif not re.match("https?:|#", to): to = BLOB + to.removeprefix("../") if to.startswith("../") else BLOB + "docs/" + to
  return f"]({to})"

sides = lambda data: [1 + int.from_bytes(data[at:at + 3], "little") for at in (24, 27)]  # of a WebP
size = lambda data: 'width="{}" height="{}"'.format(*sides(data))  # so that a picture keeps its place while it loads

def picture(name, own=""):
  """The one that the README of this kit shows, with its words, or that in kits/ here for one that comes with furb. A press opens it alone, where a phone can go near."""
  here = pathlib.Path(__file__).with_name("kits") / f"{name}.webp"
  if own and not here.exists(): return ""
  def taken(file):
    try: return urllib.request.urlopen(KIT.format(name) + file, timeout=30).read()
    except OSError as why: sys.exit(f"{KIT.format(name)}{file}: {why}. The page Kits shows each kit as its repository does")
  if not (shows := ["", own] if own else re.search(r'<img src="window.webp"[^>]* alt="(.*?)"', taken("README.md").decode())): return ""
  (out / "kits").mkdir(exist_ok=True)
  (file := out / "kits" / f"{name}.webp").write_bytes(data := here.read_bytes() if own else taken("window.webp"))
  wide, high = sides(data)
  return f'<a class="shot" href="kits/{file.name}"><img src="kits/{file.name}" {size(data)} style="max-width: {640 * wide // high}px" loading="lazy" alt="{shows[1]}"></a>'  # none is higher than a screen

def kit(row):
  name, says = (one.strip() for one in row.strip("| ").split(" | ", 1))
  own, to = re.fullmatch(r"\[(.+)\]\((.+)\)", name).groups()
  line = "" if to.startswith(BLOB) else "/install " + to.removeprefix("https://github.com/").removeprefix("uael/furb-")  # one that comes with furb stands in its folder
  title = f'<a href="{to.replace("/blob/", "/tree/")}">{html.escape(own)}</a>'
  return f'<li><div><h3>{title}</h3>{markdown.markdown(says)}' + (f'<button type="button" class="copy"><code>{line}</code><span>Copy</span></button>' if line else "") + "</div>" + (picture(line.split()[1]) if line else picture(to.split("/")[-1], f"furb with the kit {own}")) + "</li>"

def lay(name, title, about, inner, image="share.png", draft=False):
  """One page in the frame of the first one, with what a shared link of it shows. No search engine lists a draft."""
  if raw := re.search("[^\n]*`[^\n]*", re.sub(r"<!--.*?-->|<(pre|code|button)\b.*?</\1>|<[^>]+>", "", inner, flags=re.S)): sys.exit(f"{name}.md: this stands on the page with its signs, and not as code: {raw[0][:200]}")
  here, says = f"https://uael.github.io/furb/{name}.html", html.escape(about)
  head = first[:first.index("<section")].replace('<link rel="stylesheet" href="first.css">\n', "")  # the look of the first page is its own
  for old, new in [(r"<title>.*?</title>", f"<title>{html.escape(title)}</title>"), (r'(rel="canonical" href=|og:url" content=)".*?"', rf'\1"{here}"'), (r'(name="description" content=|og:description" content=)".*?"', rf'\1"{says}"'),
                   (r'(og:title" content=)".*?"', rf'\1"{html.escape(title)}"'), (r'(og:image" content=".*/)[^/"]+"', rf'\1{image}"')]: head = re.sub(old, new, head)
  if draft: head = head.replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"')
  top = header.replace(f'href="{name}.html"', f'href="{name}.html" aria-current="page"')
  h1 = re.search(r"<h1.*?</h1>", inner, re.S)[0]
  (out / f"{name}.html").write_text(f"{head}<div class=\"band\">\n{scene}\n{top}\n{h1}\n</div>\n<main class=\"doc\">\n{inner.replace(h1, '', 1)}\n</main>\n{frame('footer')}\n<script src=\"copy.js\"></script>\n<script type=\"module\" src=\"mark.js\"></script>\n</html>\n")

def block(found):
  of, text = found[1], html.unescape(found[2]).rstrip("\n")
  if not of and text.startswith("/"): of = "sh"  # what one types in furb stands on a plate, as in a shell
  if of: return field(text, of)
  said = f'<pre class="said"><code>{shown(text)}</code></pre>'
  typed = "\n".join(one[2:] for one in text.split("\n") if one.startswith("$ ") and not re.search(r", exit \d", one))  # what furb itself says of a command begins with the same sign
  return f'<div class="panel line">{said}<button type="button" class="copy" data-line="{html.escape(typed)}">Copy</button></div>' if typed else said

def film(found):
  """A recorded window of this repository keeps its place while it loads, and a phone gets the one that was taken narrow."""
  wide, narrow = docs / f"{found[1]}.webp", docs / f"{found[1]}-narrow.webp"
  made = found[0].replace("<img ", f"<img {size(wide.read_bytes())} ")
  return f'<picture><source media="(max-width: 700px)" srcset="https://raw.githubusercontent.com/uael/furb/main/docs/{found[1]}-narrow.webp" {size(narrow.read_bytes())}>{made}</picture>' if narrow.exists() else made

INKS = {"#1f2328": "var(--ink)", "#59636e": "var(--dim)", "#8a63e6": "light-dark(#8a63e6, #bfa8ff)", "#9a94aa": "light-dark(#9a94aa, #7f7a90)"}

def chart(found):
  """A chart of docs/ stands in the page itself, in the colors that the reader chose there, and narrow on a phone."""
  both = [(docs / f"{found[1]}{form}.svg").read_text() for form in ("", "-narrow")]
  for old, new in INKS.items(): both = [one.replace(f'"{old}"', f'"{new}"') for one in both]
  return f'<span class="chart-wide">{both[0]}</span><span class="chart-slim">{both[1]}</span>'

def drawn(text, post=False):
  text = re.sub(r"> \[!WARNING\]\n", "> **Warning**\n>\n", text)
  made = markdown.markdown(text, extensions=["tables", "fenced_code", "toc"], extension_configs={"toc": {"slugify": slug}}).replace("<table>", '<div class="scrolls"><table>').replace("</table>", "</table></div>")
  made = re.sub(r'<pre><code(?: class="language-(\w+)")?>(.*?)</code></pre>', block, made, flags=re.S)
  made = re.sub(r'<img [^>]*src="https://raw.githubusercontent.com/uael/furb/main/docs/((?:blog/)?\w+)\.webp"[^>]*>', film, made)
  made = re.sub(r'<img [^>]*src="https://raw.githubusercontent.com/uael/furb/main/docs/(\w+)\.svg"[^>]*>', chart, made)
  made = re.sub(r"<blockquote>(?=\s*<p>(?:<[^>]+>\s*)*Warning)", '<blockquote class="warning">', made)
  if post: made = made.replace("<blockquote>", '<blockquote class="told">')  # an article tells what somebody wrote, and nobody types that again
  return re.sub("<blockquote>(.*?)</blockquote>", lambda found: field("\n\n".join(html.unescape(re.sub("<.*?>", "", one)) for one in re.findall("<p>(.*?)</p>", found[1], re.S))), made, flags=re.S)  # a message to furb is typed too

def parts(body): return '<nav class="on" aria-label="On this page">' + "".join(f'<a href="#{at}">{says}</a>' for at, says in re.findall(r'<h2 id="(.+?)">(.+?)</h2>', body)) + "</nav>"

def page(name, title, about, extra=""):
  text = re.sub(r"\]\(([^)]+)\)", link, (docs / f"{name}.md").read_text())
  if name == "kits": text = re.sub(r"\| Kit \| What it does \|\n\|.*\n((?:\|.*\n)+)", lambda found: '\n<ul class="kits">' + "".join(map(kit, found[1].splitlines())) + "</ul>\n", text)
  body = drawn(text)
  lay(name, title, about, f"{parts(body)}\n<article>\n{body.replace('</h1>', '</h1>' + extra, 1)}\n</article>")

def blog(files, out_now):
  """Each file NAME.md is `# Its title`, a line `*Its writer, the day*`, and the text, whose first paragraph a shared link and the list show. A picture NAME.png beside it is that of the link. One of HIDDEN is built too, for who has its address: the list shows it only while nothing else is out, and no other page links there."""
  told = []
  for file in files:
    name, draft = file.stem, file not in out_now
    text = rest = file.read_text()
    has = []
    for lacks, form in ("its first line, # title", r"# (.+)\n+"), ("its line *Writer, 2 January 2027*", r"\*(.+?), (\d+ \w+ \d{4})\*\n+"), ("a first paragraph", r"(?!#)((?:.+\n)+)"):
      if not (m := re.match(form, rest)): sys.exit(f"{file.name} lacks {lacks}")
      has += m.groups(); rest = rest[m.end():]
    title, by, day, start = has
    day = datetime.datetime.strptime(day, "%d %B %Y").date().isoformat()
    about = " ".join(re.sub("<.*?>", "", html.unescape(drawn(start))).split())
    image = f"{name}.png" if file.with_name(f"{name}.png").exists() else "share.png"
    lay(name, title, about, f"{parts(body := drawn(text, post=True))}\n<article class=\"post\">\n{body}\n</article>", image, draft)
    if not (draft and out_now): told.append((day, name, title, by, about))
  told.sort(reverse=True)
  for one in files[0].parent.glob("*"):
    if one.suffix != ".md": shutil.copy(one, out)
  rows = "".join(f'<li><h2><a href="{name}.html">{html.escape(title)}</a></h2><p class="small"><time datetime="{day}">{dated(day)}</time></p><p>{html.escape(about)}</p></li>' for day, name, title, _, about in told)
  feed = '\n<p class="small"><a href="feed.xml">Feed</a></p>'
  lay("blog", "The blog of furb", "What is new in furb, and why it is made as it is.", f'<article><h1>Blog</h1>\n<ul class="posts">{rows}</ul>{feed * bool(out_now)}</article>', draft=not out_now)
  if not out_now: return
  at = "https://uael.github.io/furb/"
  (out / "feed.xml").write_text(f'<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom"><title>furb</title><id>{at}blog.html</id><link href="{at}blog.html"/><link rel="self" href="{at}feed.xml"/><updated>{told[0][0]}T00:00:00Z</updated>' + "".join(
    f'<entry><title>{html.escape(title)}</title><id>{at}{name}.html</id><link href="{at}{name}.html"/><updated>{day}T00:00:00Z</updated><author><name>{html.escape(by)}</name></author><summary>{html.escape(about)}</summary></entry>' for day, name, title, by, about in told) + "</feed>\n")
  (out / "index.html").write_text(first.replace("<link rel=\"stylesheet\"", '<link rel="alternate" type="application/atom+xml" href="feed.xml">\n<link rel="stylesheet"', 1))

HIDDEN = {"all-i-wanted-was-a-while-loop"}  # online for who has the address, and listed nowhere, until its writer says that it is out
posts = [*docs.glob("blog/*.md")]
out_now = [one for one in posts if one.stem not in HIDDEN]
if out_now: first = first.replace('<a href="https://github.com/uael/furb">', '<a href="blog.html">Blog</a><a href="https://github.com/uael/furb">')  # in the header and in the footer
header, scene = frame("header"), re.search(r'<div class="scene".*?</div>', first, re.S)[0]
if posts: blog(posts, out_now)
page("start", "Getting started with furb", "A first session with furb: connect a model, give it a real task, step in while it works, leave and come back.")
page("functions", "Turn a recurring task into a function", "How a task that comes back every few weeks becomes a function, then a skill that furb finds by itself, then a weekly run.")
page("kits", "Kits for furb", "Each kit adds one thing to furb: a command, a page in the window, or something that your agents can do.", '\n<input type="search" id="find" placeholder="Find a kit" aria-label="Find a kit"><p id="none" hidden>No kit here does that. Type <code>/store</code> in furb to find those that others made, or ask your agent to make one.</p>')
for one in sorted(out.glob("*.html")):  # a window and what a program said are looked at, and all else that stands alone is there to take
  for found in re.finditer(r'<pre(?! class="(?:w |said"))[^>]*>.*?</pre>(<button type="button" class="copy">)?|\bline"><(?!pre|(?:(?!</div>).)*?class="copy")|<blockquote>', one.read_text(), re.S):
    if not found[1]: sys.exit(f"{one.name}: nobody can copy {found[0][:90]!r}. Make it by field() of inks.py")

# The logo is there with the first letters of a page: a tiny picture of it goes along in the text, until the large one has come
tiny = "data:image/webp;base64," + base64.b64encode((docs / "site/play/fur-40.webp").read_bytes()).decode()
for one in out.glob("*.html"): one.write_text(one.read_text().replace("url(play/fur-40.webp)", f"url({tiny})"))
