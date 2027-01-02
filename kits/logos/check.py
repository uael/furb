"""What the kit logos holds, with its planted fault. By PYTHONPATH=check uv run --with pyte."""
import pathlib, struct, tempfile, zlib
import look, play

HERE = pathlib.Path(__file__).resolve().parent
CIRCLE = "import struct, sys, zlib; c = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d)); " \
  "rows = b''.join(bytes(1) + b''.join(bytes((230, 80, 60, 255)) if (x - 32) ** 2 + (y - 32) ** 2 < 900 else bytes(4) for x in range(64)) for y in range(64)); " \
  "open(sys.argv[1], 'wb').write(bytes((137, 80, 78, 71, 13, 10, 26, 10)) + c(b'IHDR', struct.pack('>IIBBBBB', 64, 64, 8, 6, 0, 0, 0)) + c(b'IDAT', zlib.compress(rows)) + c(b'IEND', b''))"

def papers():
  """A logo of one dark ink takes a light one on dark paper, and stands as it is on light paper."""
  with tempfile.TemporaryDirectory() as at:
    dark = [bytearray(bytes((10, 10, 10, 255)) * 32 if 8 < y < 24 else bytes(128)) for y in range(32)]
    pathlib.Path(at, "logo.png").write_bytes(look.png(dark, 32))
    (one, for_dark), (other, for_light) = look.logo(at, [10, 20])
    seen = [look.bright(next(color for color, a in look.inked(look.pixels(__import__("base64").b64decode(data))) if a > 200)) for data in (for_dark, for_light)]
    assert one != other and seen[0] > 0.6 and seen[1] < 0.1, seen

def services():
  """A service has the mark that the kit brings, each is seen on both papers, and one that it does not know has none."""
  names = [one.parent.name for one in sorted(HERE.glob("marks/*/logo.png"))] + [*look.SAME]
  for name in names:
    made = look.logo(name, [10, 20])
    for paper, (_, data) in zip(look.PAPERS, made or ()): assert look.clear(look.pixels(__import__("base64").b64decode(data)), paper), (name, paper)
    assert made, name
  assert look.logo("codex", [10, 20]) == look.logo("openai", [10, 20]) and look.logo("local", [10, 20]) is None

WINDOW = {
  "logo": (f"""logos window 9 | A project with a logo shows it before its name in a terminal that draws images, and any other has a mark in a color of its own
file ../circle {CIRCLE}
$ mkdir -p ../shop && python3 -c "$(cat ../circle)" ../shop/logo.png && cd ../shop && furb begin prices
open 150x40 kitty(0.41.1)
see What should we work on
key ctrl+b
see shop
raw a=T""", ("if not made: return below()", "return below()"))}

if __name__ == "__main__":
  papers()
  services()
  play.prove(str(HERE), WINDOW)
