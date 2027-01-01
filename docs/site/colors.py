"""colors.py BRAND CSS: puts the colors of brand.json, the one home of how furb looks, into a page: those of each part where /*COLORS*/ stands, those of its first part where /*WALL light*/ and /*WALL dark*/ stand. A color that the page asks for and the brand lacks ends the build."""
import json, pathlib, re, sys
brand, page = json.loads(pathlib.Path(sys.argv[1]).read_text()), pathlib.Path(sys.argv[2])
css = page.read_text()
used = dict.fromkeys(re.findall(r"var\(--([\w-]+)[,)]", css))
if lost := [name for name in used if name not in brand["light"] and not re.search(rf"--{name}:", css + (page.parent / "index.html").read_text()) and name not in brand["wall"]["light"]]: sys.exit(f"brand.json has no color {lost}, and {page.name} asks for it")
said = lambda colors: "; ".join(f"--{name}: {color}" for name, color in colors.items() if name in used)
for mark, text in {"/*COLORS*/": f":root, .window, .night {{ color-scheme: dark light; {said(brand['dark'])} }}\n@media (prefers-color-scheme: light) {{ :root {{ {said(brand['light'])} }} }}", "/*WALL light*/": said(brand["wall"]["light"]) + ";", "/*WALL dark*/": said(brand["wall"]["dark"]) + ";"}.items():
  if css.count(mark) != 1: sys.exit(f"{page} has {mark} {css.count(mark)} times, where its colors belong")
  css = css.replace(mark, text)
page.write_text(css)
