"""A release of furb: for each system an archive that stands anywhere, and the script that brings it.

release/make.py part TARGET OUT      what a machine of that system alone can make: the program, with the interpreter beside it
release/make.py app OUT [FLAG ..]    the app for the Mac, OUT/furb.app. With flags for swiftc, as -D TRY, it is one for a try, which keeps nothing where that of a person does
release/make.py join PARTS OUT [AT]  the release from the parts, PARTS/<target>/. AT is where its files will lie. With none they lie at GitHub, and the notices of all that furb is made from go into each archive
release/make.py ships                the paths of this tree that go into each archive as they are"""
import hashlib, json, os, pathlib, re, shutil, subprocess, sys, tarfile, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOLS = ["kit", "engine", "play", "look"]  # what proves a kit where furb is installed, and each file beside them that one of them imports
for name in TOOLS: TOOLS += [one for line in re.findall(r"(?m)^ *(?:from|import) (.+)", (ROOT / f"check/{name}.py").read_text()) for one in re.findall(r"\w+", line) if one not in TOOLS and (ROOT / f"check/{one}.py").exists()]
APP = "furb.app/Contents/MacOS/furb-macos"
TEXTS = "crates/furb-daemon/bin", "crates/furb-agent/text", "crates/furb-agent/interpreter/kernel.py", "crates/furb-agent/interpreter/crosses.py", "crates/furb-client/widgets", "kits", "check/scripted", "check/maker", "check/ssh", "check/stories.toml", "check/clock.c", "LICENSE", "KITS-EXCEPTION", "README.md", *(f"check/{name}.py" for name in TOOLS)
OTHERS = {  # what no crate names
  "Python, in the interpreter": "https://raw.githubusercontent.com/python/cpython/v%s/LICENSE",
  "wasi-libc, in the interpreter": "https://raw.githubusercontent.com/WebAssembly/wasi-libc/main/LICENSE",
  "musl, in the programs for Linux": "https://raw.githubusercontent.com/kraj/musl/master/COPYRIGHT",
  "The library of Rust": "https://raw.githubusercontent.com/rust-lang/rust/main/LICENSE-MIT"}

def ran(*command, **env): return subprocess.run(command, cwd=ROOT, check=True, env={**os.environ, **env}, stdout=subprocess.PIPE, text=True).stdout

def app(out, *flags):
  at, icon = out / "furb.app/Contents", (ROOT / "apps/mac/furb.png").read_bytes()
  for name in ("MacOS", "Resources"): (at / name).mkdir(parents=True, exist_ok=True)
  ran("swiftc", *flags or ("-O", "-wmo"), "-parse-as-library", "-swift-version", "6", "-default-isolation", "MainActor", "-target", "arm64-apple-macos26.0", *map(str, (ROOT / "apps").glob("[ms]*/" + "**/" * bool(flags) + "*.swift")), "-o", str(out / APP))
  (at / "Resources/furb.icns").write_bytes(b"icns" + (len(icon) + 16).to_bytes(4, "big") + b"ic10" + (len(icon) + 8).to_bytes(4, "big") + icon)
  (at / "Info.plist").write_text((ROOT / "apps/mac/Info.plist").read_text().replace("@VERSION@", version()).replace("com.github.uael.furb", "dev.furb.try" if flags else "com.github.uael.furb"))
  ran("codesign", "--force", "--sign", "-", str(out / "furb.app"))  # else a Mac starts it not

def part(target, out):
  ran("cargo", "build", "--locked", "--release", "-p", "furb", "--target", target, CARGO_PROFILE_RELEASE_STRIP="true")
  (out / "interpreter").mkdir(parents=True)
  shutil.copy2(ROOT / "target" / target / "release/furb", out)
  for name in ("interpreter.wasm", "library.json"): shutil.copy2(pathlib.Path.home() / ".cache/furb/interpreter" / name, out / "interpreter")
  at = tempfile.mkdtemp()  # for its compiled form, or each first start makes it
  ran(out / "furb", "repair", HOME=at, FURB_HOME=f"{at}/h", FURB_ROOT=str(ROOT), FURB_INTERPRETER=str(out / "interpreter"))
  shutil.copy2(*pathlib.Path(at).rglob("*.cwasm"), out / "interpreter")
  while os.path.exists(at): shutil.rmtree(at, ignore_errors=True)  # its daemon still writes there
  built = ROOT / "swift/furb.app"  # prove.yml keeps it while no Swift changes
  if target.endswith("-darwin"): shutil.copytree(built, out / "furb.app") if built.exists() else app(out)

