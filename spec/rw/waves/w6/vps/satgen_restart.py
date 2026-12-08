#!/usr/bin/env python3
"""One-shot restart after the weekly limit reset (satgen-restart.timer, 2026-11-09 06:05 Tashkent).

Every agent the lead had running died at the limit, so each wave's running.json is stale: empty them all, then
tell the lead to resume. If the lead is already working, do nothing. Later nudges are satgen-wake.timer's job.
Log: journalctl --user -u satgen-restart"""
import glob, os, time
from satgen_wake import herdr, REPO

MSG = ("The weekly usage limit has reset. Every agent from before the limit died, and their running.json entries "
       "are cleared. Read spec/rw/waves/w6/RUNBOOK.md and do Every wake. Keep all 20 slots full and keep going "
       "without ever stopping to wait, until the weekly limit runs out again.")

leads = [a for a in herdr("agent", "list")["agents"] if a["agent"] == "claude" and a["cwd"].startswith(REPO)]
if not leads:
    raise SystemExit("NO LEAD RUNNING in ~/satbank: start it by hand (runbook, After a restart)")
pane, state = leads[0]["pane_id"], leads[0]["agent_status"]
if state == "blocked" and "limit" in str(herdr("pane", "read", pane, "--source", "visible")).lower():
    herdr("agent", "send-keys", pane, "esc")
    time.sleep(3)
    state = "idle"
if state not in ("idle", "done"):
    raise SystemExit(f"lead {pane} {state}: left alone")
for f in glob.glob(os.path.expanduser("~/scratch/w*/running.json")):
    with open(f, "w") as fh:
        fh.write("{}\n")
    print("emptied", f)
herdr("agent", "prompt", pane, MSG)
print(f"lead {pane} {state}: sent the restart prompt")
