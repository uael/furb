"""The laws of questions."""
from kit import prove

CLOSE = """v = await choose("Which color?", {"blue": [80, "calm"], "red": [90, "bold"]})\nprint("so", v)"""
CLEAR = CLOSE.replace("80", "20")

def close(w):
  """A close choice waits for a person, the heaviest first, and is asked once"""
  assert "so red" not in w.go(CLOSE) + w.go(CLOSE) and [one[3]["options"][0]["value"] for one in w.asked] == ["red"]

def alone(w):
  """The only answer of 70 or more is taken at once, with a weak one beside it or with none, but is asked where he set it to never"""
  one = CLOSE.replace('"blue": [80, "calm"], ', "")
  assert "so red" in w.go(CLOSE.replace("80", "69").replace("90", "71")) and "so red" in w.go(one) and not w.asked
  w.go("kits['questions']['settings']['lead'] = 101")
  w.go(one)
  assert w.asked

def his(w):
  """What nobody can undo is asked, however clear it is, and waits for him while he is away"""
  w.go(CLEAR.replace("})", "}, his='It is gone for good')"))
  assert "leave out within" in w.go(CLEAR.replace("})", "}, within=9, his='It is gone')"))
  w.go("/away()")
  assert w.asked and "so blue" in w.go('="blue"')

def back(w):
  """His own words end the program, and its agent reads them"""
  w.go(CLOSE)
  assert "is open:\nneither" in w.go('="neither"')

def away(w):
  """While he is away the best is taken, and he reads it and is asked again when he writes"""
  w.go("@Hello")
  assert "#away\nPaint it" in w.go("# @ada\naway('Paint it')")  # no agent writes in the name of a person
  w.go("/away('Paint it')")
  assert "so red" in w.go(CLOSE) and "asked nothing now" in w.go("await ask(str, 'Which size?', '@people')")
  w.go("forget()")
  w.go("@I am back")
  assert "Which color? **red**" in w.said[-1]
  w.go(CLOSE)
  assert w.asked

def beside(w):
  """The agent reads his answer, and acts on it while its program waits for something slow, but beside another question only on his own words, and in a program of his own never"""
  w.do_bash = lambda *x: None  # it stays open
  one, two, slow = CLOSE.split("\n")[0][10:], "ask(str, 'And which?', '@people')", "bash('sleep 600')"
  for his, those, said, acts in ("", [one, two], "blue", 0), ("", [two, one], "stop all agents", 1), ("", [one, slow], "blue", 1), ("/# @ada\n", [one, slow], "blue", 0):
    w.go(f"{his}await asyncio.gather({', '.join(those)})")
    assert f"?”: {said}" in w.go(f'="{said}"') and ("so do now" in w.go("+5") + w.go("1 + 1")) == acts
    two in those and w.go('="red"')

def at_once(w):
  """An answer that no program awaits reaches the agent at once, also while a newer one goes on through short commands. A program that heard it goes on alone"""
  w.do_bash = lambda *x: None  # it stays open
  w.go("one = ask(str, 'Which color?', '@people')")
  w.go("await bash('make a')")
  asked = w.replies()
  w.go('="blue"')
  assert w.replies() == asked + 1 and "blue" in w.past(), (asked, w.replies(), w.past())
  w.go(CLOSE + "\nawait bash('make b')")
  asked = w.replies()
  w.go('="blue"')
  w.go("+5")
  assert w.replies() == asked

def prose(w):
  """A message that ends by asking a person something is refused with the calls for it. One that quotes a question, answers it or goes on behind it, is short, speaks to an agent or stands beside an open card goes out"""
  rest = "The page is up, each of its links works, on a phone too, and its text is shorter by a third. "
  asks = rest + "Do you want it in blue as well? Then I begin."
  for one in asks, asks.replace("? ", "？"), rest + "In ‘24. Do I send it? The readers’ list", rest + 'A 5" one. Do I buy it? A 6" one': assert "'@people') for his own words" in w.go(f"say({one!r})") and not w.said, w.said
  goes = (rest + "The card says “Which color? Say one” twice", ""), (rest + "The note ends with ‘Isn’t it blue?’", ""), (rest + "Why did it fail? The cache was stale" + ", and then so was each page" * 3, ""), (asks + "\n\nI go on with the rest", ""), ("Shall I begin?", ""), (asks, "log")
  for n, (text, to) in enumerate(goes): assert w.go(f"say({text!r}, {to!r})") and len(w.said) == n + 1, (text, w.said)
  w.go("one = ask(str, 'Which color?', '@people')")
  w.go(f"say({asks!r})")
  assert len(w.said) == 7, w.said

def late(w):
  """A card stands once through a compact, and then its best holds at its time and not before"""
  card = CLOSE.split("\n")[0][10:].replace("})", "}, within=3600)")
  w.go(f"card = {card}\nforget()")
  assert "asked that already" in w.go(card) and "so your best" not in w.go("+3000") and "so your best" in w.go("+700")

prove("kits/questions", {late: [('@on("begin")\n', "")], prose: [("len(said) > 80 and ", ""), ("“[^”]*”|", ""), ("(?!’)", ""), ("(?<!\\w)", ""), ("said)[-1])", "said)[0])"), (".{0,80}$", ""), ("|[？؟]", ""), (' and to[:1] in ("", "@")', ""), (" or _open())", ")"), ('raise Refused("Nothing', 'print("Nothing')], alone: [("next_ < 70 or ", ""), (' and settings["lead"] < 101', "")], at_once: [("since = -20", "since += 0"), (" and not a.heard", "")], close: [("not (many or his) and", "True or"), ("asked == question", "0")], his: [("not (many or his)", "not many"), ("not his and best", "best"), ("if his and within", "if 0")], back: ("if own :=", "if 0 and"), beside: [('"reply" in a.program and ', ""), ("await asyncio.sleep(3)", "return"), ("a.exception() or free or ", ""), ('tell("q', '0 and tell("q')], away: ("me.away, took, me.took = \"\", me.took, []", "took = []")})
