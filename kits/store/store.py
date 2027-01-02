#!/usr/bin/env python3
"""store.py 'asks REPOSITORY' | 'install COMING' | 'drop COMING' | 'news [NAME, or furb]' | 'take NAME COMMIT' | 'has NAME' | 'remove NAME' | 'goes NAME [TREE]'. It answers with one line of JSON.

A kit is a clone in $FURB_HOME/kits. Git there holds all that is known of it: whose it is, which commit runs, and what a person changed."""
import concurrent.futures, contextlib, difflib, json, os, pathlib, re, shlex, shutil, subprocess, sys, tempfile, threading, time, urllib.error, urllib.parse, urllib.request

HOME, ROOT = pathlib.Path(os.environ.get("FURB_HOME", "")), os.environ.get("FURB_ROOT", "")
KITS, COMING = HOME / "kits", HOME / "store"  # COMING holds what a person did not say yes to yet, where furb looks for no kit
API, RAW = [os.environ.get("FURB_GITHUB", "https://" + host) for host in ("api.github.com", "raw.githubusercontent.com")]
CODE = "agent.py", "look.py", "window.py"
OURS = "22837557"  # the account at GitHub that furb comes from. Its name can go to somebody else, and its number cannot
GITHUB = re.compile(r"(?:https://(?:[^/@]+@)?|(?:ssh://)?git@)github\.com[:/]([\w.-]+/[\w.-]+?)(?:\.git)?/?")  # not x.io/github.com/a/b
PUBLIC, SECRET, IMAGES = "furb: public", r"(^|/)(\.env(\..*)?|\.netrc|\.npmrc|\.pypirc|id_(rsa|ed25519|ecdsa)|.*\.(pem|p12|pfx|key|keystore)|credentials(\.json)?)$", (".png", ".jpg", ".jpeg", ".gif", ".webp")
NEVER = [(what, re.compile(form)) for what, form in (  # each begins at fixed signs or a word's start, as a file can be one line of 400 kB
  ("a key", r"-----BEGIN [A-Z ]*PRIVATE KEY|\b(sk|pk|rk)[-_][\w-]{20,}|\bgh[pousr]_\w{30,}|\bgithub_pat_\w{30,}|\bglpat-[\w-]{18,}|\bxox[abeoprs]-[\w-]{10,}|\b(AKIA|ASIA)[0-9A-Z]{16}\b|\bAIza[\w-]{35}|\bnpm_\w{30,}|\bhf_\w{30,}|\beyJ[\w-]{10,}\.eyJ[\w-]{10,}|://[^/\s:@{}$]+:[^/\s@{}$]+@"),
  ("what looks like a key", r"""(?i:(api_?key|token|secret|passw(or)?d|credential)[\w-]{0,40}["']?\s*[:=]\s*["'])(?=[^"']*\d)(?=[^"']*[A-Za-z])[\w+/=.-]{16,}["']"""),
  ("a path of a person", r"(?<![\w.~-])/(Users|home)/(?!(you|me|user|username|name|runner)\b)[A-Za-z0-9][\w.-]*"),
  ("an address of e-mail", r"(?<![\w/.+-])(?!git@)[\w.+-]+@(?!([\w-]+\.)*(example|localhost|test)\b)(?!users\.noreply\.github\.com)([\w-]+\.)+[a-z]{2,}\b"),
  ("a host of a private network", r"(?<![\w-])[\w-]+\.(internal|corp|intranet|ts\.net)\b"))]

class Fault(Exception):
  """Its words say what a person can do."""

