"""chaos_many.py [ROOT:PROGRAM,]ROOT:PROGRAM TO SIDE ROWS.json: plays lives of chaos.py side by side. A row is [seed, kinds, fault, sessions, words], where fault is the number of a planted one of mutate.py,
a list of them for many at once, -1 for the lines that this life reaches (`bits`, as in reach.jsonl), or 0 for none. Each end is one line of TO: which laws broke, or that it had no end in 900 s: at GitHub nine of ten took up to 366 s, and 17 of 300 met an end of 420 near their last words. The home of a life that went wrong stays in /tmp/fn-chaosSEED only where no fault was planted."""
import base64, concurrent.futures, zlib, json, os, pathlib, re, shutil, signal, subprocess, sys, tempfile, threading, time
here, quiet = pathlib.Path(__file__).resolve().parent, dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
*older, newest = sys.argv[1].split(",")  # from an older one the kind `update` goes on to the last, and `,release` behind other kinds plays that one alone. `,now` says that the older ones are builds of now, by mutate.py
(root, program), to, side, rows = newest.split(":"), sys.argv[2], int(sys.argv[3]), json.load(open(sys.argv[4]))
assert len({row[0] for row in rows}) == len(rows), "two lives of one seed share a folder"
text, lock = pathlib.Path(program).read_bytes(), threading.Lock()
def plays(row):
  seed, kinds, fault, sessions, words = row
  home, began = pathlib.Path(f"/tmp/fn-chaos{seed}/h"), time.time()
  with tempfile.TemporaryDirectory(prefix="chaos") as folder:
    furb, log = pathlib.Path(folder) / "furb", pathlib.Path(folder) / "log"
    select = b"R%09d" % seed if fault == -1 else b"%010d" % (fault if isinstance(fault, int) else 0)
    if isinstance(fault, list): select = b"G" + (sum(1 << one % 8 << one // 8 * 8 for one in fault)).to_bytes(312, "little").hex().encode()
    furb.write_bytes(re.sub(rb"MUTANT-SELECT:\w{%d}" % len(select), b"MUTANT-SELECT:" + select, text) if fault else text); furb.chmod(0o755)
    if fault and sys.platform == "darwin": subprocess.run(["codesign", "-s", "-", "-f", str(furb)], **quiet)
    with open(log, "w") as out: life = subprocess.Popen([sys.executable, "-B", str(here / "chaos.py"), *map(str, (seed, sessions, words)), kinds.replace(",release", "").replace(",now", ""), *(older if re.search("update|release", kinds) else []), *([] if "release" in kinds else [f"{root}:{furb}"])], env=os.environ | {"SCRIPTED": root}, stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
    try: code = life.wait(900)
    except subprocess.TimeoutExpired:
      code = "no end"
      life.send_signal(signal.SIGUSR1)  # it says what stands there
      try: life.wait(60)
      except subprocess.TimeoutExpired: pass
    try: os.killpg(life.pid, signal.SIGKILL)
    except OSError: pass
    said = log.read_text(errors="replace")
  ends = [json.loads(one[2:]) for one in said.split("\n") if one.startswith("@@{")]
  try:
    pid = int.from_bytes((home / "lock").read_bytes()[:4], "little")
    if pid > 1 and " serve" in subprocess.run(["ps", "-o", "command=", "-p", str(pid)], stdout=subprocess.PIPE, text=True).stdout: os.kill(pid, signal.SIGKILL)
  except OSError: pass
  if fault or code == 0:
    if os.path.ismount(home): subprocess.run(["hdiutil", "detach", "-force", str(home)] if sys.platform == "darwin" else ["sudo", "umount", "-l", str(home)], **quiet)
    shutil.rmtree(home.parent, ignore_errors=True)
  last = ends[-1] if ends and "bad" in ends[-1] else {}
  broken = sorted({law for one in ends for law in one.get("broken", [])})
  end = dict(seed=seed, kinds=kinds, fault=fault, red=code != 0, code=code, broken=broken, took=round(time.time() - began), count=last.get("count"), faults=(last.get("faults") or [])[:2], tail="" if last else said[-500:])
  if late := [one for one in ends if one.get("late")]: end["late"] = late[0]
  if code and not fault: end["ends"] = [one for one in ends if one.get("broken")][:3]
  if fault == -1:
    file, bits = pathlib.Path(f"/tmp/reach/{seed:09d}"), bytearray(4096)
    for row in file.read_text().split() if file.exists() else (): bits[int(row) // 8] |= 1 << int(row) % 8
    end["bits"] = base64.b64encode(zlib.compress(bytes(bits), 9)).decode()
  with lock, open(to, "a") as out: out.write(json.dumps(end) + "\n"); print("@@" + json.dumps(end), flush=True)
pathlib.Path("/tmp/reach").mkdir(exist_ok=True)
with concurrent.futures.ThreadPoolExecutor(side) as pool: [*pool.map(plays, rows)]
