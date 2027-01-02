"""What a person left for the end of the work stands in his note queue.<session>, as [[when, the words]], and for a command its program behind them. The first one goes out here, by his own door."""
import json, os, socket

SESSION = os.path.basename(os.environ["FURB_SESSION"])

class Link:
  """A link to the daemon, for the owner or as somebody else."""
  def __init__(self, who=""):
    link = socket.socket(socket.AF_UNIX)
    link.settimeout(8)
    link.connect(os.environ["FURB_HOME"] + "/socket")
    self.file, self.told = link.makefile("rw"), {}
    if who:
      self.says("as", do="as", who=who)
      self.told = {}
    while not {"notes", "people"} <= self.told.keys(): self.hears()
  def hears(self):
    one = json.loads(self.file.readline())
    self.told.update(one)
    return one
  def says(self, key, **line):
    """Whether the daemon took a line."""
    print(json.dumps({"key": key, **line}), file=self.file, flush=True)
    while True:
      one = self.hears()
      for how in "kept", "given", "refused":
        if one.get(how, {}).get("key") == key: return how != "refused"

def next():
  """Say the first one that waits. Its key is its own, so one that was cut off or asked for twice says it once."""
  owner = Link()
  for one in owner.told["people"]:
    link = owner if one["name"] == owner.told["hello"]["you"] else Link(one["name"])
    name = f"queue.{SESSION}"
    those = link.told["notes"].get(name)
    if not those: continue
    at, said, *code = those[0]
    if link.says(f"{name}.{at}", **{"in": SESSION}, **({"do": "run", "code": code[0], "stays": True, "did": " ".join(said.split()) * (said[:1] == "!")} if code else {"do": "say", "text": said})):
      return link.says(f"{name}.{at}.gone", do="note", name=name, value=those[1:] or None)
