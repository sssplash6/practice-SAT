#!/usr/bin/env python3
"""Progress toward the 15,000 target (run from anywhere as satgen).
total     = 11,221 live (laptop promotion 2026-11-11, incl. the first 10 w12 batches = 221 items)
            + items in every STAGED batch of w12-w15, minus those 221
projected = total + items in written but unstaged batch files + planned items of batches whose writer is running
The run stops launching writers while projected >= TARGET and is complete when total >= TARGET."""
import glob, json, os, re
TARGET, LIVE, W12_LIVE = 15020, 11221, 221  # 15,020: about 0.1% of items fail at promotion, so 15,000 stay live
R = os.path.expanduser("~/satbank/spec/rw/waves"); S = os.path.expanduser("~/scratch")


def items(f):
    try:
        return len(json.load(open(f)).get("items", []))
    except Exception:
        return 0


total, unstaged, inflight = LIVE - W12_LIVE, 0, 0
for w in ("w12", "w13", "w14", "w15"):
    d = f"{R}/{w}"
    if not os.path.isdir(d):
        continue
    st = {l.strip() for l in open(f"{d}/STAGED.txt") if re.match(r"^[a-z_]+_b\d+$", l.strip())} if os.path.exists(f"{d}/STAGED.txt") else set()
    plan = json.load(open(f"{d}/plan.json")) if os.path.exists(f"{d}/plan.json") else {}
    running = json.load(open(f"{S}/{w}/running.json")) if os.path.exists(f"{S}/{w}/running.json") else {}
    writing = {k.split(":")[0] for k in running if k.endswith(":writer")}
    for f in glob.glob(f"{d}/*_b*.json"):
        b = os.path.basename(f)[:-5]
        if b in st:
            total += items(f)
        elif b not in writing:
            unstaged += items(f)
    for b in writing:
        skill, n = re.match(r"(.+)_(b\d+)$", b).groups()
        inflight += sum(c["count"] for c in plan.get(skill, {}).get(n, []))
proj = total + unstaged + inflight
print(f"total {total} | projected {proj} (unstaged {unstaged}, running writers {inflight}) | target {TARGET}")
print("COMPLETE" if total >= TARGET else "STOP WRITERS" if proj >= TARGET else "CONTINUE")
