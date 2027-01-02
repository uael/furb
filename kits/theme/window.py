"""theme: the colors of the window. The lit one of the list colors the page at once, enter keeps it for each window, and esc brings back the one of before."""
NAMES = "ink", "accent", "good", "bad", "warn", "keyword", "string", "number", "call", "rose", "link", "you"  # you: the edge of his words, which has the accent where nobody gives another
THEMES = {  # what each is like, and its colors by NAMES on dark and on light paper. That of furb itself gives none
  "furb": ("violet and lilac", "", ""),
  "catppuccin": ("soft pastels", "cdd6f4 cba6f7 a6e3a1 f38ba8 f9e2af cba6f7 a6e3a1 fab387 89b4fa f5c2e7 89dceb", "4c4f69 8839ef 40a02b d20f39 df8e1d 8839ef 40a02b fe640b 1e66f5 ea76cb 04a5e5"),
  "gruvbox": ("earth and ember", "ebdbb2 fe8019 b8bb26 fb4934 fabd2f fb4934 b8bb26 d3869b 8ec07c d3869b 83a598", "3c3836 af3a03 79740e 9d0006 b57614 9d0006 79740e 8f3f71 427b58 8f3f71 076678"),
  "nord": ("cold and quiet", "e5e9f0 88c0d0 a3be8c bf616a ebcb8b 81a1c1 a3be8c b48ead 8fbcbb d08770 88c0d0", "2e3440 3b7c93 5f7f43 bf616a a5781c 5e81ac 5f7f43 8f6489 3f8080 b0603f 3b7c93"),
  "rose-pine": ("dusk and rose", "e0def4 ebbcba 9ccfd8 eb6f92 f6c177 3e8fb0 f6c177 ebbcba 9ccfd8 eb6f92 c4a7e7", "575279 d7827e 56949f b4637a ea9d34 286983 ea9d34 d7827e 56949f b4637a 907aa9"),
  "tokyo-night": ("neon on blue", "c0caf5 7aa2f7 9ece6a f7768e e0af68 bb9af7 9ece6a ff9e64 7aa2f7 f7768e 73daca", "343b58 2e7de9 587539 f52a65 8c6c3e 9854f1 587539 b15c00 2e7de9 f52a65 118c74"),
  "amber": ("warm and calm", "e8e6e3 e0935a 74b3b0 e8757c ddb35f b7a0cf 8db9b1 cfb088 9fb6d0 d09aa4 8fb4c6", "1f1d1b b5551d 1d6d70 bf2f3a 8a5d00 70508f 27655f 7d5620 3a5878 96404f 2a5f78"),
  "two-hues": ("no red beside green", "e8e6e3 f0c05a 5aa9f0 f08a3c f0e07a a9b8e8 7cc4f5 e6b06a 9ad1f5 f0a878 7cc4f5", "1f1d1b 8a6200 0b5fa5 b04a00 7a6400 45559a 0b5fa5 8a5200 1f6f9a a0522d 0b5fa5"),
  "mono": ("one ink, faults in color", "e6e6e6 ffffff c4c4c4 e8757c ddb35f ffffff b8b8b8 d6d6d6 cccccc d0d0d0 dedede", "202020 000000 444444 bf2f3a 8a5d00 000000 505050 303030 3c3c3c 3a3a3a 2a2a2a"),
}
LIKE = {"accent": ("you", "keyword", "link", "call"), "you": ("accent",), "link": ("call",), "call": ("link",), "keyword": ("accent",), "rose": ("bad",)}  # whose color stands in for one that a theme leaves out
SHAPE = re.compile(r"(#[0-9a-fA-F]{6})(?:\s*/\s*(#[0-9a-fA-F]{6}))?")
trying = types.SimpleNamespace(name="", sent=False)  # the lit theme, and whether he keeps it while the settings do not say so yet
told = state("theme", told=[])

def read_colors(given):
  """The colors of a table by their names, each for dark and for light paper, and what is no color."""
  good = {name: (m[1], m[2] or m[1]) for name, said in given.items() if name in NAMES and (m := SHAPE.fullmatch(str(said).strip()))}
  return good, [f"{name} = {said}" for name, said in given.items() if name not in good]

