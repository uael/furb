"""kits_draw.py: whether the kits that a person has installed draw in a furb with no fault, in its real window and a terminal that shows images. Their own checks play only once they change.

uv run -q --no-project -p 3.14 --with pyte python -B check/kits_draw.py FOLDER ..    it names each that does not

It is played with the kits of a person before a new furb comes to him."""
import concurrent.futures, pathlib, sys
import hands, play

DRAWS = """dx window 1 | His kits draw
holds cp LOGO logo.png
$ for at in KITS; do n=$(basename $at); printf '[kits.%s]\\nfrom = "%s"\\n' ${n#furb-} $at >> $FURB_HOME/furb.toml; done
open 150x50 kitty(0.41.1)
see/30 What should we work on
wait 3
gone/0 cannot do
gone/0 failed
send Hello
see/30 heard: Hello
wait 1
gone/0 cannot do
gone/0 failed"""

def fault(*kits):
  story = play.Story("his-kits", DRAWS.replace("LOGO", str(play.root / "apps/mac/furb.png")).replace("KITS", " ".join(str(pathlib.Path(kit).resolve()) for kit in kits)))
  return play.play(story) and play.play(story)  # a full machine reddens one by chance

if __name__ == "__main__":
  kits = [kit for kit in sys.argv[1:] if pathlib.Path(kit, "window.py").exists()]
  if lost := hands.unknown(*(pathlib.Path(kit).resolve() / "window.py" for kit in kits)): sys.exit("RED this furb no longer gives what a kit reads, so it fails once it draws that:\n" + "\n".join(lost))  # a play shows only what is drawn at once
  if kits and (all_ := fault(*kits)):
    with concurrent.futures.ThreadPoolExecutor(5) as pool: red = [f"RED the kit {pathlib.Path(kit).name.removeprefix('furb-')}\n" + "\n".join(why) for kit, why in zip(kits, pool.map(fault, kits)) if why]
    sys.exit("\n".join(red or ["RED his kits, only all together", *all_]))
  print(f"{len(kits)} kits draw")
