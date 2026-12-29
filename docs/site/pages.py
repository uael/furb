"""The pages Start and Kits of the website, made from start.md and kits.md in the frame of index.html: python3 pages.py DOCS OUT, with the folder docs of furb and the library markdown."""
import html, pathlib, re, sys
import markdown
docs, out = map(pathlib.Path, sys.argv[1:3])
first = (pathlib.Path(__file__).resolve().parent / "index.html").read_text()
frame = lambda name: re.search(rf"<{name}>.*?</{name}>", first, re.S)[0]
BLOB = "https://github.com/uael/furb/blob/main/"
slug = lambda text, _="-": re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")  # as GitHub names a heading, so its links hold here too

def link(found):
  to = found[1]
  if to.startswith("../README.md"): to = "https://github.com/uael/furb" + to[12:]
  elif to in ("start.md", "kits.md"): to = to[:-2] + "html"
  elif not re.match("https?:|#", to): to = BLOB + to.removeprefix("../") if to.startswith("../") else BLOB + "docs/" + to
  return f"]({to})"

def kit(row):
  name, says = (one.strip() for one in row.strip("| ").split(" | ", 1))
  at = re.match(r"\[(.+)\]\(https://github.com/(.+)\)", name)
  line = f"/install {at[2]}" if at else ""
  title = f'<a href="https://github.com/{at[2]}">{html.escape(at[1])}</a>' if at else html.escape(name)
  return f'<li><h3>{title}</h3><p>{html.escape(says, False)}</p>' + (f'<button type="button" class="copy" data-line="{line}"><code>{line}</code><span>Copy</span></button>' if line else "") + "</li>"

def page(name, title, about, extra=""):
  text = re.sub(r"\]\(([^)]+)\)", link, (docs / f"{name}.md").read_text())
  text = re.sub(r"> \[!WARNING\]\n", "> **Warning**\n>\n", text)
  if name == "kits": text = re.sub(r"\| Kit \| What it does \|\n\|.*\n((?:\|.*\n)+)", lambda found: '\n<ul class="kits">' + "".join(map(kit, found[1].splitlines())) + "</ul>\n", text)
  body = markdown.markdown(text, extensions=["tables", "fenced_code", "toc"], extension_configs={"toc": {"slugify": slug}}).replace("<table>", '<div class="scrolls"><table>').replace("</table>", "</table></div>")
  heads = re.findall(r'<h2 id="(.+?)">(.+?)</h2>', body)
  aside = '<nav class="on" aria-label="On this page">' + "".join(f'<a href="#{at}">{says}</a>' for at, says in heads) + "</nav>"
  head = first[:first.index("<header>")]
  head = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", head).replace('href="https://uael.github.io/furb/"', f'href="https://uael.github.io/furb/{name}.html"')
  head = re.sub(r'(name="description" content=|og:description" content=)".*?"', rf'\1"{about}"', head)
  head = re.sub(r'(og:title" content=)".*?"', rf'\1"{title}"', head).replace('content="https://uael.github.io/furb/"', f'content="https://uael.github.io/furb/{name}.html"')
  top = frame("header").replace(f'href="{name}.html"', f'href="{name}.html" aria-current="page"')
  (out / f"{name}.html").write_text(f"{head}{top}\n<main class=\"doc\">\n{aside}\n<article>\n{body.replace('</h1>', '</h1>' + extra, 1)}\n</article>\n</main>\n{frame('footer')}\n<script src=\"copy.js\"></script>\n</html>\n")

page("start", "Getting started with furb", "A first session with furb: connect a model, give it a real task, step in while it works, leave and come back.")
page("kits", "Kits for furb", "Each kit adds one thing to furb: a command, a page in the window, or something that your agents can do.", '\n<input type="search" id="find" placeholder="Find a kit" aria-label="Find a kit"><p id="none" hidden>No kit here does that. Type <code>/store</code> in furb to find those that others made, or ask your agent to make one.</p>')
