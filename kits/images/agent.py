"""images: you see each image of a person right behind his words."""
_ENDS = r"\.(?:png|jpe?g|gif|webp|bmp|tiff?|heic)"
_IMAGE = re.compile(rf'(?i)!\[[^\]\n]+\]\(((?:[^()\n]|\([^()\n]*\))+{_ENDS})\)|(?<![\w@$/.~-])@(?:"([^"\n]+{_ENDS})"|([\w.~/-]+{_ENDS})(?![\w/-]))')

def view_image(path, crop=""):
  """Look at an image. A large one gets smaller, and crop="800x600+0+200", wide, high, right and down, shows a part as it is."""
  return call("look", "images", "see", [path, me.cwd, crop], made=Text, show=span())

@on("say")
async def _comes(who, text, *_):
  paths = [*dict.fromkeys(map("".join, _IMAGE.findall(text)))] if who[0] == "@" else []
  if not paths: return
  name = f"first images{loop.row}"
  running[name] = asyncio.current_task()  # so the model is asked once it can see them
  try:
    for path, got in zip(paths, await asyncio.gather(*map(_seen, paths))): tell(who.split()[0], f"{path}: {got}")  # under his name it stays through a compact, as his words do
  finally: running.pop(name, None)

async def _seen(path):
  for _ in range(3):  # a paste can still be on its way, for which each look waits 8 seconds
    try: return (await call("look", "images", "see", [path, me.cwd]))[1]
    except Refused as x: why = str(x).strip().split("\n")[-1]
  return f"this image is not there, so you do not see it. {why}"
