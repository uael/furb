"""mutate.py: which fault in our Rust no play sees. Each condition can be turned round and each act left out, all in one build, and a number in the program says which one is on.

uv run -q --no-project -p 3.14 --with tree-sitter --with tree-sitter-rust python -B mutate.py make TREE     plants them in a clone, and writes ../mutants.json beside it
uv run -q --no-project -p 3.14 --with pyte python -B mutate.py reach|judge|sweep|chaos --plan=FILE --to=FILE     in that clone: what each story reaches, and which story is red with each fault, at GitHub on Linux. A sweep asks each story for many faults at once, by rows [story, [id, ..]], for those that a judge left unseen
A number never changes a line, so a fault stands where it stands in the clean text."""
import base64, collections, concurrent.futures, contextlib, itertools, json, os, pathlib, re, shutil, subprocess, sys, tempfile, threading, time, zlib
HERE, ROOT = pathlib.Path(__file__).resolve().parent, pathlib.Path.cwd()
words = sys.argv[1:]
def word(name, other): return next((one[len(name) + 3:] for one in words if one.startswith(f"--{name}=")), other)
def ran(*line, **more): return subprocess.run([*map(str, line)], capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL, **more)
MARK = b"MUTANT-SELECT:"
SWITCH = """#![allow(warnings, clippy::all, clippy::pedantic, unsafe_code)]
use std::{fs::File, hint::black_box, io::Write as _, sync::{OnceLock, atomic::{AtomicU8, Ordering}}};
static SELECT: [u8; 640] = *b"MUTANT-SELECT:""" + "0" * 625 + """.";
static ON: OnceLock<(u32, Option<File>, [u8; 312])> = OnceLock::new();
static SEEN: [AtomicU8; 4096] = [const { AtomicU8::new(0) }; 4096];
pub fn f(n: u32) -> bool {
  let (on, to, many) = ON.get_or_init(|| {
    let whole = black_box(&SELECT);
    if whole[14] == b'G' {  // many at once, each a bit in hex
      let digit = |at: usize| (whole[at] as char).to_digit(16).unwrap_or(0) as u8;
      return (0, None, std::array::from_fn(|at| digit(15 + at * 2) << 4 | digit(16 + at * 2)));
    }
    let text = std::str::from_utf8(&whole[14..24]).unwrap_or("");
    match text.strip_prefix('R') {
      Some(one) => (0, File::options().append(true).create(true).open(format!("/tmp/reach/{one}")).ok(), [0; 312]),
      None => (text.trim_start_matches('0').parse().unwrap_or(0), None, [0; 312]),
    }
  });
  if let Some(mut to) = to.as_ref() {
    let bit = 1 << (n % 8);
    if SEEN[n as usize / 8].fetch_or(bit, Ordering::Relaxed) & bit == 0 {
      let (mut text, mut left) = ([b'\\n'; 8], n);
      for at in (0..7).rev() { text[at] = b'0' + (left % 10) as u8; left /= 10; }
      drop(to.write_all(&text));
    }
  }
  *on == n || many.get(n as usize / 8).is_some_and(|bits| bits >> (n % 8) & 1 == 1)
}
"""
BOOLS = {"filter", "any", "all", "position", "rposition", "find", "is_some_and", "is_none_or", "is_ok_and", "is_err_and", "retain", "take_while", "skip_while", "partition", "map_while"} - {"map_while"}
COMPARES, LOGIC = {"==", "!=", "<", ">", "<=", ">="}, {"&&", "||"}
RAW = {"macro_invocation", "macro_definition", "const_item", "static_item", "attribute_item", "inner_attribute_item", "use_declaration", "type_item", "struct_item", "enum_item", "union_item", "const_block", "array_type", "line_comment", "block_comment", "type_arguments", "const_parameter"}

class Plants:
  def __init__(self, dead): self.n, self.all, self.dead = 0, [], dead
  def one(self, path, node, kind):
    """The number of a new fault, or none where the compiler refused it before."""
    self.n += 1
    row = dict(id=self.n, file=path, line=node.start_point[0] + 1, end=node.end_point[0] + 1, at=node.start_byte, kind=kind, text=node.text.decode()[:160])
    if (path, node.start_byte, kind) in self.dead: return 0
    self.all.append(row)
    return self.n

