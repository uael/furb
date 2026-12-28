"""What starters asks of the machine: what stands open in a folder, and what does not work."""
import os, re, shutil, subprocess, sys

BRINGS = {"brew": "brew install git", "apt-get": "sudo apt-get install -y git", "dnf": "sudo dnf install -y git", "pacman": "sudo pacman -S --noconfirm git", "apk": "sudo apk add git"}
UNDER_WAY = {"MERGE_HEAD": "merge", "rebase-merge": "rebase", "rebase-apply": "rebase", "CHERRY_PICK_HEAD": "cherry-pick", "REVERT_HEAD": "revert"}

def _said(*words):
  try: got = subprocess.run(words, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=4)
  except (OSError, subprocess.TimeoutExpired): return None
  return got.stdout if got.returncode == 0 else None

def _lacks_git():
  """Why git does not run, and what brings it. On macOS its name stands there before it does, and a call then opens a window of Apple."""
  at = shutil.which("git")
  if at == "/usr/bin/git" and sys.platform == "darwin" and _said("xcode-select", "-p") is None: return "macOS has it once its command line tools are there", "xcode-select --install"
  if not at: return "it is not on this machine", next((line for name, line in BRINGS.items() if shutil.which(name)), "")
  return ("", "") if _said(at, "--version") else ("%s does not run" % at, "")

def found():
  """Whether furb answers by the sign-in of the program codex here, and by none of its own."""
  return os.path.exists(os.path.expanduser(os.environ.get("CODEX_HOME") or "~/.codex") + "/auth.json") and not os.path.exists(os.environ["FURB_HOME"] + "/providers/keys/codex.json")

def machine():
  """What does not work on this machine, as [what, why, a command that repairs it]."""
  home, (why, brings), rows = os.environ["FURB_HOME"], _lacks_git(), []
  if why: rows.append(["git", why, brings])
  if (free := shutil.disk_usage(home).free) < 2e9: rows.append(["the disk", "%.1f GB are free, and with none nothing can be kept" % (free / 1e9), ""])
  if not os.access(home, os.W_OK): rows.append(["the home of furb", home + " cannot be written", "chmod -R u+w '%s'" % home])
  return rows

def comments(path, line):
  """Make a setting that counts as not there into a comment, with all of its lines, so that nothing of the file is lost."""
  if os.path.basename(path) != "furb.toml": raise ValueError(path + " holds no settings")
  with open(path, encoding="utf-8") as file: rows = file.read().split("\n")
  n, depth = line - 1, 0
  while n < len(rows):
    bare = re.sub(r'"(?:\\.|[^"\\])*"|\'[^\']*\'|#.*', "", rows[n])
    if not (n == line - 1 and bare.lstrip()[:1] == "["): depth += len(re.findall(r"[\[{]", bare)) - len(re.findall(r"[\]}]", bare))
    rows[n] = "# " + rows[n]
    n += 1
    if depth <= 0: break
  with open(path, "w", encoding="utf-8") as file: file.write("\n".join(rows))

def _brief(words, most=48):
  words = " ".join(re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", words).split())
  return words if len(words) <= most else words[:most - 1].rstrip() + "…"

def offers(folder):
  """The words of a few tasks, the most urgent first, each about what stands in this folder now."""
  folder, git = os.path.realpath(folder), lambda *words: _said("git", "--no-optional-locks", "-c", "core.quotePath=off", "-C", folder, *words) or ""
  if folder == os.path.realpath(os.path.expanduser("~")): return []
  names, rows = [one for one in os.listdir(folder) if one[:1] != "."], []
  top, _, inside = ("" if _lacks_git()[0] else git("rev-parse", "--show-toplevel", "--absolute-git-dir")).strip().partition("\n")
  if not top: rows = ["Show me what is in this folder and where to begin" if names else "Make something new here: "]
  else:
    status, past = git("status", "--porcelain", "-z").split("\0"), [one.split("\0") for one in git("log", "-300", "--format=%ae%x00%s").splitlines()]
    both = [row[3:] for row in status if row[:2] in ("DD", "AU", "UD", "UA", "DU", "AA", "UU")]
    paths = [row[3:] for row in status if re.match(r"[ MADRCT?]{2} (?!\.furb/)", row)]
    work, me = next((what for mark, what in UNDER_WAY.items() if os.path.exists(os.path.join(inside, mark))), ""), git("config", "user.email").strip()
    if both: rows.append("Finish the %s: both sides changed %s" % (work or "merge", _named(both, top)))
    elif work: rows.append("Finish the %s that I began" % work)
    if paths and not both: rows += ["Review my changes in " + _named(paths, top)] + ["Commit my changes in steps that each stand alone"] * (not work)
    main = git("rev-parse", "--abbrev-ref", "origin/HEAD").strip() or next((one for one in ("main", "master") if git("rev-parse", "-q", "--verify", "refs/heads/" + one)), "")
    branch = git("branch", "--show-current").strip()
    if main and branch and branch != main.replace("origin/", "", 1) and git("rev-list", "--count", main + "..HEAD").strip() not in ("", "0"): rows.append("Say what is left to do on the branch " + _brief(branch))
    mine = next((n for n, one in enumerate(past) if one[0] == me), None)
    if not past: rows.append("Make something new here: ") if not names else None
    elif mine is None: rows.append("Show me how this project is built and where to begin")
    elif mine: rows.append("Tell me what changed in the last %s" % ("commit" if mine == 1 else "%d commits, since my own" % mine))
    elif not rows: rows.append("Go on from my last commit, “%s”" % _brief(past[0][1]))
  if names and not any(os.path.exists(os.path.join(top or folder, one)) for one in ("AGENTS.md", "CLAUDE.md")): rows.append("Write an AGENTS.md on how this project is built and tested")
  return rows[:4]

def _named(paths, top):
  """The path that changed last, and how many others there are."""
  when = lambda path: os.lstat(os.path.join(top, path)).st_mtime if os.path.lexists(os.path.join(top, path)) else 0
  last = max(paths, key=when)
  return _brief(last if len(last) <= 40 else os.path.basename(last.rstrip("/"))) + (" and %d more file%s" % (len(paths) - 1, "s" * (len(paths) > 2)) if paths[1:] else "")

CART = '''def total(prices, percent=0):
  """What a cart costs, after a discount in percent."""
  whole = sum(prices)
  return round(whole - percent / 100, 2)
'''
TEST = '''from cart import total

cost = total([20, 30], percent=10)
assert cost == 45, f"a cart of 20 and 30 with 10 percent off costs {cost}, and not 45"
print("the total is right")
'''
def shop():
  """A small project with a fault in it, new at each call, for the work that /demo shows."""
  folder = os.path.join(os.environ["FURB_HOME"], "starters", "shop")
  shutil.rmtree(folder, ignore_errors=True)
  os.makedirs(folder)
  for name, text in ("cart.py", CART), ("test_cart.py", TEST):
    with open(os.path.join(folder, name), "w") as file: file.write(text)
  return folder
