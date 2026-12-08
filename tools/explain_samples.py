"""Explain (beta): make the review gallery's samples, one per math question type (seed 1), into the explains cache.

    set -a; source ~/.config/satbank-openrouter.env; set +a
    PYTHONPATH=. python3 tools/explain_samples.py [--redo] [--only TEMPLATE ...]

Skips types already made unless --redo. The gallery is /admin/explain/.
"""
import argparse
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from fastapi import HTTPException

from server import api_explain as ex, db

ap = argparse.ArgumentParser()
ap.add_argument("--redo", action="store_true")
ap.add_argument("--only", nargs="*")
a = ap.parse_args()
db.init()
ex.init()
todo = [t for ts in ex.types().values() for t in ts if not a.only or t in a.only]
if not a.redo:
    have = {r["template"] for r in db.rows("SELECT template FROM explains WHERE seed=1")}
    todo = [t for t in todo if t not in have]
elif todo:
    db.run(f"DELETE FROM explains WHERE seed=1 AND template IN ({','.join('?' * len(todo))})", *todo)


def one(t):
    try:
        ex.get(t, 1)
        return t, None
    except HTTPException as e:
        return t, e.detail


t0, failed = time.time(), []
with ThreadPoolExecutor(8) as pool:
    for n, (t, err) in enumerate(pool.map(one, todo), 1):
        if err:
            failed.append((t, err))
        if n % 25 == 0 or n == len(todo):
            print(f"{n}/{len(todo)} in {time.time() - t0:.0f}s, {len(failed)} failed", flush=True)
cost = db.one("SELECT SUM(cost) AS c, AVG(ms) AS ms FROM explains WHERE seed=1")
print(f"cost so far ${cost['c'] or 0:.3f}, average {cost['ms'] or 0:.0f} ms")
for t, err in failed:
    print("FAILED", t, err)
sys.exit(1 if failed else 0)
