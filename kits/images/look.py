"""Images on this machine: one that a model can read, one that a terminal can draw, the one on the clipboard, and the frames of a film."""
import contextlib, glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time

HOME = os.environ.get("FURB_HOME") or os.path.expanduser("~/.furb/home")
KEPT = os.path.join(HOME, "images")  # where the program that asks a model looks for [image NAME]
EDGE, HEAVY, DRAWN = 1568, 500_000, 3 << 20  # what Claude sees with no loss, what lets a request hold many, and a PNG that goes to a window as it is
WAYS = ("png", 100, 1), ("jpeg", 85, 1), ("jpeg", 50, 1), ("jpeg", 50, .6)  # the kind, its quality and its part of the edge, until one is light
KINDS = {b"\x89PNG": "png", b"\xff\xd8": "jpeg", b"GIF8": "gif", b"RIFF": "webp"}
FILM, FRAMES, WIDE = re.compile(r"\.(gif|mp4|m4v|mov|webm|mkv|avi)$", re.I), 64, 360

def ran(*words, seconds=9):
  """What a program wrote, or nothing when it is not here or fails."""
  if not shutil.which(words[0]): return b""
  got = subprocess.run([str(word) for word in words], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=seconds)
  return b"" if got.returncode else got.stdout

def whole(path, cwd="."): return os.path.abspath(os.path.join(os.path.expanduser(cwd), os.path.expanduser(os.path.expandvars(path))))

def size(path):
  """How wide and how high an image of any kind is, or nothing when no program here opens it."""
  with open(path, "rb") as file: head = file.read(24)
  if head[12:16] == b"IHDR": return [int.from_bytes(head[n:n + 4], "big") for n in (16, 20)]  # a PNG needs no program for that, which takes seconds to begin on a busy machine
  got = ran("sips", "-g", "pixelWidth", "-g", "pixelHeight", path) or b"".join(ran(name, path + "[0]", "-format", "pixelWidth: %w pixelHeight: %h", "info:") for name in ("magick", "convert"))
  return [int(n) for n in re.findall(rb"pixel\w+: (\d+)", got)[:2]]

def make(path, out, edge, quality=100, crop=()):
  """Make an image of the kind of out, at most edge wide and high."""
  if shutil.which("sips"):  # first, since a person waits: it takes a third of the time of ImageMagick
    kind = ["png"] if out.endswith("png") else ["jpeg", "-s", "formatOptions", quality]
    wide, high, right, down = crop or (0, 0, 0, 0)
    # sips takes an offset of 0 0 for none given and cuts the middle. A part of a pixel stands for it, and is rounded away.
    ran("sips", "-s", "format", *kind, *(["-c", high, wide, "--cropOffset", down, right or (not down) * 0.001] if crop else ["-Z", edge]), path, "--out", out)
    if crop and max(wide, high) > edge: ran("sips", "-Z", edge, out)
  else:
    cut = ["-crop", "%dx%d+%d+%d" % tuple(crop), "+repage"] if crop else []
    for name in "magick", "convert": os.path.exists(out) or ran(name, path + "[0]", *cut, "-resize", "%dx%d>" % (edge, edge), "-quality", quality, out)
  return os.path.exists(out)

def keep(name, data):
  """Put it there whole, and let go of what is older than 90 days."""
  os.makedirs(KEPT, exist_ok=True)
  for old in glob.glob(os.path.join(KEPT, "*")):
    with contextlib.suppress(FileNotFoundError):  # another look that runs beside this one moved it to its name, or let go of it
      if time.time() - os.path.getmtime(old) > 90 * 86400: shutil.rmtree(old) if os.path.isdir(old) else os.remove(old)
  path = os.path.join(KEPT, name)
  with open("%s.%d" % (path, os.getpid()), "wb") as file: file.write(data)
  os.replace(file.name, path)
  return path

