"""The model of /demo: its words are kept, each command, file and test that they begin is real. kits/PROVIDER.md says how it is asked."""
import json, sys, time

STEPS = """say("I'll run the test first to see what's wrong.")
await asyncio.gather(bash("python3 -B test_cart.py", ok=None, show=span()), read("cart.py", span()))
""", """say("The test expects 45 and gets 49.9: the 10 percent was taken off as 10 cents. I'll change that line and run the test again.")
cart = await read("cart.py")
await write(cart.replace("whole - percent / 100", "whole * (1 - percent / 100)"))
await bash("python3 -B test_cart.py", show=span())
""", """say("Fixed: the discount is now a percentage of the price, and the test passes. Click a step above to see what it did.\\n\\nThis was the demo. The words were recorded. The commands, the change and the test were real. Type `/login` to connect a model, and `/doctor` to see what else is missing.")
""", """say("The demo ends here. Type `/login` to connect a model.")
"""

if sys.argv[1:] == ["models"]: print(json.dumps({"first": None, "names": {}, "models": {}, "accounts": []}))
elif sys.argv[1:]: print(json.dumps({"done": "the demo needs no sign-in"}))
else:
  with open("ask.json") as file: ask = json.load(file)
  told = "".join(text for _, text in ask["history"])
  for line in next((step for step in STEPS if step not in told), STEPS[-1]).splitlines(True):
    time.sleep(0.6)  # as fast as a model writes, so that a person can follow
    print(json.dumps({"text": line}), flush=True)
  print(json.dumps({"used": {"read": 0, "written": 0, "new": 0, "out": 0, "usd": 0, "plan": True, "by": "demo", "model": "demo", "reads": 200000}}))
  print(json.dumps({"done": ""}))