def plant(path, src, plants):
  import tree_sitter, tree_sitter_rust
  root = tree_sitter.Parser(tree_sitter.Language(tree_sitter_rust.language())).parse(src).root_node
  f = lambda n: f"crate::mutant::f({n})".encode()
  op = lambda node: node.type == "binary_expression" and node.child_by_field_name("operator").text.decode()
  has_let = lambda node: node.type in ("let_condition", "let_chain") or node.type in ("binary_expression", "parenthesized_expression") and any(map(has_let, node.children))
  def flips(node, text, tight=False):
    n = plants.one(path, node, "turned")
    return b"(" + f(n) + b" != (" + text + b"))" if n else text
  def leaves(node, text):
    n = plants.one(path, node, "left out")
    return b"if !" + f(n) + b" { " + text + b" }" if n else text
  def out(node, unit=False, told=False):
    """The text of a node with its faults. `unit`: it gives nothing, so an act there can be left out. `told`: who holds it turned it round already."""
    kind = node.type
    if kind in RAW: return node.text
    if kind == "function_item" and any(one.type == "function_modifiers" and b"const" in one.text for one in node.children): return node.text
    def inside(which=lambda child, name: {}, node=node):
      text, pos, skip = b"", node.start_byte, False
      for at, child in enumerate(node.children):
        text += src[pos:child.start_byte]
        if child.type == "attribute_item" and re.search(rb"cfg\((all\()?test|#\[test\]", child.text): skip = True
        elif skip and child.type not in ("attribute_item", "line_comment"): text, pos, skip = text + child.text, child.end_byte, False; continue
        text += out(child, **which(child, node.field_name_for_child(at)))
        pos = child.end_byte
      return text + src[pos:node.end_byte]
    if kind == "function_item":
      gives = node.child_by_field_name("return_type")
      return inside(lambda child, name: dict(unit=gives is None, told="bool" if gives is not None and gives.text == b"bool" else False) if name == "body" else {})
    if kind == "block":
      last = next((one for one in reversed(node.named_children) if one.type not in ("line_comment", "block_comment")), None)
      def which(child, name):
        if child != last or child.type.endswith("_statement") or child.type.endswith("_item") or child.type == "let_declaration": return {}
        return dict(unit=unit, told=told)
      return inside(which)
    if kind == "expression_statement":
      child = node.named_children[0] if node.named_children else None
      if child is None: return node.text
      text = src[node.start_byte:child.start_byte] + out(child, unit=child.type in ("if_expression", "match_expression", "block") and not node.text.endswith(b";"), told=True) + src[child.end_byte:node.end_byte]
      return leaves(node, text) if child.type in ("call_expression", "assignment_expression", "compound_assignment_expr", "try_expression") else text
    if kind in ("if_expression", "while_expression"):
      def which(child, name):
        if name == "condition": return dict(told="condition")
        if name in ("consequence", "alternative"): return dict(unit=unit or node.child_by_field_name("alternative") is None)
        return dict(unit=True) if name == "body" else {}
      return inside(which)
    if kind == "else_clause": return inside(lambda child, name: dict(unit=unit))
    if kind in ("for_expression", "loop_expression"): return inside(lambda child, name: dict(unit=name == "body"))
    if kind in ("match_expression", "match_block"): return inside(lambda child, name: dict(unit=unit) if child.type in ("match_block", "match_arm") else {})
    if kind == "match_arm": return inside(lambda child, name: dict(unit=unit) if name == "value" else {})
    if kind == "match_pattern":
      guard = node.child_by_field_name("condition")
      return src[node.start_byte:guard.start_byte] + out(guard, told="condition") + src[guard.end_byte:node.end_byte] if guard is not None else node.text
    if kind in ("let_condition",) :
      value = node.child_by_field_name("value")
      return src[node.start_byte:value.start_byte] + out(value) + src[value.end_byte:node.end_byte]
    if kind == "let_chain": return inside(lambda child, name: dict(told="condition") if child.is_named else {})
    if kind == "let_declaration":
      return inside(lambda child, name: {} if name != "pattern" else {})
    if kind == "closure_expression":
      call = node.parent.parent if node.parent is not None and node.parent.type == "arguments" else None
      name = call.child_by_field_name("function").child_by_field_name("field") if call is not None and call.type == "call_expression" and call.child_by_field_name("function").type == "field_expression" else None
      name = name.text.decode() if name is not None else ""
      return inside(lambda child, field: dict(told="bool" if name in BOOLS else False, unit=name == "for_each") if field == "body" else {})
    if kind == "binary_expression" and op(node) in LOGIC:
      if has_let(node): return inside(lambda child, name: dict(told="condition") if child.is_named else {})
      return inside(lambda child, name: dict(told="condition") if name in ("left", "right") else {})
    if kind == "binary_expression" and op(node) in COMPARES: return flips(node, inside())
    if kind == "parenthesized_expression": return inside(lambda child, name: dict(told=told) if child.is_named else {})
    text = inside()
    if told in ("condition", "bool") and kind in ("call_expression", "unary_expression", "identifier", "field_expression", "macro_invocation", "try_expression"): return flips(node, text)
    if unit and kind in ("call_expression", "assignment_expression", "compound_assignment_expr", "try_expression"): return leaves(node, text)
    return text
  return out(root)

