"""The door: each play, check and try of furb and its kits runs behind it, so none can harm who runs it.

python3 -B check/door.py COMMAND ..    a script of your own. What imports play, kit or trial goes behind it by itself
python3 -B check/door.py --furb 'furb run one "print(40 + 2)"'    a shell with a furb of its own, whose session `one` says back what it heard. Its `ask` never answers

A run has one folder, /tmp/fd*, for its HOME and its TMPDIR. It reads LENT of his home and TAKES of his environment. On a Mac the system refuses all else: to write or delete outside of it and of WRITES, a socket or a signal to another program, as his furb or his Rex, his clipboard, his keychain, his screen, and a login, so nothing in there asks a real model. `target/` stands open to `cargo` and what imports play, kit or trial. `LENDS=PATH:PATH` in front names what this run may change too.
What it refused says `log show --last 1m --predicate 'eventMessage CONTAINS "deny(1)"'`. No program begins a sandbox of its own in there, so Chrome needs `--no-sandbox`. `WALLS=1` lets `sandbox-exec` out, for what plays a wall, as at GitHub.
Once the command has ended, by a KILL too, all that it began ends, and the folder goes."""
import contextlib, ctypes, os, pathlib, pwd, random, re, resource, shutil, subprocess, sys, tempfile, time

ROOT, HOME, MAC = pathlib.Path(__file__).resolve().parents[1], pathlib.Path.home(), sys.platform == "darwin"
TAKES = r"PATH|USER|LOGNAME|TERM|LANG|LC_\w+|CI|SDKROOT|CPATH|LIBRARY_PATH|VIRTUAL_ENV|(CARGO|RUST|UV|PYTHON|GITHUB|RUNNER|TIKTOKEN)\w*|GH_TOKEN|GIT_INDEX_FILE|ALL_LAWS|CLAIMS|WALL|STILL|FURB_KITS|FURB_PLAYED"
LOGINS = r"[.](claude[^/]*(/[.]c|[.]json)|codex/auth|pi/agent/auth|config/(furb|opencode)|local/share/opencode/auth|furb/home/providers/keys)|Library/Keychains"  # where programs keep a login: no test asks a real model, since that costs
TRY = '''export FURB_HOME=$HOME/h; mkdir $FURB_HOME; printf 'model = "scripted/echo"\nkits.scripted.from = "%s"\n' "$FURB_ROOT/check/scripted" > $FURB_HOME/furb.toml
at=${FURB_PLAYED:-$FURB_ROOT/target/debug/furb}; [ -x "$at" ] || { echo "$at is not built"; exit 1; }; n=$(git -C "$FURB_ROOT" rev-list --count --since=$(date -r "$at" +%s) HEAD -- '*.rs')
[ "$FURB_PLAYED" ] || [ "${n:-0}" = 0 ] || trap "echo '$n commits of Rust came after this build: cargo build, or FURB_PLAYED=\\$(realpath ~/.local/bin/furb)' >&2" EXIT
PATH=$(dirname "$at"):$PATH; furb begin one > /dev/null; '''
KIND = "fd"
WRITES = ".cache/uv", ".cache/furb/made", ".cache/furb/kits-1", ".cache/furb/interpreter/cache", ".cache/furb-voice", ".cargo/registry", ".cargo/git", ".npm"
LENT = ".cache/furb/interpreter", ".cache/furb-tiktoken", ".local/share/uv", ".local/share/mise", ".config/mise", "Library/Caches/ms-playwright", *WRITES
CLEARS = """for one in "$0"/*/h2; do [ ! -d "$one" ] || hdiutil detach -force "$one" || sudo -n umount "$one"; done
find "$0/.cache/furb/made/" -type f -mtime +2 -delete; chmod -R u+w "$0"; rm -rf "$0" """  # a play had shut a folder or made a disk, and each text of a day leaves 18 MB

