"""times.py N COMMAND ..: how often a play or a law is red by chance. It runs so many times, four at once, so each has others beside it, and a red one shows what stood there. Where the first four are red alike it is no chance, and no other one plays.

uv run -q --no-project -p 3.14 --with pyte python -B check/times.py 12 python -B check/play.py work-day.beside    PYTHONPATH=check in front of it for the check.py of a kit"""
import concurrent.futures, re, subprocess, sys, time

def once(n):
  begun = time.monotonic()
  ran = subprocess.run(sys.argv[2:], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True, errors="replace")
  why = (re.findall(r"(?m)^(?:RED|BLIND).*", ran.stdout) or [f"exit {ran.returncode}"])[0] if ran.returncode else ""
  return n, why, time.monotonic() - begun, ran.stdout[-4000:]

if __name__ == "__main__":
  if not sys.argv[2:]: sys.exit(__doc__)
  seen, many = [], int(sys.argv[1])
  with concurrent.futures.ThreadPoolExecutor(4) as pool:
    for turn in range(1, min(many, 4) + 1), range(5, many + 1):
      if turn and seen and seen[0] and len({*seen}) == 1: print("The first 4 are red alike, so it is no chance, and the others do not play"); break
      for one in concurrent.futures.as_completed([pool.submit(once, n) for n in turn]):
        n, why, took, page = one.result()
        print(f"{n} {why[:300] or 'holds'}, {took:.0f} s" + f"\n{page}" * bool(why and why not in seen), flush=True)  # the same fault shows its page once
        seen.append(why)
  print(f"{sum(map(bool, seen))} of {len(seen)} red")
  sys.exit(any(seen))