@still
def themes():
  """Each theme by its name, as what it is like and its colors, and what is wrong with one. Those of the kits that are on and his own stand behind those of furb."""
  every = {name: (like, {one: ("#" + a, "#" + b) for one, a, b in zip(NAMES, dark.split(), light.split())}) for name, (like, dark, light) in THEMES.items()}
  given = [(k["title"], f"of the kit {m[1]}", k["value"]) for k in me.settings if (m := re.fullmatch(r"kits\.([^.]+)\.theme", k["key"])) and me.kits.get(m[1], {}).get("on")]
  wrong = []
  for name, like, table_ in [*given, *((name, "yours", table_) for name, table_ in settings["themes"].items())]:
    good, bad = read_colors(table_) if isinstance(table_, dict) else ({}, [str(table_)])
    if good: every["-".join(re.findall(r"\w+", name.lower()))] = like, good
    if bad or not good: wrong.append(f"the theme {name}: {', '.join(bad) or 'it gives no color'}")
  if bad := read_colors(settings["own"])[1]: wrong.append(f"your own colors: {', '.join(bad)}")
  if settings["colors"] not in every: wrong.append(f"no theme is called {settings['colors']}, so those of furb stand")
  return every, wrong

def kept(): return settings["colors"] if settings["colors"] in themes()[0] else "furb"
def lit(): return trying.name if trying.name in themes()[0] and (trying.sent or keys.on == "Themes") else kept()
def colors(name, plain, dark):
  """The colors of a theme on this paper, each of them there: that of its nearest, or that of furb, stands in for one that is missing."""
  have = {one: two[not dark] for one, two in themes()[0][name][1].items()}
  return {one: next((have[near] for near in (one, *LIKE.get(one, ())) if near in have), plain[one]) for one in plain}

@draws("inks")
def inks(below, dark):
  plain = trying.plain = below()
  trying.dark = dark
  own = {one: two[not dark] for one, two in read_colors(settings["own"])[0].items()}
  return colors(lit(), plain, dark) | ({"you": own["accent"]} if "accent" in own else {}) | own

@on("settings")
def tells(*_):
  """What is no color is named once, and all else stands."""
  wrong = themes()[1]
  for one_ in wrong:
    if one_ not in told.told: notice(f"{one_}. A color is written as accent = \"#rrggbb\", with one of the names {', '.join(NAMES)}" if "=" in one_ else one_, "warn", 15)
  told.told = wrong
tells()

def keeps(name):
  """Take a theme for each window of his."""
  def comes(got, why):  # what is kept comes with the settings, which run this file anew
    if why: trying.sent = False; notice(f"the theme was not kept: {why}", "bad", 15)
  trying.name, trying.sent, keys.on = name, name != kept(), ""
  if trying.sent: send("set", then=comes, name="kits.theme.colors", value=name, place="person")

class Themes(View):
  def stands(self): return keys.on == self.name
  def draw(self):
    every, names = themes()[0], [*themes()[0]]
    most, at, wide = max(3, min(len(names), me.height - 18)), names.index(lit()), max(map(len, names)) + 3
    first = min(max(0, at - most // 2), len(names) - most)
    def one_(name):
      its = colors(name, trying.plain, trying.dark)
      return row(text((name, "bold" if name == lit() else ""), lead=icon("done", "accent") if name == kept() else "  ", w=wide + 2), text((every[name][0], "dim"), right=["  ", *[icon("swatch", its[ink]) for ink in ("accent", "good", "warn", "bad", "keyword")], "  "], cut=True, grow=True), fill="mark" if name == lit() else "", on=f"theme {name}")
    sample = text(*python('for name in names: print(f"{name}", 42)'), ("  +12", "good"), (" −3", "bad"), ("  waits", "warn"), lead="  ", cut=True)
    return column(plate(column(text(("Colors", "bold"), right=[(f"{at + 1} of {len(names)}", "faint")]), "", *map(one_, names[first:first + most]), "", sample), "quiet", edge="bar", style="accent"), "")
  def keys(self):
    names = [*themes()[0]]
    steps = lambda by: setattr(trying, "name", names[(names.index(lit()) + by) % len(names)])
    return [("up", "", lambda: steps(-1)), ("down", "try", lambda: steps(1)), ("enter", "keep", lambda: keeps(lit())), ("ctrl+c", "", self.ends), ("esc", "go back", self.ends)]
  def ends(self): keys.on = ""

@command
def theme(name: "theme" = ""):
  """Choose the colors of the window. Each theme shows on the page as you move to it, enter keeps it and esc goes back"""
  if name in themes()[0]: return keeps(name)
  if name: notice(f"no theme is called {name}", "warn")
  trying.name = kept()
  show_view("Themes")
@draws("usable")
def _(below, name): return None if name == "theme" and getattr(me, "parts", False) else below()  # an app has the colors of its system
completes("theme")(lambda word: [[name, like] for name, (like, _) in themes()[0].items()])
press("theme", tip="click to keep it")(keeps)
