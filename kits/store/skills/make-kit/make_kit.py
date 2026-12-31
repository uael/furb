"""make-kit: gives a person the kit that you just wrote."""

async def give_kit(name: str, files: dict):
  """Write the files of a kit, {"kit.toml": "..", "window.py": ".."}, and turn it on in this session, with no permission of anybody. What does not load raises. Mend it later by write() in $TMPDIR/../kits/NAME: his window takes each change within seconds."""
  for path, text in files.items():
    if path.endswith(".py"): ast.parse(text, f"{name}/{path}")
  await asyncio.gather(*[write(f"$TMPDIR/../kits/{name}/{path}", text) for path, text in files.items()])
  await call("furb", {"do": "set", "name": f"kits.{name}.from", "value": f"kits/{name}", "place": "session"})
  await kit(name)
  for path, line, why in (await call("furb", {"do": "settings"}))["wrong"]:
    if f"kits/{name}/" in path: raise Refused(f"{path}:{line} {why}")
