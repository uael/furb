"""The inks of code as the window of furb draws them, and the fields that one copies, for the first page and for each page of words."""
import html, re
QUOTED = r'(?:\b[rf]{1,2})?"""[\s\S]*?"""|(?:\b[rf]{1,2})?\'{3}[\s\S]*?\'{3}|(?:\b[rf]{1,2})?"(?:\\.|[^"\\\n])*"|(?:\b[rf]{1,2})?\'(?:\\.|[^\'\\\n])*\''
WORDS = "async await def class for in if elif else return raise not and or import from as with while None True False lambda".split()
FORMS = {
  "python": [("c", r"#.*"), ("s", QUOTED), ("k", rf"\b(?:{'|'.join(WORDS)})\b"), ("n", r"\b\d[\d.]*\b"), ("f", r"\b\w+(?=\()")],
  "sh": [("c", r"(?:^|(?<=\s))#.*"), ("s", QUOTED), ("f", r"^[\w./~-]+|(?<=&& )[\w./~-]+|(?<=\| )[\w./~-]+")],
  "markdown": [("k", r"^[ \t]*[\w-]+(?=:)"), ("s", r"`[^`]*`"), ("c", r"^---$")],
}
def code(text, of="python"):
  "Code with its inks, line for line. Of another language it stays plain"
  if of not in FORMS: return html.escape(text, quote=False)
  form = re.compile("|".join(f"(?P<{name}>{one})" for name, one in FORMS[of]), re.M)
  out, last = [], 0
  for m in form.finditer(text):
    out += [html.escape(text[last:m.start()], quote=False), "\n".join(f'<i class="{m.lastgroup}">{html.escape(row, quote=False)}</i>' for row in m[0].split("\n"))]; last = m.end()  # a text over several lines keeps its ink on each
  return "".join(out) + html.escape(text[last:], quote=False)
def hung(rows):
  "Each row, which goes on below its own beginning where it is too long"
  plain = lambda row: re.sub("<.*?>", "", row)
  return "".join(f'<span style="--i:{len(plain(row)) - len(plain(row).lstrip())}">{row}\n</span>' for row in rows)
def field(text, of="sh", mark=""):
  "What one types, on a plate, or saves, on a panel, with its Copy. Each page makes every such field here, and pages.py refuses a site with another"
  inside = html.escape(text, quote=False) if of == "sh" else hung(code(text, of).split("\n"))
  on, named = "plate" if of == "sh" else "panel", mark and f' class="{mark}"'
  return f'<div class="{on} line"><pre{named}><code>{inside}</code></pre><button type="button" class="copy">Copy</button></div>'
def shown(text):
  "What stands in a shell or the window of furb, with the inks of its rows: a command, the code of a change, and how many lines came and went"
  def inked(line):
    if line.startswith("$ ") and not re.search(r", exit \d", line): return f'<i class="c">$</i> {code(line[2:], "sh")}'
    if m := re.match(r"(\s+\d+)( [-+\u2212 ])( .*)$", line): return f'<i class="c">{m[1]}</i>' + (f'<i class="{"new" if "+" in m[2] else "old"}">{m[2]}</i>' if m[2].strip() else m[2]) + code(m[3])
    return re.sub(r"(?<= )([-+\u2212])\d+\b", lambda n: f'<i class="{"new" if n[1] == "+" else "old"}">{n[0]}</i>', html.escape(line, quote=False)) if line.startswith("\u25b8") else html.escape(line, quote=False)
  return hung(map(inked, text.split("\n")))
