"""What the kit logos holds with no window: its play is first-minutes.logo."""
import pathlib, struct, tempfile, zlib
import look

HERE = pathlib.Path(__file__).resolve().parent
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

if __name__ == "__main__":
  papers()
  services()