def version():
  """The one of Cargo.toml, and once that is out its last number counts the commits since, so of two furbs the higher one is newer, also where one was built on a machine of its own."""
  one, parts = re.search(r'(?m)^version = "(.+)"', (ROOT / "Cargo.toml").read_text())[1], lambda number: [*map(int, number.split("."))]
  out = re.findall(r"(?m)^v(\d+\.\d+\.0)$", ran("git", "tag"))  # also one that was cut beside main
  if parts(one)[2] or parts(one) < max(map(parts, out), default=[]): sys.exit(f"Cargo.toml says {one}. The last number counts commits, so a release of its own ends in .0 and is higher than {' and '.join(out)}")
  return one[:-1] + ran("git", "rev-list", "--count", "--first-parent", f"v{one}..HEAD").strip() if one in out else one

def notices():
  """Each thing that furb is made from with its license, and each text of a license once."""
  at, texts = {(one["name"], one["version"]): pathlib.Path(one["manifest_path"]).parent for one in json.loads(ran("cargo", "metadata", "--format-version", "1", "--locked"))["packages"]}, {}
  for row in sorted(set(ran("cargo", "tree", "-p", "furb", "-e", "normal", "--target", "all", "--prefix", "none", "-f", "{p}|{l}", "--no-dedupe").splitlines()) - {""}):
    crate, _, license = row.partition("|")
    name, version, *local = crate.split()
    if any("/crates/" in one for one in local): continue
    found = [one.read_text(errors="replace").strip() for one in sorted(at[name, version[1:]].iterdir()) if re.match(r"(?i)(licen[sc]e|copying|copyright|notice)", one.name) and one.is_file()]
    for text in found or [f"Its license is {license}, and it brings no text of it."]: texts.setdefault(text, []).append(f"{name} {version[1:]}, {license}")
  python = re.search(r"Python-([\d.]+)\.tar", (ROOT / "crates/furb-agent/interpreter/interpreter.lock").read_text())[1]
  for name, url in OTHERS.items():
    texts.setdefault(ran("curl", "-fsSL", "--retry", "6", "--retry-all-errors", url.replace("%s", python)).strip(), []).append(name)
  return "\n\n".join("\n".join(names) + "\n\n" + text for text, names in texts.items()) + "\n"

def join(parts, out, at=""):
  short, when, day = ran("git", "log", "-1", "--format=%h %ct %cd", "--date=format:%-d %B %Y", "--abbrev=9").strip().split(" ", 2)
  out.mkdir(parents=True)
  (out / "changes").write_text(ran("git", "log", "--first-parent", "--format=%h %s", "--abbrev=9"))
  (out / "NOTICES").write_text("" if at else notices())
  number = version()
  (out / "version").write_text(f"{number.rpartition('.')[0] + '.0' if at else number} ({short}, {day})\n")  # with a new one each session reads its whole past anew, which one built here each hour is not worth
  files, sums = {name: ROOT / name for name in ran("git", "ls-files", "-co", "--exclude-standard", "--deduplicate", *TEXTS).splitlines()} | {name: out / name for name in ("changes", "NOTICES", "version")}, []
  def plain(one):  # the program is run by all, and a session knows a build by its size and time
    one.uid, one.gid, one.uname, one.gname, one.mtime, one.mode = 0, 0, "", "", int(when), 0o755 if one.name in ("furb", APP) or one.mode & 0o100 else 0o644
    return one
  for target in sorted(one for one in parts.iterdir() if one.is_dir()):
    archive = out / f"furb-{target.name}.tar.gz"
    with tarfile.open(archive, "w:gz", compresslevel=1 if at else 9) as tar:  # unpacked at once it need not be small
      for name, path in files.items() | {str(one.relative_to(target)): one for one in target.rglob("*") if one.is_file()}.items(): tar.add(path, name, filter=plain)
    sums.append(f"{hashlib.sha256(archive.read_bytes()).hexdigest()} {target.name}")
    print(f"{archive.name}: {archive.stat().st_size / 1e6:.1f} MB")
  for name in ("changes", "NOTICES", "version"): (out / name).unlink()
  script = (ROOT / "release/install.sh").read_text()
  for mark, value in {"@FROM@": at or f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/releases/download/v{number}", "@NAME@": f"{number}-{short}", "@SUMS@": "\n".join(sums)}.items(): script = script.replace(mark, value)
  (out / "install.sh").write_text(script)

what, *words = sys.argv[1:] or [""]  # no match, since a Mac has Python 3.9
if what == "app" and words: app(pathlib.Path(words[0]).resolve(), *words[1:])
elif what == "part" and len(words) == 2: part(words[0], pathlib.Path(words[1]).resolve())
elif what == "join" and len(words) in (2, 3): join(pathlib.Path(words[0]).resolve(), pathlib.Path(words[1]).resolve(), *words[2:])
elif what == "ships": print(*TEXTS)
else: sys.exit(__doc__)
