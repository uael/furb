"""The pages Start, Functions and Kits of the website, made from start.md, functions.md and kits.md, and its blog, made from blog/, in the frame of index.html: python3 pages.py DOCS OUT, with the folder docs of furb and the library markdown."""
import json, datetime, html, pathlib, re, shutil, sys
import markdown
from inks import code, field, shown
docs, out = map(pathlib.Path, sys.argv[1:3])
first = (pathlib.Path(__file__).resolve().parent / "index.html").read_text()
frame = lambda name: re.search(rf"<{name}>.*?</{name}>", first, re.S)[0]
BLOB = "https://github.com/uael/furb/blob/main/"
slug = lambda text, _="-": re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")  # as GitHub names a heading, so its links hold here too
dated = lambda day: f"{int(day[8:])} {datetime.date.fromisoformat(day):%B %Y}"  # as an article says its day

def link(found):
  to = found[1]
  if to.startswith("../README.md"): to = "https://github.com/uael/furb" + to[12:]
  elif to.split("#")[0] in ("start.md", "functions.md", "kits.md"): to = to.replace(".md", ".html")
  elif not re.match("https?:|#", to): to = BLOB + to.removeprefix("../") if to.startswith("../") else BLOB + "docs/" + to
  return f"]({to})"

def kit(row):
  name, says = (one.strip() for one in row.strip("| ").split(" | ", 1))
  own, to = re.fullmatch(r"\[(.+)\]\((.+)\)", name).groups()
  line = "" if to.startswith(BLOB) else "/install " + to.removeprefix("https://github.com/").removeprefix("uael/furb-")  # one that comes with furb stands in its folder
  title = f'<a href="{to.replace("/blob/", "/tree/")}">{html.escape(own)}</a>'
  return f'<li><h3>{title}</h3>{markdown.markdown(says)}' + (f'<button type="button" class="copy"><code>{line}</code><span>Copy</span></button>' if line else "") + "</li>"

def lay(name, title, about, inner, image="share.png"):
  """One page in the frame of the first one, with what a shared link of it shows."""
  if raw := re.search("[^\n]*`[^\n]*", re.sub(r"<!--.*?-->|<(pre|code|button)\b.*?</\1>|<[^>]+>", "", inner, flags=re.S)): sys.exit(f"{name}.md: this stands on the page with its signs, and not as code: {raw[0][:200]}")
  here, says = f"https://uael.github.io/furb/{name}.html", html.escape(about)
  head = first[:first.index("<header>")]
  for old, new in [(r"<title>.*?</title>", f"<title>{html.escape(title)}</title>"), (r'(rel="canonical" href=|og:url" content=)".*?"', rf'\1"{here}"'), (r'(name="description" content=|og:description" content=)".*?"', rf'\1"{says}"'),
                   (r'(og:title" content=)".*?"', rf'\1"{html.escape(title)}"'), (r'(og:image" content=".*/)[^/"]+"', rf'\1{image}"')]: head = re.sub(old, new, head)
  top = header.replace(f'href="{name}.html"', f'href="{name}.html" aria-current="page"')
  (out / f"{name}.html").write_text(f"{head}{top}\n<main class=\"doc\">\n{inner}\n</main>\n{frame('footer')}\n<script src=\"copy.js\"></script>\n</html>\n")

def block(found):
  of, text = found[1], html.unescape(found[2]).rstrip("\n")
  if not of and text.startswith("/"): of = "sh"  # what one types in furb stands on a plate, as in a shell
  if of: return field(text, of)
  said = f'<pre class="said"><code>{shown(text)}</code></pre>'
  typed = "\n".join(one[2:] for one in text.split("\n") if one.startswith("$ ") and not re.search(r", exit \d", one))  # what furb itself says of a command begins with the same sign
  return f'<div class="panel line">{said}<button type="button" class="copy" data-line="{html.escape(typed)}">Copy</button></div>' if typed else said

def drawn(text):
  text = re.sub(r"> \[!WARNING\]\n", "> **Warning**\n>\n", text)
  made = markdown.markdown(text, extensions=["tables", "fenced_code", "toc"], extension_configs={"toc": {"slugify": slug}}).replace("<table>", '<div class="scrolls"><table>').replace("</table>", "</table></div>")
  made = re.sub(r'<pre><code(?: class="language-(\w+)")?>(.*?)</code></pre>', block, made, flags=re.S)
  made = re.sub(r"<blockquote>(?=\s*<p>(?:<[^>]+>\s*)*Warning)", '<blockquote class="warning">', made)
  return re.sub("<blockquote>(.*?)</blockquote>", lambda found: field("\n\n".join(html.unescape(re.sub("<.*?>", "", one)) for one in re.findall("<p>(.*?)</p>", found[1], re.S))), made, flags=re.S)  # a message to furb is typed too

def page(name, title, about, extra=""):
  text = re.sub(r"\]\(([^)]+)\)", link, (docs / f"{name}.md").read_text())
  if name == "kits": text = re.sub(r"\| Kit \| What it does \|\n\|.*\n((?:\|.*\n)+)", lambda found: '\n<ul class="kits">' + "".join(map(kit, found[1].splitlines())) + "</ul>\n", text)
  body = drawn(text)
  aside = '<nav class="on" aria-label="On this page">' + "".join(f'<a href="#{at}">{says}</a>' for at, says in re.findall(r'<h2 id="(.+?)">(.+?)</h2>', body)) + "</nav>"
  lay(name, title, about, f"{aside}\n<article>\n{body.replace('</h1>', '</h1>' + extra, 1)}\n</article>")