def make():
  tree = pathlib.Path(words[1]).resolve()
  crates = [one for one in ("furb-machine", "furb-log", "furb-agent", "furb-protocol", "furb-daemon", "furb")]
  files = [path for crate in crates for path in sorted((tree / "crates" / crate / "src").rglob("*.rs")) if "tests" not in path.parts and path.name not in ("mutant.rs", "tests.rs")]
  clean = {path: subprocess.run(["git", "-C", tree, "show", f"HEAD:{path.relative_to(tree)}"], capture_output=True, check=True).stdout for path in files}
  dead, kept = set(), tree.parent / "mutants.json"
  for turn in range(40):
    plants = Plants(dead)
    for path in files:
      text = plant(str(path.relative_to(tree)), clean[path], plants)
      if path.name in ("lib.rs", "main.rs") and path.parent.name == "src":
        rows = text.split(b"\n")
        first = next(n for n, row in enumerate(rows) if row.strip() and not row.startswith((b"//", b"#![")))
        rows[first] = b"mod mutant; " + rows[first]
        text = b"#![allow(warnings, clippy::all, clippy::pedantic)] " + b"\n".join(rows)
        (path.parent / "mutant.rs").write_text(SWITCH)
      path.write_bytes(text)
    faults, bare = [], {f"{kind}_x86_64_unknown_linux_gnu": "/usr/bin/true" for kind in ("CC", "CXX", "AR")}
    for more in ([], ["--target", "x86_64-unknown-linux-gnu"]):
      got = ran("cargo", "check", "-q", "-p", "furb", "--message-format=json", *more, cwd=tree, env=os.environ | bare | {"CARGO_BUILD_WARNINGS": "warn"})
      faults += [row["message"] for row in map(json.loads, filter(None, got.stdout.split("\n"))) if row.get("reason") == "compiler-message" and row["message"]["level"] == "error"]
      if got.returncode and not faults: break
    print(f"turn {turn}: {len(plants.all)} faults planted, {len(faults)} refused by the compiler", flush=True)
    if not faults and got.returncode: sys.exit(got.stderr[-2000:] or got.stdout[-2000:])
    if not faults: break
    was = len(dead)
    for fault in faults:
      for span in fault["spans"]:
        if not span["is_primary"]: continue
        near = [row for row in plants.all if row["file"].endswith(span["file_name"].removeprefix(str(tree) + "/")) and row["line"] <= span["line_end"] and row["end"] >= span["line_start"]]
        same = [row for row in near if row["line"] == span["line_start"]] or sorted(near, key=lambda row: row["end"] - row["line"])[:1]
        dead |= {(row["file"], row["at"], row["kind"]) for row in same}
    if len(dead) == was:  # a move that no longer always happens ends a borrow no more
      for fault in faults:
        rows = [span for span in fault["spans"]]
        dead |= {(row["file"], row["at"], row["kind"]) for row in plants.all for span in rows if row["file"].endswith(span["file_name"]) and row["kind"] == "left out" and min(one["line_start"] for one in rows) <= row["line"] <= max(one["line_end"] for one in rows)}
    if len(dead) == was: sys.exit("The compiler refuses what no fault explains: " + "\n".join(one["rendered"] or one["message"] for one in faults[:4])[:3000])
  kept.write_text(json.dumps(plants.all))
  print(f"{len(plants.all)} faults, {len(dead)} left out, in {kept}:", dict(collections.Counter(row["file"].split("/")[1] for row in plants.all)), dict(collections.Counter(row["kind"] for row in plants.all)))

