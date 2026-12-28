"""providers: which account answers. /usage shows a person how much of each limit is used, /login signs in and /logout out."""

async def first_account(name: "account", free=""):
  """Put an account first, for a person who asks, or say when its free reset ends, as free="2026-12-31" or "none"."""
  got = await call("look", "providers", "account", [settings, name, free])
  for key, value in got["set"].items(): await call("furb", {"do": "set", "name": f"kits.providers.{key}", "value": value, "place": "person"})
  return got["says"]
