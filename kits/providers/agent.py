"""providers: which account answers; a person sees limits by /usage, and /login and /logout."""

async def first_account(name: "account", free=""):
  """Put an account first when a person asks, or say when its free reset ends: free="2026-12-31" or "none"."""
  got = await call("look", "providers", "account", [settings, name, free])
  for k, value in got["set"].items(): await call("furb", {"do": "set", "name": f"kits.providers.{k}", "value": value, "place": "person"})
  return got["says"]