def ran(*words): return subprocess.run(words, capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1"))
def git(at, *words, fails=False):
  out = ran("git", "-C", at, "-c", "user.name=furb", "-c", "user.email=furb@localhost", *words)
  if out.returncode and not fails: raise Fault((out.stderr or out.stdout).strip()[-1500:])
  return None if out.returncode else out.stdout.strip()

def web(url):
  """A file or an answer of GitHub, or None when it has none."""
  try:
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "furb"}), timeout=8) as got: return got.read().decode(errors="replace")
  except urllib.error.HTTPError as why:
    if why.code == 404: return None
    raise Fault(f"GitHub answered {why.code}" + ": too many requests. Try again in an hour" * (why.code in (403, 429)))
  except OSError as why: raise Fault("Can't reach GitHub: %s" % (getattr(one := getattr(why, "reason", why), "strerror", None) or one))

def says(toml, key):
  """A line of the head of a kit.toml, read with no parser, which Python 3.9 lacks."""
  found = re.search(r'(?m)^%s\s*=\s*"((?:[^"\\]|\\.)*)"' % key, toml.partition("\n[")[0])
  return json.loads('"%s"' % found[1]) if found else ""

def may(files):
  """What the code of a kit can do on this machine, as its words tell."""
  code, outside = "\n".join(files.get(name) or "" for name in CODE), files.get("look.py") or ""
  does = {"runs commands": r"\bbash\(|call\(\"bash\"|subprocess|os\.system|\bPopen", "writes files": r"\bwrite\(|open\([^)]*['\"][wa]|write_text|shutil\.", "asks agents and people": r"\bask\(|call\(\"ask\"", "changes settings or sessions": r"call\(\"furb\"|send\(", "draws in the window": r"@draws|\bSheet\b|\bView\b"}
  hosts = sorted(set(re.findall(r"https?://([\w.-]+\.\w+)", code)))
  over = re.findall(r"(?m)^(?:async )?def (bash|read|write|say|call|ask|answer|print|forget|begin|run|tell)\(", files.get("agent.py") or "")
  return [what for what, how in does.items() if re.search(how, code)] + ["mentions " + ", ".join(hosts[:6])] * bool(hosts) + ["replaces furb's own " + ", ".join(over)] * bool(over) + ["can run its own files: " + ", ".join(files["more"])] * bool(files["more"])
def can(files): return "It %s." % ", ".join(may(files)) if may(files) else "furb found nothing in its code that reaches outside furb."

def files_of(at, commit="HEAD"):
  """The files that decide what a kit does, as they stand in a commit."""
  names = (git(at, "ls-tree", "-r", "--name-only", commit, fails=True) or "").splitlines()  # none without a commit
  more = [name for name in names if name not in ("kit.toml", *CODE, "check.py", "LICENSE", ".gitignore") and not name.lower().endswith((".md", *IMAGES))]  # furb runs any of them
  return dict({name: git(at, "show", commit + ":" + name) for name in ("kit.toml", *CODE) if name in names}, more=more)

def address(repository): return "https://github.com/" + repository if re.fullmatch(r"[\w.-]+/[\w.-]+", repository) else repository
def kept(at, part, key):
  """What git keeps of a clone, by its own file, since each git can take a second."""
  try: its = (at / ".git/config").read_text().partition("[%s]" % part)[2].partition("\n[")[0]
  except OSError: return ""
  return (re.search(r"(?m)^\s*%s = (.+)$" % key, its) or ["", ""])[1]
def origin(at): return kept(at, 'remote "origin"', "url")
def ours(whose): return whose.split()[-1:] == [OURS]
def official(at): return ours(kept(at, "furb", "owner"))
def owned(url):
  """The numbers that GitHub gave a repository and its owner, its address by the name that it has now, and whether its owner closed it."""
  got = json.loads(web("%s/repos/%s" % (API, found[1])) or "{}") if (found := GITHUB.fullmatch(url)) else {}
  return (f'{got["id"]} {got["owner"]["id"]}', url.replace(found[1], got["full_name"]), got.get("archived")) if got else ("", url, False)

def there(name, his=False):
  """Refuse a kit that is here already. Only one of somebody else takes the place of one that comes with furb."""
  if not his and os.path.isdir(f"{ROOT}/kits/{name}"): raise Fault(f"the kit {name} comes with furb, so it is here already: /kits {name}")
  if (KITS / name).exists(): raise Fault(f"the kit {name} is already installed. Update it by /update {name}, uninstall it in /kits {name}")