def light(path, crop=()):
  """The bytes of an image and its kind, small enough for a model."""
  with open(path, "rb") as file: data = file.read()
  full, kind = size(path), next((KINDS[head] for head in KINDS if data.startswith(head)), "")
  if kind and not crop and len(data) <= HEAVY and max(full, default=0) <= EDGE: return data, kind
  edge = min(EDGE, max(crop[:2] or full, default=EDGE))
  with tempfile.TemporaryDirectory() as folder:
    for kind, quality, part in WAYS[kind == "jpeg":]:  # a photo is never light as a PNG
      out = os.path.join(folder, "made." + kind)
      if make(path, out, int(edge * part), quality, crop) and os.path.getsize(out) <= HEAVY:
        with open(out, "rb") as file: return file.read(), kind
  raise ValueError("No program here opens it as an image. For a large photo Linux needs ImageMagick" if not full else "No program here makes it smaller or takes a part of it: install ImageMagick")

def see(path, cwd=".", crop=""):
  """[a name, the size of an image and the line by which a model sees it]. The name is no path, or others take these words for the text of the file."""
  at, end = whole(path, cwd), time.time() + 8
  if crop and not re.match(r"\d+x\d+\+\d+\+\d+$", crop): raise ValueError("crop is WIDTHxHEIGHT+RIGHT+DOWN, as 800x600+0+200, and not " + crop)
  while at.startswith(KEPT) and not os.path.exists(at) and time.time() < end: time.sleep(0.05)  # clip() still writes it
  data, kind = light(at, [int(n) for n in re.findall(r"\d+", crop)])
  name = "%s.%s" % (hashlib.sha256(data).hexdigest(), kind)
  now, full = size(keep(name, data)), size(at)
  return ["image " + path, "x".join(map(str, now)) + (", from " + "x".join(map(str, full))) * (now != full) + "\n[image %s]" % name]

def shown(path):
  """{"frames": the PNG files that a terminal can draw for an image or a film, "each": the seconds of one}, with none while they are made, or {"why"}."""
  try: return drawable(path)
  except (OSError, ValueError) as x:
    if (pasted := re.search(r"/(\d{13})\.png$", path)) and time.time() - int(pasted[1]) / 1000 < 30: return {"frames": []}  # clip() still writes it
    return {"frames": [], "why": getattr(x, "strerror", None) or str(x)}

