#!/usr/bin/env python3
"""Wakes the R&W lead on the VPS (user satgen). satgen-wake.timer runs it every 30 minutes.

- Herdr server down (after a reboot): start it (herdr-server.service).
- Lead idle or done (usage limit reset, quiet stretch): send the wake prompt.
- Lead blocked on the usage-limit screen: Esc (wait for the reset). Any other dialog is only logged.
- No lead: only logged. Starting one is the user's step (see the runbook, After a restart).
Log: journalctl --user -u satgen-wake"""
import json, os, subprocess, time

H = os.path.expanduser("~/.local/bin/herdr")
REPO = os.path.expanduser("~/satbank")
WAKE = "Wake: follow spec/rw/waves/w6/RUNBOOK.md, Every wake."


def herdr(*args):
    r = subprocess.run([H, *args], capture_output=True, text=True, timeout=300)
    if r.returncode:
        raise RuntimeError(f"herdr {' '.join(args[:2])}: {r.stderr.strip()[:300]}")
    s = r.stdout.strip()
    return json.loads(s)["result"] if s.startswith("{") else s


def main():
    if subprocess.run([H, "status", "server"], capture_output=True).returncode:
        print("herdr server down: starting it")
        subprocess.run(["systemctl", "--user", "start", "herdr-server"], check=True)
        time.sleep(5)
    leads = [a for a in herdr("agent", "list")["agents"] if a["agent"] == "claude" and a["cwd"].startswith(REPO)]
    if not leads:
        print("NO LEAD RUNNING in ~/satbank: start it by hand (runbook, After a restart)")
        return
    pane, state = leads[0]["pane_id"], leads[0]["agent_status"]
    if state in ("idle", "done"):
        herdr("agent", "prompt", pane, WAKE)
        print(f"lead {pane} {state}: sent the wake prompt")
    elif state == "blocked":
        screen = str(herdr("pane", "read", pane, "--source", "visible")).lower()
        if "limit" in screen and "reset" in screen:
            herdr("agent", "send-keys", pane, "esc")
            print(f"lead {pane} on the usage-limit screen: sent Esc to wait for the reset")
        else:
            print(f"lead {pane} blocked on a dialog it does not know, left alone:\n{screen[-1500:]}")
    else:
        print(f"lead {pane} {state}: nothing to do")


if __name__ == "__main__":
    main()