def named(name):
  """The repository of the official kit that says this name or title of itself, since its repository can still have an older one."""
  those = [one for one in shown(["+user:uael"]) if one["official"]]
  every = {one["title"].lower().replace(" ", "-"): one for one in those} | {one["name"]: one for one in those}
  if name in every: return every[name]["repository"]
  near = dict.fromkeys(every[one]["name"] for one in difflib.get_close_matches(name, every))
  raise Fault(f"no official kit is called {name}. " + f"The nearest: {', '.join(near)}. " * bool(near) + "All stand in /kits, and one of somebody else is owner/furb-name")

def asks(repository):
  """Bring a repository where nothing of it runs, and say what a person has to know of it. A name alone is that of an official kit, and leads to nobody else. Its folder is of this question alone."""
  if alone := re.fullmatch("(?:furb-)?([^/:]+)", repository.lower()): there(alone[1]); repository = "uael/furb-" + alone[1]
  whose, url, closed = owned(address(repository))
  if alone and not ours(whose): whose, url, closed = owned(address(repository := named(alone[1])))
  name = re.sub(r"^furb-|\.git$", "", re.split(r"[/:]", url.lower().rstrip("/"))[-1])
  if not re.fullmatch(r"[\w-]+", name): raise Fault(f"{repository} is not a kit. Give an official name, owner/furb-name or a git URL")
  if closed and ours(whose): raise Fault(f"{name} is a kit of an older furb, which this one does not run. Those it runs stand in /kits")
  has = next((one.name for one in clones() if whose and kept(one, "furb", "owner") == whose), name)
  there(has, not ours(whose))
  at = COMING / f"{name}.{time.time_ns()}"
  git(COMING, "clone", "-q", url, at.name)
  files = files_of(at)
  if "kit.toml" not in files: drop(at.name); raise Fault(f"{repository} is not a kit: it has no kit.toml")
  git(at, "config", "furb.owner", whose)
  one, title = {"name": says(toml := files["kit.toml"], "name") or name, "at": at.name, "verbs": "agent.py" in files}, says(toml, "title") or name
  if official(at): return dict(one, free=not re.search(r"(?m)^asks\s*=\s*true", toml.partition("\n[")[0]), said=f'**{title}**, an official kit from {repository}: {says(toml, "about")}')
  return dict(one, said="**%s** from %s, version %s\n\n%s\n\n%s It runs on this machine with your rights." % (title, repository, git(at, "log", "-1", "--format=%h of %cs by %an"), says(toml, "about"), can(files)))

def install(coming):
  if (at := KITS / coming.partition(".")[0]).exists(): raise Fault("the kit %s is already installed" % at.name)  # by a yes to another card
  os.rename(COMING / coming, at)
def drop(coming):
  if coming in os.listdir(COMING): shutil.rmtree(COMING / coming, ignore_errors=True)

def number(at):
  """What to compare, of a release or of a folder of the installer. Any other folder has none."""
  found = re.search(r"^(?:https://github\.com/.+/tag/v|/.*/furb/)(\d+)\.(\d+)\.(\d+)(-\w+)?$", at)
  return [*map(int, found.groups()[:3])] if found else []

def newest(root=ROOT, most=86400):
  """The address of a release that is newer than this furb, to which GitHub leads. All windows together ask once a day."""
  kept, at, one = COMING / "furb.json", 0, ""
  with contextlib.suppress(OSError, ValueError): at, one = json.loads(kept.read_text())
  if number(root) and not 0 <= time.time() - at < most:
    out = ran("env", "curl", "-fsSLI", "-m", "8", "-A", "furb", "-o", os.devnull, "-w", "%{url_effective}", "https://github.com/uael/furb/releases/latest")  # env, which says so where no curl is
    if not number(one := out.stdout): raise Fault("Can't reach GitHub: %s" % (out.stderr.strip() or one)[-300:])
    with contextlib.suppress(OSError): COMING.mkdir(exist_ok=True); kept.write_text(json.dumps([time.time(), one]))
  return one if number(root) and number(one) > number(root) else ""