def drawable(path):
  at = whole(path)
  about = os.stat(at)
  key = os.path.join(KEPT, hashlib.sha256(("%s %d %f" % (at, about.st_size, about.st_mtime)).encode()).hexdigest()[:32])
  if FILM.search(at):
    if os.path.exists(key + ".film"):
      with open(key + ".film") as file: return json.load(file)
    if not os.path.exists(key) or time.time() - os.path.getmtime(key) > 200:  # a film takes longer than a look may, so a program of its own makes them
      os.makedirs(key, exist_ok=True)
      subprocess.Popen([sys.executable, "-B", os.path.abspath(__file__), at, key], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return {"frames": []}
  with open(at, "rb") as file: png = file.read(4) == b"\x89PNG"
  if png and about.st_size <= DRAWN: return {"frames": [at], "each": 0}
  out = key + ".png"
  if not os.path.exists(out):
    os.makedirs(KEPT, exist_ok=True)
    if not make(at, out, min(800, max(size(at), default=800))): raise ValueError("no program here draws it. On Linux install ImageMagick")
  return {"frames": [out], "each": 0}

CLIP = """ObjC.import('AppKit')
function run([out, name]) {
  const board = name ? $.NSPasteboard.pasteboardWithName(name) : $.NSPasteboard.generalPasteboard, file = board.stringForType('public.file-url')
  if (!file.isNil()) return 'file ' + $.NSURL.URLWithString(file).filePathURL.path.js
  let image = board.dataForType('public.png')
  const tiff = board.dataForType('public.tiff'), said = board.stringForType('public.utf8-plain-text')
  if (image.isNil() && !tiff.isNil()) image = $.NSBitmapImageRep.imageRepWithData(tiff).representationUsingTypeProperties(4, $())
  if (!image.isNil() && image.writeToFileAtomically(out, true)) return 'file ' + out
  return said.isNil() ? '' : 'text ' + said.js
}"""

def clip(path, *board):
  """Put the image of the clipboard at this path, and give nothing, or else the words that the clipboard holds."""
  at = whole(path)
  os.makedirs(os.path.dirname(at), exist_ok=True)
  if sys.platform == "darwin":  # a copied file comes before its image, which is only an icon. Each start of osascript takes 0.1 to 0.6 s, so one asks for all
    kind, _, held = ran("osascript", "-l", "JavaScript", "-e", CLIP, at, *board).decode(errors="replace")[:-1].partition(" ")
    if (image := kind == "file" and size(held)) and held != at: keep(os.path.basename(at), open(held, "rb").read())
  else:
    take = lambda kind: ran("wl-paste", "-n", "-t", kind) or ran("xclip", "-selection", "clipboard", "-o", "-t", kind)
    if image := take("image/png"): keep(os.path.basename(at), image)
    else: held = take("text/plain").decode(errors="replace")
  if not image and not held: raise ValueError("the clipboard holds no image" if sys.platform == "darwin" or shutil.which("wl-paste") or shutil.which("xclip") else "furb reads the clipboard by wl-clipboard or xclip. Install one of them")
  return "" if image else held

MAC = """ObjC.import('AppKit'); ObjC.import('AVFoundation'); ObjC.import('CoreMedia')
function run([path, out, most, wide]) {
  const keep = (rep, n) => rep.representationUsingTypeProperties(4, $()).writeToFileAtomically(`${out}/${String(n).padStart(3, '0')}.png`, true)
  if (/\\.gif$/i.test(path)) {
    const rep = $.NSBitmapImageRep.imageRepWithContentsOfFile(path), many = rep.valueForProperty('NSImageFrameCount').js, step = Math.ceil(many / most)
    let long = 0
    for (let n = 0; n < many; n++) {
      rep.setPropertyWithValue('NSImageCurrentFrame', n); long += rep.valueForProperty('NSImageCurrentFrameDuration').js
      if (n % step == 0) keep(rep, n / step)
    }
    return long / Math.ceil(many / step)
  }
  const film = $.NSClassFromString('AVURLAsset').assetWithURL($.NSURL.fileURLWithPath(path)), long = $.CMTimeGetSeconds(film.duration), each = Math.max(1 / 8, long / most)
  const made = $.NSClassFromString('AVAssetImageGenerator').assetImageGeneratorWithAsset(film)
  made.appliesPreferredTrackTransform = true; made.maximumSize = {width: +wide, height: +wide}
  made.requestedTimeToleranceBefore = made.requestedTimeToleranceAfter = $.CMTimeMakeWithSeconds(each / 2, 600)
  for (let n = 0; n * each < long && n < most; n++) keep($.NSBitmapImageRep.alloc.initWithCGImage(made.copyCGImageAtTimeActualTimeError($.CMTimeMakeWithSeconds(n * each, 600), null, null)), n)
  return each
}"""

def film(path, out):
  """Lay the frames of a film into a folder, by ffmpeg or else by macOS itself, and say beside it which and how long each stays. A long one runs faster, so that something moves."""
  long = ran("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path, seconds=60).strip()
  each = max(1 / 8, float(long) / FRAMES) if long else 0
  if each: ran("ffmpeg", "-v", "error", "-i", path, "-vf", "fps=%f,scale='min(%d,iw)':-2" % (1 / each, WIDE), "-frames:v", FRAMES, os.path.join(out, "%03d.png"), seconds=180)
  else: each = float(ran("osascript", "-l", "JavaScript", "-e", MAC, path, out, FRAMES, WIDE, seconds=180) or 0)
  those = sorted(glob.glob(os.path.join(out, "*.png")))
  keep(os.path.basename(out) + ".film", json.dumps({"frames": those, "each": min(1, each)} if those else {"frames": [], "why": "nothing here reads its frames"}).encode())

if __name__ == "__main__": film(*sys.argv[1:])
