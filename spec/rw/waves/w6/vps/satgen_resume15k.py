#!/usr/bin/env python3
"""One-shot (satgen-resume15k.timer, 2026-11-16 07:00 Tashkent): lift the hold and finish the run at 15,000.
Starts satgen-wake.timer, starts a lead in pane w1:p5 if none is running, and sends it the resume prompt.
Log: journalctl --user -u satgen-resume15k"""
import subprocess, time
from satgen_wake import H, herdr, REPO

MSG = ("USER (scheduled 07:00): the HOLD is lifted. New final goal: reach 15,000 questions, then stop. Read "
       "spec/rw/waves/w6/RUNBOOK.md (Target paragraph updated 2026-11-16): this box now owns w15 too (the laptop stopped; "
       "its solve sets are in ~/scratch/w15; its 18 staged w15 batches stay as they are). Progress check: run "
       "`python3 spec/rw/waves/w6/vps/count15k.py` on every wake. Launch the stages in ~/scratch/held.txt first, then the "
       "held w15 steps (reviewed batches need prep only if ~/scratch/w15/<batch>/safety is missing), reviewers and "
       "solvers before writers. Launch a writer only while count15k says CONTINUE. When it says COMPLETE: launch nothing, "
       "let running agents finish, write a RUN COMPLETE log line and run `systemctl --user stop satgen-wake.timer`. "
       "Models stay Opus 5.5 at effort high (gates Haiku). Keep all 20 slots full until then.")

subprocess.run(["systemctl", "--user", "start", "satgen-wake.timer"], check=True)
if subprocess.run([H, "status", "server"], capture_output=True).returncode:
    print("herdr server down: starting it")
    subprocess.run(["systemctl", "--user", "start", "herdr-server"], check=True)
    time.sleep(5)
leads = [a for a in herdr("agent", "list")["agents"] if a["agent"] == "claude" and a["cwd"].startswith(REPO)]
if not leads:
    herdr("pane", "send-text", "w1:p5", "cd ~/satbank && claude --permission-mode auto --model claude-opus-5-5 --effort high")
    herdr("pane", "send-keys", "w1:p5", "enter")
    for _ in range(30):
        time.sleep(5)
        leads = [a for a in herdr("agent", "list")["agents"] if a["agent"] == "claude" and a["cwd"].startswith(REPO)]
        if leads and leads[0]["agent_status"] == "idle":
            break
    if not leads:
        raise SystemExit("could not start a lead in w1:p5")
    print("started a new lead in w1:p5")
pane = leads[0]["pane_id"]
if leads[0]["agent_status"] == "blocked" and "limit" in str(herdr("pane", "read", pane, "--source", "visible")).lower():
    herdr("agent", "send-keys", pane, "esc")
    time.sleep(3)
herdr("agent", "prompt", pane, MSG)
print(f"lead {pane}: sent the resume-to-15k prompt; satgen-wake.timer started")