def blog(files):
  """Each file DAY-NAME.md is `# Its title`, a line `*Its writer, the day*`, and the text, whose first paragraph a shared link and the list show. A picture NAME.png beside it is that of the link."""
  told = []
  for file in sorted(files, reverse=True):
    day, name = file.stem[:10], file.stem[11:]
    text = rest = file.read_text()
    has = []
    for lacks, form in ("its first line, # title", r"# (.+)\n+"), ("its line *Writer, day*", r"\*(.+?), .+\*\n+"), ("a first paragraph", r"(?!#)((?:.+\n)+)"):
      if not (m := re.match(form, rest)): sys.exit(f"{file.name} lacks {lacks}")
      has.append(m[1]); rest = rest[m.end():]
    title, by, start = has
    about = " ".join(re.sub("<.*?>", "", html.unescape(drawn(start))).split())
    image = f"{name}.png" if file.with_name(f"{name}.png").exists() else "share.png"
    lay(name, title, about, f"<article class=\"post\">\n{drawn(text)}\n</article>", image)
    told.append((day, name, title, by, about))
  for one in files[0].parent.glob("*"):
    if one.suffix != ".md": shutil.copy(one, out)
  rows = "".join(f'<li><h2><a href="{name}.html">{html.escape(title)}</a></h2><p class="small"><time datetime="{day}">{dated(day)}</time></p><p>{html.escape(about)}</p></li>' for day, name, title, _, about in told)
  lay("blog", "The blog of furb", "What is new in furb, and why it is made as it is.", f'<article><h1>Blog</h1>\n<ul class="posts">{rows}</ul>\n<p class="small"><a href="feed.xml">Feed</a></p></article>')
  at = "https://uael.github.io/furb/"
  (out / "feed.xml").write_text(f'<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom"><title>furb</title><id>{at}blog.html</id><link href="{at}blog.html"/><link rel="self" href="{at}feed.xml"/><updated>{told[0][0]}T00:00:00Z</updated>' + "".join(
    f'<entry><title>{html.escape(title)}</title><id>{at}{name}.html</id><link href="{at}{name}.html"/><updated>{day}T00:00:00Z</updated><author><name>{html.escape(by)}</name></author><summary>{html.escape(about)}</summary></entry>' for day, name, title, by, about in told) + "</feed>\n")
  (out / "index.html").write_text(first.replace("<link rel=\"stylesheet\"", '<link rel="alternate" type="application/atom+xml" href="feed.xml">\n<link rel="stylesheet"', 1))

posts = [*pathlib.Path(__file__).resolve().parent.glob("blog/????-??-??-*.md")]
if posts: first = first.replace('<a href="https://github.com/uael/furb">', '<a href="blog.html">Blog</a><a href="https://github.com/uael/furb">')  # in the header and in the footer
header = frame("header")
if posts: blog(posts)
page("start", "Getting started with furb", "A first session with furb: connect a model, give it a real task, step in while it works, leave and come back.")
page("functions", "Turn a recurring task into a function", "How a task that comes back every few weeks becomes a function, then a skill that furb finds by itself, then a weekly run.")
page("kits", "Kits for furb", "Each kit adds one thing to furb: a command, a page in the window, or something that your agents can do.", '\n<input type="search" id="find" placeholder="Find a kit" aria-label="Find a kit"><p id="none" hidden>No kit here does that. Type <code>/store</code> in furb to find those that others made, or ask your agent to make one.</p>')
for one in sorted(out.glob("*.html")):  # a window and what a program said are looked at, and all else that stands alone is there to take
  for found in re.finditer(r'<pre(?! class="(?:w |said"))[^>]*>.*?</pre>(<button type="button" class="copy">)?|\bline"><(?!pre)|<blockquote>', one.read_text(), re.S):
    if not found[1]: sys.exit(f"{one.name}: nobody can copy {found[0][:90]!r}. Make it by field() of inks.py")

# Whose pages the pictures of the first page show, as their licenses ask
linked = lambda title, to: f'<a href="{html.escape(to)}">{html.escape(title)}</a>'
sources = json.loads(pathlib.Path(__file__).with_name("pictures.json").read_text())
lay("pictures", "The screenshots on the first page", "The 32 public web pages that the screenshots on the first page show, with their licenses.", '<article><h1>The screenshots on the first page</h1>\n<p>They show 32 public web pages, as they stood on 31 December 2026. The run was recorded six times. An early one found no files and stopped, which is fixed since. The others took 23 to 78 seconds.</p>\n<ul class="kits">' + "\n".join(
  f"<li><h3>{html.escape(whose)}</h3><p>{', '.join(linked(*one) for one in shown)}.{' ' + (linked(terms, at) if at else terms.capitalize()) + '.' if terms else ''}</p></li>" for whose, terms, at, shown in sources) + "</ul>\n<h2 id=\"game\">The game on the first page</h2>\n<p>furb was asked for Snake twice, once in the sidebar and once above the message box, and made a game both times. In the update beside the game the model wrote its loop as a shell script, not in Python.</p>\n</article>")
