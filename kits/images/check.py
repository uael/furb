"""The laws of images. From the folder of furb: PYTHONPATH=check uv run -q --no-project -p 3.14 python -B kits/images/check.py
Two need a program that makes images: with neither sips nor ImageMagick here they are left out, and it says so."""
import pathlib, random, re, shutil, struct, zlib
from kit import prove

def png(wide, high, flat=0):
  """A PNG of noise, which is never light, with a corner of one color."""
  part = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
  rows = b"".join(b"\0" + bytes(3 * flat * (y < flat)) + random.randbytes(3 * (wide - flat * (y < flat))) for y in range(high))
  return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", wide, high, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(rows, 1)) + part(b"IEND", b"")

def looks(w, step, *size):
  """What the agent reads of a step on an image, and the file that the model gets."""
  (w.folder / "shot (1).png").write_bytes(png(*size))
  got = w.go(step)
  assert (name := re.search(r"(?m)^\[image (\w{64}\.\w+)\]$", got)), got
  return got, next(w.folder.rglob("images/" + name[1]))

def drops(w):
  """The model is asked once it sees the image that a person sent"""
  looks(w, "@Compare ![a.png](shot (1).png) with mine", 40, 30)
  assert "[image " in str(w.sent), w.sent

def named(w):
  """An image that he names behind @ is seen as one that he pasted"""
  looks(w, '@See @"shot (1).png", and ask @bob', 40, 30)

def small(w):
  """A large image is made light, and says how large it was"""
  got, file = looks(w, "await view_image('shot (1).png')", 2400, 1600)
  assert "from 2400x1600" in got and file.stat().st_size <= 500_000, (got, file.stat())
  got, file = looks(w, "await view_image('shot (1).png')", 3000, 40)
  assert "1568x21, from 3000x40" in got, got  # light already, but a maker makes it smaller by itself only while it is new

def part(w):
  """A part is cut where it was asked for"""
  got, file = looks(w, "await view_image('shot (1).png', '300x200+0+0')", 1200, 900, 400)
  assert "300x200, from 1200x900" in got and file.stat().st_size < 9000, (got, file.stat())

def lost(w):
  """An image that is nowhere is told, and the agent still answers"""
  got = w.go("@See ![b.png](gone.png)")
  assert "gone.png: this image is not there" in got and w.replies(), got

def beside(w):
  """An image is seen though a file beside it goes in that moment, as when several are looked at together"""
  (kept := w.folder / "home/images").mkdir(parents=True)
  (kept / "other.png.1").symlink_to("gone")  # the folder names it, and who asks for its age finds nothing
  looks(w, "await view_image('shot (1).png')", 40, 30)

def stays(w):
  """An image that a person sent stays through a compact"""
  drops(w)
  w.go("forget()")
  assert "[image " in w.past(), w.past()

makes = {small: ("os.path.getsize(out) <= HEAVY", "True"), part: ("right or (not down) * 0.001", "right") if shutil.which("sips") else ('"%dx%d+%d+%d" % tuple(crop)', '"%dx%d+600+500" % tuple(crop[:2])')}
if not any(map(shutil.which, ("sips", "magick", "convert"))): makes = print("left out, since nothing here makes an image: small, part") or {}
prove(str(pathlib.Path(__file__).parent), {
  drops: ("running[name] =", "_ ="),
  named: ('@(?:"', '@(?:""'),
  lost: ("except Refused", "except KeyError"),
  beside: ("suppress(FileNotFoundError)", "suppress(KeyError)"),
  stays: ("tell(who.split()[0]", "tell('images'"),
} | makes)
