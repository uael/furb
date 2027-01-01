"""colors.py WIDGETS CSS: puts each color that the window of furb draws, dark and light, out of its own code into a page, where /*COLORS*/ stands. So nobody copies a color, and one that the window does not have ends the build."""
import ast, functools, math, pathlib, re, sys
widgets, page = map(pathlib.Path, sys.argv[1:])
have = {}
for file in [widgets / "widgets.py", *sorted(widgets.glob("*.py"))]:
  for node in ast.parse(file.read_text()).body:
    for name in [node.name] if isinstance(node, ast.FunctionDef) else [one.id for one in getattr(node, "targets", []) if isinstance(one, ast.Name)]: have.setdefault(name, node)
need, todo = [], ["inks", "looks_on"]
while todo:  # these two, and each name of the window that they use
  if (name := todo.pop()) in need or name not in have: continue
  need.append(name)
  if isinstance(have[name], ast.FunctionDef): have[name].decorator_list = []
  words = [one for one in ast.walk(have[name]) if isinstance(one, (ast.Name, ast.arg))]
  own = {one.arg if isinstance(one, ast.arg) else one.id for one in words if isinstance(one, ast.arg) or isinstance(one.ctx, ast.Store)}
  todo += [one.id for one in words if isinstance(one, ast.Name) and one.id not in own]
space = dict(functools=functools, math=math, re=re)
exec(compile(ast.Module([have[name] for name in need[::-1]], []), "window", "exec"), space)
css = page.read_text()
used = dict.fromkeys(re.findall(r"var\(--([\w-]+)[,)]", css))
def theme(paper, text, dark):
  inks = space["inks"](None, dark)
  looks = {name: found[-1] for name, look in space["looks_on"](paper, tuple(inks.items())).items() if (found := re.findall(r"#\w{6}", look))}
  return {"paper": paper, "text": text, "ink": inks["ink"], **looks}
themes = theme("#101010", "#d4d4d4", True), theme("#f8f8f8", "#181818", False)  # the paper and the letters of the terminal in which the window is recorded
if lost := [name for name in used if name not in themes[0] and not re.search(rf"--{name}:", css + (page.parent / "index.html").read_text())]: sys.exit(f"The window has no color {lost}, and {page.name} asks for it")
if "/*COLORS*/" not in css: sys.exit(f"{page} has no /*COLORS*/, where its colors belong")
dark, light = ("; ".join(f"--{name}: {one[name]}" for name in one if name in used) for one in themes)
page.write_text(css.replace("/*COLORS*/", f":root, .window, .night {{ color-scheme: dark light; {dark} }}\n@media (prefers-color-scheme: light) {{ :root {{ {light} }} }}"))
