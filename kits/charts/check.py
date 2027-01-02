"""What the kit charts holds, each on the real furb with a planted fault."""
import pathlib
from play import prove

def says(text): return "charts window 9 | An answer shows more than words\n" + 'model say("""' + text.replace("\n", "\\n") + '""")\nopen 70x55\ntype go\nkey enter\nsee/30 Done\n'
BARS = "```chart\nJoined rows\n | before | now\nMonday | 41 | 17\nTuesday | 4 | -2\n```"
CURVE = "```chart\n" + "\n".join(f"h{n} | {n}" for n in range(1, 21)) + "\n```"
FEW = "```chart\n" + "\n".join(f"{'the first hour of a long night in June ' * (n == 1)}{'the end of it ' * (n == 22)}h{n} | {n * 10 if n < 9 else -12345678 if n == 9 else 1}" for n in range(1, 23)) + "\n```"
LONG = "```chart\n" + "\n".join(f"d{n} | {n}" for n in range(1, 121)) + "\n```"
ROWS = "| File | Rows |\n|---|---|\n| june.log | 900 |\n| august.log | – |\n| july.log | 1.2k |"
TABLE = f"```table\n{ROWS}\n```"
WIDE = "```\n+--------+   +--------------------------------------+   +--------------+\n| window |-->| the daemon, its log and what it sends |-->| an agent now |\n+--------+   +--------------------------------------+   +--------------+\n```"
BUTTONS = "```buttons\nPart them now\nLeave them | Leave them as they are\n```"
WRITTEN, FALLS, RISES = "june.log 900 august.log – july.log 1.2k", "Rows ▾ july.log 1.2k june.log 900 august.log –", "Rows ▴ june.log 900 july.log 1.2k august.log –"

prove(str(pathlib.Path(__file__).parent), {
  "an agent knows from its start what an answer can draw": ("charts real 1 | An agent knows from its start what an answer can draw\nmodel pass\nsay go\nread/20 ```buttons", ('FIRST = {"say_draws"', 'LAST = {"say_draws"')),
  "a chart has a bar for each number, and a name for each color": (says(BARS) + "see ■ before ■ now\nsee ▆ 41\nsee ▆ 17\nsee ▆ -2\ngone Monday |", ('"fence chart"', '"fence none"')),
  "many rows are a curve, and the pointer names the row under it, as a press does on a phone": (says(CURVE) + "see h1 h20\nsee " + "█" * 48 + "\npoint ▃▃\nsee h18 18\npress ██\nsee h20 20", ('press("point"', 'press("none"')),
  "a curve with a lowest number longer than its largest one is whole, also with long names at its ends and in a very narrow window": (says(FEW) + "see -1.23457e+07\nsee June h1 the end of it h22\ngone …+\nsize 20x55\nsee -1.23457e+07 █\ngone █…\ngone h9 |", ("(rows[0][0], rows[-1][0])", '("", "")')),
  "rows that share a column of a curve are all named there": (says(LONG) + "see d1 d120\npoint █\nsee d119 119 d120 120", ("[a:b]", "[a:a + 1]")),
  "a press on the head of a table sorts it: the largest first, the other way, then as it was written": (says(TABLE) + f"see Rows {WRITTEN}\npress Rows\nsee {FALLS}\npress Rows\nsee {RISES}\npress Rows\nsee Rows {WRITTEN}", ("sorted_by(rows, *by) if by else rows", "rows")),
  "a table of Markdown sorts too, and a new window shows it so": (says(ROWS) + f"see {WRITTEN}\npress Rows\nsee {FALLS[7:]}\nwait 1\nkill window\nopen 70x55\nsee/30 {FALLS[7:]}", ('"fence rows"', '"fence none"')),
  "a press on a row of the fence answers with it": (says(TABLE) + "press july.log\nsee heard: july.log", ('press("chartgives"', 'press("none"')),
  "a drawing that is too wide keeps its lines, and a press moves it": (says(WIDE) + "see → 17 more columns\ngone an agent now\npress more columns\nsee an agent now |\npress back to its start\nsee | window |", ("line[at:at + free]", "line[:free]")),
  "a title that holds a comma and a number stays the title": (says("```chart\nFailed tests, 2026\nMonday | 41\nTuesday | 17\n```") + "see Failed tests, 2026\nsee ▆ 41\nsee ▆ 17", ('[line for line in lines if "|" in line] or lines', "lines")),
  "a row with a gap stands there with no bar": (says("```chart\nTests\nMonday | 41\nTuesday | –\nWednesday | 17\n```") + "see ▆ 41\nsee Tuesday –\nsee ▆ 17", ("rows = [r for r in rows if r[1:]]", "rows = [r for r in rows if r[1:] and number(r[1]) is not None]")),
  "sizes sort by what their units say": (says("| File | Size |\n|---|---|\n| log | 900 MB |\n| row | 512 B |\n| disk | 2 GB |\n| page | 4 KB |") + "see log 900 MB row 512 B\npress Size\nsee Size ▾\nsee disk 2 GB log 900 MB page 4 KB row 512 B", (" * times(m[3])", "")),
})
