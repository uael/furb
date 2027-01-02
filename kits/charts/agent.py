# charts: an agent knows from its start which fences of an answer a window draws, and window.py draws them
FIRST = {"say_draws": lambda: {
  "```chart": "title, `| before | now`, rows `Monday | 41 | 17`",
  "```table": "Markdown table: a press on a row answers its first cell",
  "```buttons": "a line each `Part them | Yes, part them now`: a press sends what follows the bar"}}
