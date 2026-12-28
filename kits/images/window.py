"""images, in the window: what he pastes from the clipboard is a picture in his draft at once, and each picture and film shows where the talk names it."""
draft = state("draft")
FILM = re.compile(r"\.(gif|mp4|m4v|mov|webm|mkv|avi)$", re.I)
ready, since = set(), {}  # the files that a terminal can draw as they are, and when each film began

def things():
  """Each picture in the draft, as [the sign that stands for it, its path, its name]."""
  return [[chr(0xE000 + n), what, name] for n, (kind, what, name) in enumerate(draft.things or []) if kind == "picture" and chr(0xE000 + n) in draft.text]

@key("ctrl+v")
def pastes():
  """Paste the copied image"""
  path = f"$FURB_HOME/images/{me.now * 1000:.0f}.png"  # it has its place before it is there, so he can send his words at once
  one("Input").type("paste", path)
  send("look", kit="images", name="clip", words=[path], then=lambda words, why: lands(path, words, why))
key("paste")(pastes)  # a terminal that has only an image to paste gives an empty text

def lands(path, words, why):
  """With no image on the clipboard its words stand in the place of the picture."""
  for sign, at, _ in things() if words or why else ():
    if at == path: draft.text, draft.caret = draft.text.replace(sign, words or ""), min(draft.caret, len(draft.text)) + len(words or "") - 1
  if why: notice(f"no image: {why.strip().split(chr(10))[-1]}", "warn", 12)

@command
def image(path: "image" = ""):
  """Put an image into the message: the copied one, or the file at a path"""
  if not path: return pastes()
  path = path.removeprefix("@")
  one("Input").type("paste", '"' + (path if path[0] in "/~$" else f"{rooted()}/{path}") + '"')

def strip(those):
  """Pictures in one row, as many as fit, with the count of the rest."""
  fit = max(1, (me.width - 4) // 30)
  return row(text("", w=2), *[column(picture(path, name, 24), w=30) for path, name in those[:fit]], text((f"+{len(those) - fit}" if those[fit:] else "", "dim"), grow=True))

def unseen():
  """The row over his words when the model of this session takes no images, as its provider says. Where nobody knows it there is none."""
  model = view.talk.state.get("model", "")
  own = max((m for m in given("models", 60) or [] if f"{model}/".startswith(m["name"] + "/")), key=lambda m: len(m["name"]), default={})
  return [row(text("", w=2), text((f"{own['name'].rpartition('/')[2]} sees no images and reads only the name   ", "warn"), ("another model", "link", "view model"), grow=True))] if own.get("takes") is not None and "image" not in own["takes"] else []

@draws("input")
def beside_words(below):
  those = [thing[1:] for thing in things()]
  over = those and [*unseen(), *[strip(those)] * bool(me.cell and me.height >= 30)]
  return column(*over, below()) if over else below()

@draws("call look")
def looked(below, b):
  """What an agent looked at is a picture below its call."""
  if b.words[:2] != ["images", "see"] or not (m := re.search(r"\[image (\w+\.\w+)\]", str(b.value))): return below()
  return picture(f"$FURB_HOME/images/{m[1]}", b.words[2][0].rpartition("/")[2]) or below()

def leads(node, was, to): return [leads(x, was, to) for x in node] if isinstance(node, (list, tuple)) else to if node == was else node

@draws("picture")
def drawn(below, path, name="", wide=0):
  """Each kind of image, by the PNG that look.py makes of it. A film plays twice, and again while the pointer rests on it: one that never ends would draw the page all day."""
  if path in ready: return below()
  film, own = FILM.search(path), f"file {path}"
  got = (look("images", "shown", path, every=600) or {}) if me.cell else {"why": ""}
  frames, each, n = got.get("frames"), got.get("each"), 0
  if not frames:
    if me.cell and "why" not in got: look("images", "shown", path, every=0.3); again(0.4)
    return text(*[(*icon("folded", "accent"), own)] * bool(film), (name or path, "link", own), (f"  {got.get('why', 'loading the image')}", "faint"))
  ready.update(frames)
  if each:
    late, long = [one_ for one_ in frames if not getattr(shots.get(one_), "size", None)], each * len(frames)
    for one_ in late[:4]: picture(one_, name, wide)  # which asks for its bytes
    if late: again(0.2)
    elif path not in since or me.rests.removeprefix("tell ") == own and me.now - since[path] > long: since[path] = me.now
    if not late and me.focused and (gone := me.now - since[path]) < 2 * long: n = int(gone / each) % len(frames); again(each)
  return leads(picture(frames[n], name, wide), f"file {frames[n]}", own)