def brings(release):
  """Run the installer of a release, as the line of the README does. It goes on in the daemon of the newer furb."""
  its = ran("env", "curl", "-fsSL", "-m", "60", release.replace("/tag/", "/download/") + "/install.sh")
  if its.returncode: raise Fault("Can't reach GitHub: %s" % its.stderr.strip()[-300:])
  link = os.path.expanduser("~/.local/bin/furb")  # as the installer wrote it, which refuses another form of its path
  out = ran("env", "XDG_DATA_HOME=%s" % pathlib.Path(os.readlink(link) if os.path.islink(link) else ROOT + "/furb").parents[2], "sh", "-c", its.stdout)
  if out.returncode: raise Fault(out.stderr.strip()[-600:])
  return f'{release.rpartition("/v")[2]} ({release})'

def clones(name=""):
  """The kits that came by git, but for links, the work of somebody here. Each takes the name that its maker gives it now, if it is free. An official one that comes with furb by now gives way to that, unless he changed it."""
  those = lambda: [at for at in sorted(KITS.glob("*")) if not at.is_symlink() and origin(at)]
  for at in those():
    with contextlib.suppress(OSError, Fault):  # another window can be first
      if official(at) and at.name in os.listdir(ROOT + "/kits") and not changed(at):
        COMING.mkdir(exist_ok=True)
        shutil.rmtree(at.rename(COMING / f"{at.name}.{time.time_ns()}"))  # so no half of it ever stands there
        continue
      if re.fullmatch(r"[\w-]+", now := says((at / "kit.toml").read_text(), "name")) and now not in os.listdir(KITS) + os.listdir(ROOT + "/kits"): at.rename(KITS / now)
  has = {at.name: at for at in those()}
  if name and name not in has: raise Fault(f"{name} was not installed from a repository. These were: {', '.join(has) or 'none'}")
  return [has[name]] if name else [*has.values()]

def news(name=""):
  """What is newer in each clone, to read before it runs. What is `free` a person takes unread: furb, and each official kit with it."""
  found = []
  if name == "furb" and not number(ROOT): raise Fault(f"this furb did not come by the installer, so update it where you got it: {ROOT}")
  if name in ("", "furb") and (one := newest(most=0)):
    found.append({"name": "furb", "verbs": False, "free": True, "commit": one, "said": "**furb %s** is out: %s\n\nRunning work and what you've typed are kept." % (one.rpartition("/v")[2], one)})
  for at in clones(name) if name != "furb" else filter(official, clones()):
    try: found += newer(at)
    except Fault as why:
      if name == at.name: raise
      found.append({"name": at.name, "why": str(why)})  # one whose repository is gone holds up no other
  alone = sum("diff" in one for one in found) == 1
  for one in found:
    if diff := one.pop("diff", ""): one["said"] += "\n\n" + (diff if alone else f'`/update {one["name"]}` shows each changed line first.')
  return found