def behind(at, *command, lends=()):
  if not MAC: return command
  # `(remote unix-socket)` in the rule on sockets refuses each hard link too, and each play would compile the interpreter anew.
  own = " ".join(f'(subpath "{os.path.realpath(one)}")' for one in (at, *(HOME / one for one in WRITES), *lends))
  free = "GITHUB_ACTIONS" in os.environ
  walls = ' (literal "/usr/bin/sandbox-exec")(literal "/usr/bin/log")' * (command[0] == "cargo" or "WALLS" in os.environ or free)  # what it starts is out of the door
  images = " ".join(rf'(regex #"^{re.escape(os.path.realpath(one))}/.*\.(png|gif|mp4|svg)$")' for one in ("/tmp", tempfile.gettempdir()))
  return "/usr/bin/sandbox-exec", "-p", f"""(version 1)(allow default)
(deny file-write*)(allow file-write* {own} (subpath "/dev") (regex #"^/private/(tmp/diff[.][^/]+$|var/folders/.*/(xcrun_db|T/(TemporaryItems/NSIRD_|com[.]google[.]Chrome[.]|[.]?[0-9A-F]+-[0-9A-F]+-[0-9A-F]+-[0-9A-F]+-[0-9A-Za-z-]+$)))"))
(allow file-write-create file-write-data {images})
(deny file-read-data (regex #"^{re.escape(pwd.getpwuid(os.getuid()).pw_dir)}/({LOGINS})"))
(deny network-outbound (subpath "/"))(allow network-outbound {own} (literal "/private/var/run/mDNSResponder"))
{"" if free else "(deny signal)(allow signal (target same-sandbox))"}
(deny appleevent-send)(deny process-exec (literal "/usr/bin/open") (literal "/bin/launchctl") (literal "/usr/bin/pbcopy") (literal "/usr/bin/pbpaste") (literal "/usr/bin/security") (literal "/usr/sbin/screencapture"))(allow process-exec (literal "/bin/ps"){walls} (with no-sandbox))
(deny mach-lookup (global-name "{os.path.basename(at)}") (global-name-regex #"^com[.]apple[.](audio[.](audiohald|coreaudiod)$|windowserver|SecurityServer$|securityd)"))""", *command

def those(at):
  """All that still runs behind this door: a Mac says which process may not ask for its name, and Linux what a process was given."""
  if MAC:
    asks = ctypes.CDLL(None).sandbox_check
    asks.argtypes = ctypes.c_int, ctypes.c_char_p, ctypes.c_int
    held = lambda pid, name: asks(pid, b"mach-lookup", 2 | 1 << 30, ctypes.c_char_p(name.encode())) == 1
    return [pid for pid in map(int, subprocess.run(["ps", "-axo", "pid="], stdout=subprocess.PIPE).stdout.split()) if held(pid, os.path.basename(at)) and not held(pid, "door")]
  found = []
  for one in pathlib.Path("/proc").glob("[0-9]*"):
    with contextlib.suppress(OSError):
      words = (one / "cmdline").read_bytes()
      if b"--closes" not in words and at.encode() in (one / "environ").read_bytes() + words + os.fsencode(os.readlink(one / "cwd")): found.append(int(one.name))  # a closer that ended another one, and was then ended itself, left a folder
  return [pid for pid in found if pid != os.getpid()]

def closes(at, maker):
  """Waits outside until the maker of this folder is gone, and takes along what a door left that died with its closer."""
  while os.getppid() == maker: time.sleep(0.1)
  def lives(pid):
    try: return os.kill(pid, 0) is None
    except OSError as fault: return isinstance(fault, PermissionError)
  for one in at, *(str(one) for one in pathlib.Path("/tmp").glob(KIND + "*-*") if (by := re.match(KIND + r"(\d+)-", one.name)) and not lives(int(by[1]))):
    for _ in range(100):
      if not (left := those(one)): break
      for pid in left:
        with contextlib.suppress(OSError): os.kill(pid, 9)
      time.sleep(0.05)
    subprocess.run(behind(one, "/bin/sh", "-c", CLEARS, one))

