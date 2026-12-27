import sys, hands
h = hands.Hand(); h.stands("judge"); h.knows(3); h.says("Hi"); h.rests()
h.asks("Which door?", "red", "blue"); h.rests(3)
def shows(said):
    h.key("ctrl+u"); h.types(said); n = len(h.said); rows = [r for r in h.page.rstrip().split("\n") if r.strip()][-3:]
    return rows
for said in ("@judge stop that", "/new", "red", "Go on", "@judge"):
    rows = shows(said); n = len(h.said); h.key("enter"); h.rests()
    print(repr(said), "| SAYS", " / ".join(" ".join(r.split()) for r in rows[1:]), "| DID", [(x["do"], x.get("in"), x.get("text") or x.get("value") or x.get("code")) for x in h.said[n:] if x["do"] in ("say", "answer", "run", "begin")])
    if not h.sessions["main"].get("asks"): h.asks("Which door?", "red", "blue"); h.rests(3)