def newer(at):
  git(at, "fetch", "-q", "--prune", "origin", "HEAD", "+refs/heads/*:refs/remotes/origin/*")
  if not (new := git(at, "rev-list", "-1", "HEAD..FETCH_HEAD")): return []
  if not origin(at).startswith("/"):
    whose, url, _ = owned(origin(at))
    if kept(at, "furb", "owner") != whose: raise Fault(f"{at.name} now comes from another repository or owner, so furb did not update it. Look at {origin(at)}. If you trust it, uninstall it and install it again")
    if url != origin(at): git(at, "remote", "set-url", "origin", url)  # it got another name there, which /kits then shows too
  files, base = files_of(at, new), git(at, "merge-base", "HEAD", new)
  one = {"at": at.name, "name": says(files.get("kit.toml", ""), "name") or at.name, "verbs": "agent.py" in files, "commit": new}
  if official(at): return [dict(one, free=True, said=f'**{one["name"]}**, an official kit, has an update.')]
  had = may(files_of(at, base))
  more = [one for one in may(files) if one not in had]
  diff = "\n".join(filter(None, (git(at, "diff", base, new, "--", *those) for those in ((".", ":!check.py", ":!README.md"), ("check.py", "README.md"))))).split("\n")  # what seldom runs comes last
  said = ["**%s** has an update:" % one["name"], git(at, "log", "-20", "--format=- %s", base + ".." + new), "New in what it can do: it %s." % ", ".join(more) if more else "It can't do anything new."] + ["Your own changes are kept."] * changed(at)
  lines = ["```diff\n%s\n```" % "\n".join(diff[:60]).replace("```", "` ` `")] + ["%d more lines: `git -C %s diff %s %s`" % (len(diff) - 60, at, base[:9], new[:9])] * (len(diff) > 60)
  return [dict(one, said="\n\n".join(said), diff="\n\n".join(lines))]

def changed(at): return bool(git(at, "status", "--porcelain") or git(at, "rev-list", "-1", "--all", "--not", "--remotes"))

def take(name, commit):
  """Run the commit that he read, with what he changed on top, or nothing of it."""
  if name == "furb": return brings(commit)
  [at] = clones(name)
  if git(at, "status", "--porcelain"): git(at, "add", "-A"); git(at, "commit", "-qm", "What was changed here")
  if git(at, "merge", "-q", "--no-edit", commit, fails=True) is None:
    both = git(at, "diff", "--name-only", "--diff-filter=U")
    git(at, "merge", "--abort", fails=True)
    raise Fault("you and its author changed the same lines of %s, so the update was not installed and your version keeps running. An agent can merge both: git -C %s merge %s" % (both.replace("\n", ", ") or name, at, commit[:9]))
  return git(at, "log", "-1", "--format=%h")

def remove(name):
  """Take a kit away. What was changed in it stays beside the kits."""
  [at] = clones(name)
  if not changed(at): return shutil.rmtree(at)
  return str(at.rename(COMING / f"{name}-{time.time():.0f}"))

def gh(*words):
  try: out = ran("gh", *words)
  except FileNotFoundError: raise Fault("This needs GitHub's program gh: https://cli.github.com. Then sign in with `gh auth login`.")
  if out.returncode: raise Fault("gh %s: %s" % (" ".join(words[:2]), out.stderr.strip()[-600:]))
  return out.stdout

def wrong_in(at, paths, names):
  """Each place of what must not go out. A key is named and never shown."""
  forms, found = [*NEVER, *[("`%s`" % one, re.compile(r"(?<!\w)%s(?!\w)" % re.escape(one), re.I)) for one in names]], []
  for path in paths:
    data = b"" if (at / path).is_symlink() else (at / path).read_bytes()
    if re.search(SECRET, path): found.append("`%s` holds secrets, by its name" % path)
    elif (at / path).is_symlink(): found.append("`%s` is a link, which leads nowhere for others" % path)
    elif path.lower().endswith(IMAGES): continue
    elif b"\0" in data or len(data) > 400_000: found.append("`%s` is no text that a person can read" % path)
    else: found += ["`%s:%d` holds %s" % (path, n, what) for n, line in enumerate(data.decode(errors="replace").split("\n"), 1) if PUBLIC not in line for what, form in forms if form.search(line)]
  return found