def apart(at):
  """The environment in which git makes objects of this repository and writes none of them into it."""
  objects, index = subprocess.run(["git", "-C", at, "rev-parse", "--path-format=absolute", "--git-path", "objects", "--git-path", "index"], check=True, stdout=subprocess.PIPE, universal_newlines=True).stdout.splitlines()
  to = tempfile.mkdtemp()
  return {"GIT_OBJECT_DIRECTORY": to, "GIT_ALTERNATE_OBJECT_DIRECTORIES": objects, "GIT_INDEX_FILE": shutil.copy2(index, to + "/index")}

def inside(): return "DOOR" in os.environ and (not MAC or ctypes.CDLL(None).sandbox_check(os.getpid(), None, 0) == 1)

def folder(begins):
  """A long name broke the rows in which a play looks for a word. It has no digit, as `f1/38` holds the `1/3` of a count, and no vowel, so it is no word."""
  while True:
    with contextlib.suppress(FileExistsError): os.mkdir(at := begins + "".join(random.choices("bcdfghjkmnpqrstvwxz", k=2)), 0o700); return at

def enters(*command):
  """Goes behind the door with this command, which keeps the number of this process."""
  if inside(): os.execvp(command[0], command)
  with contextlib.suppress(FileExistsError): (HOME / LENT[0]).is_dir() and os.symlink(HOME / LENT[0], ROOT / "interpreter")  # a clone has none
  at = folder(f"/tmp/{KIND}{os.getpid()}-")
  for one in "made", "kits-1": (HOME / ".cache/furb" / one).mkdir(parents=True, exist_ok=True)
  for one in LENT:
    if (HOME / one).exists() and not (to := pathlib.Path(at, one)).exists(): to.parent.mkdir(parents=True, exist_ok=True); to.symlink_to(HOME / one)
  subprocess.Popen([sys.executable, "-B", __file__, "--closes", at, str(os.getpid())], cwd="/", env={name: value for name, value in os.environ.items() if name != "FURB_JOB"}, stdin=-3, stdout=-3, stderr=-3, start_new_session=True)  # it outlives its command, which is no fault to tell
  if (most := resource.getrlimit(resource.RLIMIT_NPROC))[0] > 0: resource.setrlimit(resource.RLIMIT_NPROC, (most[0] * 2 // 3, most[1]))  # a stand-in that began itself over and over took all 6,000 that this user has, and no other program could begin
  env = {"CARGO_HOME": str(HOME / ".cargo"), "RUSTUP_HOME": str(HOME / ".rustup")}  # by another path all that is compiled would be old
  env.update({name: os.path.expanduser(value) for name, value in os.environ.items() if re.fullmatch(TAKES, name)})
  env["PATH"] = ":".join(one for one in env.get("PATH", os.defpath).split(":") if not os.path.exists(one + "/../kit.toml"))  # else a check meets the programs of the installed kits
  builds = [ROOT / "target"] * (__name__ != "__main__" or command[0] == "cargo")
  words = behind(at, *command, lends=builds + [os.path.expanduser(one) for one in os.environ.get("LENDS", "").split(":") if one])
  os.execvpe(words[0], words, {**env, "DOOR": at, "HOME": at, "TMPDIR": at, "XDG_RUNTIME_DIR": at, "FURB_ROOT": os.environ.get("STILL", str(ROOT)), "GIT_OPTIONAL_LOCKS": "0"})

if __name__ != "__main__":
  if "--laws" not in sys.argv and not inside(): sys.exit("Give this program as a file: it begins anew behind the door") if sys.argv[0] in ("", "-") else enters(sys.executable, *getattr(sys, "orig_argv", ["", "-B", *sys.argv])[1:])
elif sys.argv[1:2] == ["--closes"]: closes(sys.argv[2], int(sys.argv[3]))
else: enters(*(["sh", "-c", TRY + sys.argv[2]] if sys.argv[1] == "--furb" else sys.argv[1:])) if sys.argv[1:] not in ([], ["--furb"]) else sys.exit(__doc__)