def there():
  sys.path.insert(0, str(ROOT / "check"))
  share, wide = map(int, word("share", "").split("/"))
  how = words[0]
  sys.argv = ["x"]
  import play
  temp, built = pathlib.Path(os.environ["RUNNER_TEMP"]), (ROOT / "target/debug/furb").read_bytes()
  still = temp / "still"
  shutil.copytree(ROOT, still, symlinks=True, ignore=lambda where, names: {"target", ".git", "interpreter", "took"} & {*names} if pathlib.Path(where) == ROOT else set())
  (still / ".git").write_text(f"gitdir: {ROOT}/.git"), (still / "interpreter").symlink_to(pathlib.Path.home() / ".cache/furb/interpreter")
  waits = 'min(seconds, 5) if FURB.parent.name == "deaf" else seconds'
  text = (still / "check/play.py").read_text(); assert waits in text
  (still / "check/play.py").write_text(text.replace(waits, 'min(seconds, float(os.environ.get("QUICK") or 999))'))
  if how == "chaos":  # a plan is the rows of chaos_many.py
    (temp / "mine.json").write_text(json.dumps(json.loads((temp / "plan.json").read_text())[share - 1::wide]))
    furbs = [f"{still}:{ROOT}/target/debug/furb"]
    if ",now" in (temp / "plan.json").read_text():  # from this build to one with a newer engine, and to a third: what breaks then is no fault of the release
      for name in ("newer", "newest"):
        at = shutil.copytree(still, temp / name, symlinks=True); shutil.copy(ROOT / "target/debug/furb", at / "furb"); furbs.append(f"{at}:{at}/furb")
        with open(at / "crates/furb-agent/text/engine.min.py", "a") as file: file.write(f"\ndef {name}(): return 1\n")
    elif re.search("update|release", (temp / "plan.json").read_text()):  # the release that people have comes first
      (temp / "release").mkdir()
      subprocess.run(["bash", "-o", "pipefail", "-c", 'curl -fsSL "https://github.com/uael/furb/releases/latest/download/furb-$(uname -m)-unknown-linux-musl.tar.gz" | tar xz -C "$0"', str(temp / "release")], check=True)
      at = next(one.parent for one in sorted((temp / "release").rglob("furb")) if one.is_file())
      furbs.insert(0, f"{at}:{at}/furb")
    return subprocess.run([sys.executable, "-B", str(temp / "chaos_many.py"), ",".join(furbs), str(temp / "ends.jsonl"), str(word("side", 3)), str(temp / "mine.json")])
  pathlib.Path("/tmp/reach").mkdir(exist_ok=True)
  if built.count(MARK + b"0" * 10) < 1: sys.exit("no switch stands in the program")
  @contextlib.contextmanager
  def program(select):
    at = temp / f"p/{select[:10].decode()}-{threading.get_ident()}"
    at.mkdir(parents=True)
    (at / "furb").write_bytes(built.replace(MARK + b"0" * len(select), MARK + select)), (at / "furb").chmod(0o755)
    try: yield at / "furb"
    finally: shutil.rmtree(at)
  cages = itertools.count()
  def red(name, furb, most, quick=""):  # in a cage of its own: what 460 faulty daemons left behind took all 8,000 places, and the other 818 faults were judged by nobody
    own = f"/sys/fs/cgroup/cage/play{next(cages)}"
    ran("sudo", "mkdir", own)
    ends = lambda: ran("sudo", "bash", "-c", f"echo 1 > {own}/cgroup.kill; for n in 1 2 3 4 5 6 7 8 9; do rmdir {own} && break; sleep 0.2; done")
    # With processes of its own too, as three runs of GitHub ended in silence: a fault that signals what it finds reaches the runner else.
    apart = f"""echo $$ | sudo tee {own}/cgroup.procs > /dev/null; exec sudo -E env "PATH=$PATH" "HOME=$HOME" unshare --pid --fork --mount-proc --kill-child setpriv --reuid={os.getuid()} --regid={os.getgid()} --init-groups bash -c '"$@"; exit $?' play "$@" """
    play = subprocess.Popen(["bash", "-c", apart, "play", sys.executable, "-B", still / "check/play.py", name], cwd=still, env=os.environ | {"STILL": str(still), "FURB_PLAYED": str(furb), "PYTHONDONTWRITEBYTECODE": "1", "QUICK": quick}, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace")
    try: out, err = play.communicate(timeout=most)
    except subprocess.TimeoutExpired: return "it takes too long"
    finally: ends(), play.communicate()
    return play.returncode and (next((row for row in out.split("\n") if row[:4] == "RED "), "") or err[-200:] or "RED")
  told = []
  def says(row): told.append("@@" + json.dumps(row)); print(told[-1], flush=True)
  def keeps():  # a machine that a fault starved took the rows of 47 minutes with it, so they go out as they come
    while time.sleep(150) is None:
      sha = subprocess.run(["git", "hash-object", "-w", "--stdin"], input="\n".join(told), capture_output=True, text=True, cwd=ROOT).stdout.strip()
      ran("git", "push", "-qf", "origin", f"{sha}:refs/claims/rows-{os.environ['GITHUB_RUN_ID']}", cwd=ROOT)
  threading.Thread(target=keeps, daemon=True).start()
  runs = {}
  def guard():  # a fault that fills the disk ends the machine, and all rows with it
    while "GITHUB_RUN_ID" in os.environ:  # on a Mac it would end the furb of a person
      time.sleep(2)
      if shutil.disk_usage("/tmp").free < 4e9:
        says(dict(fault="the disk was full", ids=sorted(runs)))
        subprocess.run(["bash", "-c", "pkill -9 -x furb; rm -rf /tmp/fd*"])
  threading.Thread(target=guard, daemon=True).start()
  def reaches(n, name):
    with program(b"R%09d" % n) as furb:
      began = time.time(); why = red(name, furb, 400); took = round(time.time() - began, 1)
    file, bits = pathlib.Path(f"/tmp/reach/{n:09d}"), bytearray(4096)
    for row in file.read_text().split() if file.exists() else (): bits[int(row) // 8] |= 1 << int(row) % 8
    says(dict(story=name, took=took, red=why or "", bits=base64.b64encode(zlib.compress(bytes(bits), 9)).decode()))
  def judged(row):
    runs[row["id"]] = True
    try: judges(row)
    finally: del runs[row["id"]]
  def judges(row):
    began, tried = time.time(), []
    with program(b"%010d" % row["id"]) as furb:
      for name in row["stories"]:
        most = 3 * plan["took"].get(name, 60) + 40
        first = red(name, furb, most); tried.append(name)
        if first and (again := red(name, furb, most)):
          return says(dict(id=row["id"], seen=name, at=first[:200], again=again[:80], tried=len(tried), took=round(time.time() - began)))
    says(dict(id=row["id"], seen="", tried=tried, took=round(time.time() - began)))
  seen = {}
  def swept(job):  # one story with the faults that nobody saw yet and that it reaches, many at once: a red group is halved until one alone is left, and green ones let the next grow
    name, ids = job
    quick, long = "5", 2 * plan["took"].get(name, 60) + 15
    with program(b"G" + bytes(312).hex().encode()) as furb:
      if red(name, furb, long, quick):
        quick, long = "", 3 * plan["took"].get(name, 60) + 40
        if why := red(name, furb, long): return says(dict(story=name, red=str(why)[:200]))  # with no fault: it proves nothing
    left, size = [], 8  # each group, whether it is red for sure, as the second half of a red one whose first is green, and whether it is such a first
    while left or ids:
      if not left: left, ids = [(ids[:size], False, False)], ids[size:]
      group, known, half = left.pop()
      if len(some := [one for one in group if one not in seen]) < len(group): group, known, half = some, False, False
      if not group: continue
      bits = bytearray(312)
      for one in group: bits[one // 8] |= 1 << one % 8
      with program(b"G" + bits.hex().encode()) as furb:
        first = "" if known and len(group) > 1 else red(name, furb, long, quick)
        if not first and not known:
          says(dict(story=name, green=group)); size = min(64, 2 * size)
          if half: left[-1] = (left[-1][0], True, False)
        elif len(group) > 1: left += [(group[len(group) // 2:], False, False), (group[:len(group) // 2], False, True)]; size = max(1, size // 2)
        elif first and (again := red(name, furb, long, quick)): seen[group[0]] = name; says(dict(id=group[0], seen=name, at=first[:200], again=again[:80], tried=1, took=0))
        else: says(dict(story=name, by_chance=group, at=str(first)[:200]))
  if how == "crash":  # each story says the places that furb passes, then furb dies right behind each pair of them, in the quickest stories that have it
    plan, dies, lists = json.loads((temp / "plan.json").read_text()), pathlib.Path("/tmp/dies"), {}
    dies.mkdir(exist_ok=True)
    def lays(n, name):
      with program((b"t" if plan.get("keep") else b"T") + b"%09d" % n) as furb: began = time.time(); why = red(name, furb, 200); took = round(time.time() - began, 1)
      rows = (dies / f"{n:09d}").read_text().split("\n")[:-1] if (dies / f"{n:09d}").exists() else []
      pairs = [*dict.fromkeys(tuple(map(int, row.split())) for row in rows if len(row) == 9)]
      if not why: lists[name] = (took, pairs)
      says(dict(story=name, took=took, red=why or "", rows=len(rows), pairs=pairs))
    def falls(n, name, pair):
      def once(n):
        with program((b"d" if plan.get("keep") else b"D") + b"%09d%04d%04d" % (n, *pair)) as furb: why = red(name, furb, 200 + 3 * lists[name][0])
        return why or "", (dies / f"{n:09d}").exists()
      why, died = once(n)
      row = dict(story=name, pair=pair, died=died, red=why)
      if why and died: row["again"], _ = once(n + 500_000)
      says(row)
    side = int(word("side", 6))
    if "jobs" in plan:  # single ones, as after a repair: [story, [q, p]]
      lists.update({name: (60, []) for name, _ in plan["jobs"]}); jobs = plan["jobs"]
    else:
      with concurrent.futures.ThreadPoolExecutor(side) as pool: [*pool.map(lambda one: lays(*one), enumerate(plan["stories"], 1))]
      has = collections.defaultdict(list)
      for name, (took, pairs) in sorted(lists.items(), key=lambda one: one[1][0]):
        for pair in pairs: has[pair].append(name)
      jobs = [(name, pair) for turn in range(plan.get("each", 2)) for pair, names in has.items() for name in names[turn:turn + 1]]
      says(dict(jobs=len(jobs), pairs_met=len(has)))
    def runs_(one):
      try: falls(*one)
      except Exception as why: says(dict(fault=repr(why)))
    with concurrent.futures.ThreadPoolExecutor(side) as pool: [*pool.map(runs_, [(n, *one) for n, one in enumerate(jobs, 1000)])]
    return
  if how == "sweep":
    plan = json.loads((temp / "plan.json").read_text()); those, does = plan["rows"][share - 1::wide], swept
    with program(b"0" * 10) as furb:
      if why := red("work-day.thin", furb, 100): sys.exit(f"the cage lets no play be green: {why}")
  elif how == "reach": those, does = [(n, one.name) for n, one in enumerate(play.stories(), 1) if one.steps and one.way in ("window", "real", "wire")][share - 1::wide], lambda one: reaches(*one)
  else:
    plan = json.loads((temp / "plan.json").read_text())
    those, does = plan["rows"][share - 1::wide], judged
  with concurrent.futures.ThreadPoolExecutor(int(word("side", 6))) as pool:
    for done in [pool.submit(does, one) for one in those]:
      try: done.result()
      except Exception as why: says(dict(fault=repr(why)))

def here():
  if word("wide", ""): sys.exit("One machine plays it, since all here share 20 and nobody waits for this search: leave --wide out")
  how, plan, to = words[0], word("plan", ""), word("to", "")
  if not plan: plan = tempfile.mkstemp()[1]; pathlib.Path(plan).write_text("{}")
  blobs = [f"100644 blob {ran('git', 'hash-object', '-w', one).stdout.strip()}\t{name}" for one, name in sorted(((__file__, "mutate.py"), (plan, "plan.json"), *((str(pathlib.Path(__file__).with_name(one)), one) for one in ("bt.py", "chaos.py", "chaos_many.py", "chaos_model.py"))), key=lambda one: one[1])]
  tree = subprocess.run(["git", "mktree"], input="\n".join(blobs) + "\n", capture_output=True, text=True, check=True).stdout.strip()
  sha, ref = ran("git", "commit-tree", tree, "-m", "Planted faults, for a try").stdout.strip(), f"refs/claims/plants-{os.getpid()}"
  if (sent := ran("git", "push", "-q", "origin", f"{sha}:{ref}")).returncode: sys.exit(sent.stderr)
  print("It says nothing before its run at GitHub ends: `gh run list` names it by this moment, and it may take two hours", file=sys.stderr, flush=True)
  import many
  lives = json.loads(pathlib.Path(plan).read_text()) if how == "chaos" else []
  quick = lives and len(lives) / int(word("side", 6)) * 3 < 28  # a life takes under 3 minutes, and a search of hours has two places of all
  # The step enters the cage by itself: a `sudo systemd-run` around it belongs to root, outlived the cancel of a run by minutes and kept all its machines.
  try: run, said = many.played(f"""git fetch -q origin {ref} && for one in plan.json mutate.py bt.py chaos.py chaos_many.py chaos_model.py; do git show "FETCH_HEAD:$one" > "$RUNNER_TEMP/$one"; done
uv run -q --with pyte python -B check/play.py work-day.thin 2>&1 | tail -5
cage=/sys/fs/cgroup/cage; sudo mkdir $cage; echo 12G | sudo tee $cage/memory.max; echo 0 | sudo tee $cage/memory.swap.max; echo 8000 | sudo tee $cage/pids.max; echo 360000 100000 | sudo tee $cage/cpu.max; echo $$ | sudo tee $cage/cgroup.procs
uv run -q --with pyte python -B "$RUNNER_TEMP/mutate.py" {how} --share=$SHARE/1 --side={word("side", 6)} 2>&1 || echo "RED mutate\"""", paths=["crates"] if ran("git", "status", "--porcelain", "crates").stdout else [], minutes=45 if quick else 350, builds=True)
  finally: ran("git", "push", "-q", "origin", "--delete", ref)
  held = f"refs/claims/rows-{run}"
  rows = many.told(said) or many.told({1: ran("git", "cat-file", "blob", "FETCH_HEAD").stdout.split("\n")} if not ran("git", "fetch", "-q", "origin", held).returncode else {})
  ran("git", "push", "-q", "origin", "--delete", held)
  with open(to, "a") as file: file.writelines(json.dumps(one) + "\n" for one in rows)
  print(f"run {run}: {len(rows)} rows, {sum(isinstance(one.get('fault'), str) for one in rows)} of them faults of this tool")

if __name__ == "__main__": make() if words[0] == "make" else there() if word("share", "") else here()