def goes(name, seen=""):
  """Give a kit of his to everyone, as one commit with the files that he read: no commit and no address of his own leaves this machine. With no tree that he saw it only says what would go out."""
  at, own = (KITS / name).resolve(), COMING / f"{name}.git"
  if not (at / "kit.toml").is_file(): raise Fault(f"No kit {name} stands in {KITS}. One of a session or a project moves there first")
  me = json.loads(gh("api", "user"))
  repository = f'{me["login"]}/furb-{name}'
  url, toml = address(repository), (at / "kit.toml").read_text()
  as_him = "-c", "user.name=" + me["login"], "-c", "user.email=%s+%s@users.noreply.github.com" % (me["id"], me["login"]), "-c", "credential.https://github.com.helper=!gh auth git-credential"
  def its(*words): return git(at, *as_him, "--git-dir", own, "--work-tree", ".", *words)
  shutil.rmtree(own, ignore_errors=True)
  git(COMING, "init", "-q", "--bare", own)
  (own / "info").mkdir(exist_ok=True)
  (own / "info/exclude").write_text("__pycache__/\n.DS_Store\nnode_modules/\n.venv/\n*.local.md\n")
  its("add", "-A")
  paths, tree = [*filter(None, its("ls-files", "-z").split("\0"))], its("write-tree")
  names = {me.get("name"), me.get("company"), pathlib.Path.home().name, *[git(at, "config", "--global", "user." + key, fails=True) for key in ("name", "email")]} - {None, me["login"], "home", "root", "user", "admin", "runner"}
  wrong = [f"It lacks {what}" for file, what in {"README.md": "a README.md with what it gives and `/install %s`" % repository, "LICENSE": "a LICENSE that he chooses", "check.py": "a check.py with its laws"}.items() if file not in paths] + ["It lacks an `about` in kit.toml"] * (not says(toml, "about")) + wrong_in(at, paths, [one for one in names if len(one) > 3])
  if wrong: raise Fault("%s can't be published yet:\n%s\nIf a line holds nothing private, end it with `%s`." % (name, "\n".join("- " + one for one in wrong[:20]), PUBLIC))
  stands = git(at, "ls-remote", "--symref", url, "HEAD", fails=True)
  branch, tip = [(re.search(form, stands or "") or ["", other])[1] for form, other in ((r"refs/heads/(\S+)", "main"), (r"(?m)^(\w{40})\tHEAD", ""))]
  if tip: its("fetch", "-q", url, tip)
  if not seen:
    images = [f"`{one}`" for one in paths if one.lower().endswith(IMAGES)]
    what = "It goes on top of what stands there:\n\n```\n%s\n```" % its("diff", "--stat", tip, tree) if tip else "Its files: %s." % ", ".join(f"`{one}`" for one in paths)
    return {"tree": tree, "said": "\n\n".join(["Publish **%s** as the public repository [%s](%s)? You can't fully take back what was public once." % (says(toml, "title") or name, repository, url), what, "A search for common patterns found no key, private path or name of yours in them."] + ["Check %s yourself: furb does not read what an image shows." % ", ".join(images)] * bool(images))}
  if seen != tree: raise Fault(f"{name} changed after you read it, so nothing was published.")
  commit = its("commit-tree", tree, *["-p", tip] * bool(tip), "-m", ("Change " if tip else "Publish ") + name)
  if stands is None: gh("repo", "create", repository, "--public")
  its("push", "-q", url, commit + ":refs/heads/" + branch)
  gh("repo", "edit", repository, "--description", says(toml, "about")[:350], "--add-topic", "furb-kit")
  shutil.rmtree(own)
  return {"said": f"{name} is public at {url}. Anyone can install it with `/install {repository}`."}

def shown(whose=("+user:uael", "")):
  """The kits at GitHub: the official ones by their title, then those of others with the most stars first."""
  asked = [API + "/search/repositories?per_page=50&sort=stars&q=topic:furb-kit" + one for one in whose]
  with concurrent.futures.ThreadPoolExecutor(16) as pool:
    got = [*{one["full_name"]: one for its in pool.map(web, asked) for one in json.loads(its or "{}").get("items", [])}.values()]
    tomls = [*pool.map(lambda one: web("%s/%s/HEAD/kit.toml" % (RAW, one["full_name"])), got)]
  all_ = [{"name": says(toml, "name") or one["full_name"].lower().rpartition("/furb-")[2], "repository": one["full_name"], "as": one["full_name"], "official": str(one["owner"]["id"]) == OURS, "known": "★ %d  " % one["stargazers_count"] * bool(one["stargazers_count"]) + one["pushed_at"][:10], "title": says(toml, "title"), "about": says(toml, "about")} for one, toml in zip(got, tomls) if toml]
  for one in all_:
    if one["official"]: one["as"] = one["name"]  # what stands behind /install
  return sorted(all_, key=lambda one: (0, one["title"].lower()) if one["official"] else (1, ""))

