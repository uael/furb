"""branch in the window: the branch after the folder, with its changed lines, its pull request and how the checks of that stand."""
def folder_(): return view.talk.state.get("cwd") or me.folder

def checked(pull):
  """The checks of a pull request as a sign, with what he must know, and the page behind it."""
  got = pull.get("checks") or {}
  if not got.get("all") or pull["state"] != "OPEN": return []
  page_ = f"link {pull['url']}/checks"
  if got["bad"]: name, at = got["bad"][0]; return [("  ", ""), (*icon("failed"), f"link {at or pull['url']}"), (" ".join(name.split()), "bad", f"link {at or pull['url']}")]
  return [("  ", ""), (*icon("waits", "accent"), page_), (f"{got['all'] - got['run']}/{got['all']}", "dim", page_)] if got["run"] else [("  ", ""), (*icon("done"), page_)]

def acts(pull):
  """That its agent repairs it, with the way to stop that, or else the press that merges what passes."""
  if pull.get("state") != "OPEN": return []
  got = pull.get("checks") or {}
  if pull.get("repairs"): return [("  repairing ", "warn"), (*icon("stop", "dim"), "repairs off"), ("stop", "dim", "repairs off")]
  if got.get("bad") or got.get("run") or pull.get("isDraft") or pull.get("mergeable") != "MERGEABLE": return []
  return [("  ", ""), ("Merge", "accent", f"merge {pull['url']} {pull['headRefOid']}")]

@press("repairs", tip="click to stop the agent and its repairs", acts=True)
def _(_): run('stop()\nrepairs("off")', says="/repairs off")

@press("merge", tip="click to merge this pull request", acts=True)
def _(rest):
  notice("merging")
  send("look", then=lambda got, why: notice(why.strip().split("\n")[-1], "bad", 20) if why else notice("merged"), kit="branch", name="merge", words=[folder_(), *rest.split()])

@draws("top")
def top(below):
  """The branch after the folder, with its changed lines and its pull request. Where room lacks goes first the way to the folder, then the end of a name of a check, the lines, and the end of the branch."""
  node, now_ = below(), look("branch", "stands", folder_(), every=30)
  if not now_ or node[0] != "t": return node
  lines_ = [(f"  +{now_['more']:,}" * bool(now_["more"]), "good", "changes"), (f"  −{now_['less']:,}" * bool(now_["less"]), "bad", "changes")] if now_["more"] or now_["less"] else [(f"  {many(now_['files'], 'file')}" * bool(now_["files"]), "dim", "changes")]
  pull = now_["pull"] or {}
  how = {"OPEN": " draft" * bool(pull.get("isDraft"))}.get(pull.get("state"), f" {pull.get('state', '').lower()}")
  marks, own = checked(pull) if pull else [], [("   ", ""), (now_["branch"], "dim", "changes"), *lines_, *[(f"  #{pull.get('number')}{how}", "dim", f"link {pull.get('url')}")] * bool(pull)]
  more = acts(pull)
  said, left = node[2], lambda: me.width - 2 * edge() - measured([*said, *pieces([*own, *marks[:2], *more]), *(node[1].get("right") or [])])
  if left() < measured(marks[2:]): said = [one for one in said if one[-1] != "folder" or one[0][-1:] != "/"]
  if left() < 0: own = [one for one in own if one not in lines_]
  if left() < 0: own[1] = (short(now_["branch"], max(8, measured(now_["branch"]) + left())), *own[1][1:])
  marks[2:] = [(short(name, left()), *more) for name, *more in marks[2:] if left() >= min(4, measured(name))]
  return node if left() < 0 else [*node[:2], [*said, *pieces([*own, *marks, *more])]]

@draws("altered")
def altered(below):
  """What no commit has yet, so what a command changed counts too, and what the session wrote outside of the repository."""
  got, own = look("branch", "altered", folder_(), every=5), below()
  if not got: return own
  rest = {*others()}
  return {**{path: (more, less) for path, more, less in got[1] if path not in rest}, **{path: lines_ for path, lines_ in own.items() if not path.startswith(got[0] + "/")}}

def others():
  """What is open in a repository in which another session stands too, and which no write() of this one names, as what a command changed."""
  got = look("branch", "altered", folder_(), every=5)
  if not got or not any(id != view.id and s["by"][:1] == "@" and s["does"] != "ended" and f"{s['folder']}/".startswith(got[0] + "/") for id, s in stands.items()): return []
  mine = {file_of(a) for a in view.talk.acts.values() if a.kind == "write"}
  return [path for path, *_ in got[1] if path not in mine]

@draws("card")
def card(below, s, open_, *_):
  """The pull request of a folder and how its checks stand, and on an open card the name of the one that failed."""
  git = s.get("git") or {}
  pull = look("branch", "pull", s["folder"], git["branch"], every=60, to=s["id"]) if git.get("upstream") else None
  if not pull or pull["state"] != "OPEN": return below()
  return [(f"#{pull['number']}" + " draft" * bool(pull["isDraft"]), "dim", f"link {pull['url']}"), *checked(pull)[1:None if open_ else 2], ("  ", ""), *below()]

@draws("session")
def session(below, s):
  """The branch of a session, where it is another one than the first of its repository: the same word on each row tells nothing."""
  name = (look("branch", "branches", sorted({one["folder"] for one in stands.values() if one["does"] != "ended"}), every=30) or {}).get(s["folder"])
  return [*below(), *[(f"{name}  ", "faint")] * (name not in (None, "main", "master"))]

def opened():
  try: return is_open("work")
  except NameError: return True  # the window of v0.5.0 folds nothing

@draws("change")
def change(below, room):
  """The branch in place of the title, then its open pull request, or what others have open where this session changed nothing. The title of the request stands above the files: its number alone tells nobody which one it is."""
  now_ = look("branch", "stands", folder_(), every=30)
  if not now_: return below()
  pull, many_, files_ = now_["pull"] or {}, len(others()), show("altered") or {}
  link, live = f"link {pull.get('url')}", pull.get("state") == "OPEN"
  beside = [text((f"{many(many_, 'file')} open here", "faint"), lead="  ", cut=True, on="changes")] * bool(many_ and not files_)
  told, how = [(f"  #{pull['number']}" + " draft" * bool(pull["isDraft"]), "dim", link)] if live else [(f"  {many(many_, 'file')} open here", "faint") if beside else (f"  {many(len(files_), 'file')}", "dim")] * bool(beside or files_), checked(pull) if live else []
  name, says = now_["branch"], how[2:]
  left = room - measured([icon("branch"), *told, *how[:2], *[icon(" folded")] * bool(live or files_)])  # its arrow stands where rows do
  if says:  # of what failed, or the count, stands what the branch leaves, which gives way to 24 columns of it and keeps its first eight
    most = max(left - measured([(name, "")]), min(24, left - 8))
    says = [(short(says[0][0], most), *says[0][1:])] * (most >= min(measured(says), 4))
  return [icon("branch"), (short(name, max(5, left - measured(says))), "bold" * opened())], [*told, *how[:2], *says], [text(pull["title"], lead="  ", cut=True, on=link), *beside] if live else []

@draws("work")
def work(below, wide):
  """Below the files that show one row counts what is open beside them."""
  node, many_ = below(), len(others())
  return column(node, text((f"{many_} more open here", "faint"), cut=True, on="changes")) if node and many_ and opened() and show("altered") else node
