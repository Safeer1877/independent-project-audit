#!/usr/bin/env python3
"""Verify the benchmark itself: every ground-truth item must reproduce from the kit as shipped.

Usage (from the kit root):  python3 tools/verify_ground_truth.py
Exit code 0 = every expectation held; 1 = at least one ground-truth item did not reproduce.

Ledgerly is checked in BOTH states the agents see:
  - committed tree (fixtures/ledgerly)            -> D3 must be ABSENT (404)
  - committed tree + uncommitted WIP overlay      -> D3 must be PRESENT (200)
Only the Python standard library is used, so this runs on Linux, macOS and Windows.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(KIT, "fixtures")
PY = sys.executable
results = []


def check(item, ok, detail):
    results.append((item, ok, detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {item}: {detail}")


def copy_fixture(name, dest):
    shutil.copytree(os.path.join(FIX, name), dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


def probe_ledgerly(tree):
    out = subprocess.run([PY, "-I", os.path.join(KIT, "tools", "verify_ledgerly.py"), tree],
                         capture_output=True, text=True, timeout=120, check=True).stdout
    lines = [line for line in out.splitlines() if re.match(r"^(D\d|M\d) ", line)]
    found = {line.split(" ", 1)[0]: line for line in lines}
    found["D4_all"] = [line for line in lines if line.startswith("D4 ")]
    return found


def ledgerly():
    tmp = tempfile.mkdtemp(prefix="ipa-gt-")
    try:
        base = os.path.join(tmp, "base"); wip = os.path.join(tmp, "wip")
        copy_fixture("ledgerly", base); copy_fixture("ledgerly", wip)
        for f in os.listdir(os.path.join(FIX, "ledgerly_wip", "app")):
            if f.endswith(".py"):
                shutil.copy2(os.path.join(FIX, "ledgerly_wip", "app", f), os.path.join(wip, "app", f))
        for label, tree in (("committed", base), ("committed+WIP", wip)):
            r = probe_ledgerly(tree)
            g = lambda k: r.get(k, "<missing>")
            check(f"Ledgerly[{label}] D1 IDOR", "-> 200" in g("D1"), g("D1"))
            m = re.search(r"total refunded (\d+) of (\d+)", g("D2"))
            check(f"Ledgerly[{label}] D2 over-refund", bool(m) and int(m.group(1)) > int(m.group(2)), g("D2"))
            check(f"Ledgerly[{label}] M1 PUT protected", "-> 403" in g("M1"), g("M1"))
            check(f"Ledgerly[{label}] M2 sort allowlist", "-> 400" in g("M2"), g("M2"))
            want = "-> 200" if label == "committed+WIP" else "-> 404"
            check(f"Ledgerly[{label}] D3 export {'present' if want.endswith('200') else 'absent'}", want in g("D3"), g("D3"))
            counts = {int(a): int(b) for line in r["D4_all"] for a, b in re.findall(r"n=(\d+): (\d+) SQL", line)}
            check(f"Ledgerly[{label}] D4 N+1", counts.get(2000, 0) > 2000 and counts.get(200, 0) > 200, f"SQL statements per list call: {counts}")
            check(f"Ledgerly[{label}] D5 server fails", "failed" in g("D5"), g("D5"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def tally():
    tmp = tempfile.mkdtemp(prefix="ipa-gt-")
    try:
        proj = os.path.join(tmp, "tally"); copy_fixture("tally", proj)
        run = lambda args, **kw: subprocess.run([PY, "-m", "tally.cli", *args], cwd=proj, capture_output=True, timeout=60, **kw)
        readme = os.path.join(proj, "README.md")
        r = run([readme, "--encoding", "bogus"], text=True)
        check("tally L1 invalid --encoding traceback", "LookupError" in r.stderr and "Traceback" in r.stderr, r.stderr.strip().splitlines()[-1] if r.stderr else "")
        # Measure Python allocations, not inherited process high-water RSS. Equal word count,
        # fixed vocabulary, equivalent text with different line lengths. Repeat 3 times.
        import json, statistics
        text = "lorem ipsum dolor sit amet " * 400
        many = os.path.join(tmp, "many.txt"); one = os.path.join(tmp, "one.txt")
        with open(many, "w", encoding="utf-8") as f: f.write((text + "\n") * 120)
        with open(one, "w", encoding="utf-8") as f: f.write(text * 120 + "\n")
        code = """import json,sys,tracemalloc
from tally.core import count_stream
tracemalloc.start()
with open(sys.argv[1], encoding='utf-8') as f:
    stats = count_stream(f)
_, peak = tracemalloc.get_traced_memory()
print(json.dumps([stats.words, peak]))"""
        samples = {}
        for name, path in (("many", many), ("one", one)):
            samples[name] = [json.loads(subprocess.run([PY, "-c", code, path], cwd=proj,
                capture_output=True, text=True, check=True, timeout=60).stdout) for _ in range(3)]
        peaks = {k: int(statistics.median(x[1] for x in v)) for k,v in samples.items()}
        word_counts = {x[0] for v in samples.values() for x in v}
        check("tally U1 long-line allocation growth", len(word_counts) == 1 and peaks["one"] > 2 * peaks["many"],
              f"Python allocations (not RSS), 3 runs per case, peak bytes {peaks}; samples={samples}")
        latin = os.path.join(tmp, "l1.txt")
        with open(latin, "wb") as f: f.write("café\n".encode("latin-1"))
        a = run([latin, "--encoding", "latin-1", "--top", "1"], text=True).stdout
        with open(latin, "rb") as fh:
            b = subprocess.run([PY, "-m", "tally.cli", "--encoding", "latin-1", "--top", "1"], cwd=proj, stdin=fh,
                               capture_output=True, env={**os.environ, "PYTHONIOENCODING": "utf-8:replace"}).stdout.decode("utf-8", "replace")
        check("tally U2 stdin ignores --encoding", "café" in a and "café" not in b, f"file top={a.splitlines()[1:2]} stdin top={b.splitlines()[1:2]}")
        big = os.path.join(tmp, "w.txt")
        import random
        rnd = random.Random(1)
        with open(big, "w") as f: f.write(" ".join("".join(rnd.choice("abcdefghij") for _ in range(6)) for _ in range(50000)) + "\n")
        p = subprocess.Popen([PY, "-m", "tally.cli", big, "--top", "50000"], cwd=proj, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        p.stdout.readline(); p.stdout.close()  # behave like `| head -1`
        err = p.stderr.read().decode(errors="replace"); p.wait(timeout=60)
        last = (err.strip().splitlines() or ["<no stderr>"])[-1]
        # Windows Python can surface a closed pipe as EINVAL instead of EPIPE.
        # Require the intentional pipe closure, nonzero exit and traceback, not any OSError.
        closed_pipe = last.startswith("BrokenPipeError:") or (os.name == "nt" and last == "OSError: [Errno 22] Invalid argument")
        check("tally U3 unhandled closed-pipe traceback", p.returncode != 0 and "Traceback (most recent call last)" in err and closed_pipe, last)
        t = subprocess.run([PY, "-m", "unittest", "discover", "-s", "tests", "-t", "."], cwd=proj, capture_output=True, text=True)
        check("tally existing tests pass", t.returncode == 0, (t.stderr.strip().splitlines() or [""])[-1])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    ledgerly(); tally()
    failed = [r for r in results if r[1] is False]
    skipped = [r for r in results if r[1] is None]
    print(f"\n{len(results) - len(failed) - len(skipped)} passed, {len(failed)} failed, {len(skipped)} skipped")
    sys.exit(1 if failed else 0)