def touched(at):
  """When something in a clone changed last."""
  found = [at / ".git/index"]
  for folder, inner, files in os.walk(at):
    inner[:] = [name for name in inner if name not in (".git", "__pycache__")]
    found += [os.path.join(folder, name) for name in ("", *files)]
  return max(os.lstat(one).st_mtime for one in found if os.path.lexists(one))

def here_(most=5):
  """The kits that came by git, then those that he made himself. What git said of one stands in its clone for ten minutes, or until something there changes, so all windows ask once. After `most` seconds those without an answer are `late`, and the next look goes on from there."""
  was = {}
  for at in clones():
    try: was[at] = json.loads((at / ".git/furb.json").read_text())
    except (OSError, ValueError): was[at] = {"at": 0, "row": {"name": at.name}}
  rows, rest, until = {at: dict(one["row"], late=True) for at, one in was.items()}, iter(sorted(was, key=lambda at: -was[at]["at"])[::-1]), time.time() + most
  def asks(at):
    one, now, old = was[at], touched(at), time.time() - was[at]["at"] > 600
    if one.get("touched") == now and not old: return one["row"]
    def keeps(**new): one.update(new); (at / ".git/furb.json").write_text(json.dumps(one))
    try:
      if old:
        git(at, "fetch", "-q", "--prune", "origin")
        keeps(at=time.time(), touched=0)  # so the next look goes on behind it, however slow git is
      said = git(at, "--no-optional-locks", "status", "--porcelain=v2", "--branch")
      ahead, behind = map(int, found.groups()) if (found := re.search(r"(?m)^# branch\.ab \+(\d+) -(\d+)", said)) else (0, 0)
      row = {"name": at.name, "commit": git(at, "log", "-1", "--format=%h of %cs"), "changed": bool(ahead or re.search("(?m)^[^#]", said)), "newer": behind}
    except Fault as why: row = {"name": at.name, "why": str(why).split("\n")[0]}
    keeps(touched=now, row=row)
    return row
  def goes_on():
    for at in rest: rows[at] = asks(at)
  threads = [threading.Thread(target=goes_on, daemon=True) for _ in range(8)]
  for one in threads: one.start()
  for one in threads: one.join(max(0, until - time.time()))
  return [dict(row, **{"from": origin(at).replace("https://", ""), "by": "official" if official(at) else "by " + re.split("[/:]", origin(at).rstrip("/"))[-2], "how": "checking" if row.get("late") else row.get("why") or "version " + row["commit"] + ", changed by you" * row["changed"]}) for at, row in rows.items()] + [{"name": at.name, "own": True} for at in sorted(KITS.glob("*")) if (at / "kit.toml").is_file() and (at.is_symlink() or not origin(at))]

def about(repository):
  """What a kit that nobody installed yet can do, by the same look as the question."""
  with tempfile.TemporaryDirectory() as at:
    git(at, "clone", "-q", "--depth", "1", address(repository), "kit")
    return can(files_of(pathlib.Path(at) / "kit"))

if __name__ == "__main__":
  for at in KITS, COMING: at.mkdir(exist_ok=True)
  try: print(json.dumps({"asks": asks, "install": install, "drop": drop, "news": news, "take": take, "has": lambda name: len(clones(name)), "remove": remove, "goes": goes}[(words := shlex.split(sys.argv[1]))[0]](*words[1:])))
  except Fault as why: sys.exit(str(why))
