"""providers: which account answers. /usage shows a person how much of each limit is used, /login signs in and /logout out."""
COMMANDS = {"first_account": "Put an account first and try it at once, or say with free=2026-12-31 until when it has a free reset", "ask_again": "Ask each model that is silent or out of reach again now"}

async def first_account(name: "account", free=""):
  """Put an account first, for a person who asks. free="2026-12-31" says instead until when it has a free reset, so that it is used up before, and free="none" that it has none."""
  got = await call("look", "providers", "account", [settings, name, free])
  for key, value in got["set"].items(): await call("furb", {"do": "set", "name": f"kits.providers.{key}", "value": value, "place": "person"})
  return got["says"]

async def ask_again():
  await call("look", "providers", "again", [])
  return "Each model that gave no answer is asked again now"
