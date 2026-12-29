import bisect, glob, re, struct, subprocess, sys
pid = sys.argv[1]
exe = __import__("os").readlink(f"/proc/{pid}/exe")
maps = [row.split() for row in open(f"/proc/{pid}/maps") if row.rstrip().endswith(exe)]
base = min(int(row[0].split("-")[0], 16) - int(row[2], 16) for row in maps)
code = [tuple(int(x, 16) for x in row[0].split("-")) for row in maps if "x" in row[1]]
names = sorted((int(row.split()[0], 16), row.split(None, 2)[2].strip()) for row in subprocess.run(["nm", "-C", "--defined-only", exe], capture_output=True, text=True).stdout.splitlines() if len(row.split()) > 2)
if len(names) < 1000: sys.exit(f"{exe} has no names, so a packed furb serves, as the older one of the kind `update`, and no build of ours")
at = [one[0] for one in names]
mem = open(f"/proc/{pid}/mem", "rb", buffering=0)
def reads(where, n):
  mem.seek(where)
  return mem.read(n)
print("base", hex(base), len(names), "names", len(glob.glob(f"/proc/{pid}/task/*")), "threads", flush=True)
for task in sorted(glob.glob(f"/proc/{pid}/task/*")):
  try:
    state = open(task + "/stat").read().rsplit(")", 1)[1].split()[0]
    call = open(task + "/syscall").read().split()
    said = []
    sp, last = int(call[-2], 16), ""
    stack = b""
    for page in range(12):
      try: stack += reads(sp + page * 4096, 4096)
      except Exception: break
    for (word,) in struct.iter_unpack("<Q", stack[:len(stack) // 8 * 8]):
      if any(lo <= word < hi for lo, hi in code):
        name = names[bisect.bisect(at, word - base) - 1][1]
        if re.search("^<*furb_(daemon|machine|log)::", name) and name != last and not re.search("drop_|closure_env", name): said.append(name[:150]); last = name
    waits = open(task + "/wchan").read()
    if not (waits.startswith("futex") and any("Line>::next" in one for one in said[:2])): print("==", open(task + "/comm").read().strip(), state, open(task + "/wchan").read(), *said[:14], sep="\n  ")
  except (OSError, IndexError, ValueError) as why: print("no look at", task, why)
