# Task 9: moving the SAT platform to its own VPS (plan only)

Written 2026-12-08 02:00 Tashkent (`date`). Nothing was bought, changed or signed up for. Production (`/srv`,
`/var/lib/freshbot`, the live ports) was not read or contacted; every number below comes from this box's own
counters, the repo, or a scratch copy of the app started on a temporary database.

## Summary

The SAT platform today shares a 4-vCPU, 15 GiB virtual machine with about fifteen other live apps (Next.js
sites, a CRM, Postgres) and with the agents that generate questions; swap is 3.3 of 4 GiB used, the hypervisor
steals 2 to 5% of CPU, and all four SAT workers were replaced between 21:10 and 21:35 last night for a reason
this account cannot see. The app itself needs about 1.7 GB of RAM for its four workers, about 2 minutes of CPU
per process to start, and up to 1.6 s of CPU to build a fresh Math section, so it wants cores it does not share.
**Recommendation: Hetzner Cloud CCX23 in Helsinki (4 dedicated vCPU, 16 GB RAM, 160 GB NVMe, EUR 73.49 a month
excl. VAT), with Hetzner's server backups and a EUR 3.20 Storage Box for off-box database copies: about EUR 80
to 90 a month.** If the CCX line is still marked unavailable on the day, take the shared-vCPU CPX42 (8 vCPU, 16
GB, EUR 59.49) in the same place. **Fallback provider: DigitalOcean, Frankfurt, Basic 4 vCPU / 8 GiB (USD 48, plus
USD 14.40 for daily backups).** Measure latency from Tashkent to both before ordering. Move the site **after**
the Dec 9 launch has settled, not before it: the cut-over itself takes about 5 minutes of downtime in a
15-minute window, and rollback is a database copy plus a DNS flip with a 60-second TTL, with the old host kept
warm for 14 days.

## 1. Sizing from what can be measured here

### This box (the current host)

| What | Measured 2026-12-08 01:50 Tashkent |
|---|---|
| CPU | 4 vCPU, AMD EPYC 9354P, QEMU virtual machine |
| Memory | 15 GiB, 9.6 GiB available, swap 3.3 of 4.0 GiB in use |
| Disk (`/`) | 193 GB, 106 GB used (55%) |
| Load | up 47 days, load average 0.98 / 1.12 / 1.22 |
| CPU steal (`vmstat 1 3`) | 4, 2 and 5% of CPU time taken by the host |
| Neighbours | 208 processes: about 15 Next.js / Node apps, a CRM, Postgres, a Python app, and this agent (824 MB) |
| OS | Ubuntu 24.04.5, Python 3.12.3 |

The SAT app on this box (from the process table only): a uvicorn master started Fri Dec 4 06:47, four workers
using 270, 439, 449 and 578 MB, **1,718 MB in all**. All four workers started between Mon Dec 7 21:10 and 21:35,
three days after their master, so each one died and was replaced last evening. The kernel log needs root
(`dmesg` was refused), so the cause (memory pressure is the first suspect, with swap nearly full) is for the
laptop to read in `journalctl -u fa-satbank` and `journalctl -k`.

### The app's stack (from the repo)

- Python 3.12, FastAPI 0.111.1, uvicorn 0.30.6 with **4 workers** (`deploy/fa-satbank.service`), SQLite in WAL mode
  with a busy timeout (`server/db.py`), plain HTML/CSS/JS from `web/`, Caddy in front for HTTPS
  (`deploy/Caddyfile.snippet`), port 3020 on loopback only.
- systemd: `fa-satbank.service` (runs `startup()` once in `ExecStartPre`, then the workers) and
  `fa-satbank-mail.timer` (parent emails, 03:00 UTC = 08:00 Tashkent).
- Install path: `deploy/push.sh` (rsync from the laptop) then `deploy/remote-setup.sh` (apt, Caddy, the `freshbot`
  user, a venv, the units). Settings in `/etc/freshbot/satbank.env` (`SATF_BASE_URL`, `SATF_ADMIN_TOKEN`,
  `SATF_SMTP_*`, `SATF_GOOGLE_CLIENT_ID`, `OPENROUTER_API_KEY` for Explain).
- State lives in two places: the database `/var/lib/freshbot/satbank/satfreshman.db` and, under the code tree,
  `server/reports/` (files attached to problem reports, `SATF_REPORTS`), `server/outbox/` (mail when SMTP is
  unset) and `server/cache/` (the twin-supply survey, rebuilt if missing).
- Backups: `tools/backup_db.py` takes an online snapshot with SQLite's backup API, verifies it
  (`PRAGMA integrity_check`, row counts) and keeps 14 daily and 8 weekly copies; `--restore` refuses to overwrite
  a live file. Nothing in the repo copies backups off the box yet.
- Dependencies: `deploy/requirements.txt` pins fastapi, uvicorn and pydantic only; cryptography, reportlab,
  pillow, python-multipart and httpx float (the local venv has cryptography 50.0.2, reportlab 5.1.0, pillow 13.0.0).
- Passkeys and sign-in check the browser's origin against `SATF_BASE_URL` (`server/account.py`), so the site
  must keep its hostname, `prac.fsat.io`.

### Sizes

| Item | Size |
|---|---|
| Whole repo | 1.6 GB (of which `spec/` 670 MB and `archive/` 0.5 MB are not deployed) |
| What `push.sh` copies | 5,125 files, 680 MB |
| `material/` | 521 MB (`rw` 294, `bluebook` 79, `items` 75); `deploy/README.md` still says about 150 MB |
| `satbank/` / `server/` / `web/` / `tools/` | 83 / 35 / 7.6 / 18 MB |
| `server/data` | 1.5 MB |
| `.venv` (rebuilt on the host, not copied) | 127 MB |
| SQLite in the staging tree | `server/s8.db` 14 MB (a check fixture: 306 synthetic learners, 11,585 sessions, 16,245 rank snapshots); `server/s9.db` 4 KB plus a 3 MB WAL; `server/satfreshman.db.bak-20260924-1020` 1.6 MB (7 learners, 3 users, 272 attempts from Sep 23) |
| Production database | not measured (off limits); the laptop should note its size before the move |

### The heavy work, measured on a scratch copy

A script in the scratchpad imported the app with `SATF_DB` pointing at a new temporary file and ran it under
`nice -n 19` on this shared box:

| Step | Wall | CPU | Memory after |
|---|---:|---:|---:|
| Import | 1.3 s | | 71 MB |
| `startup()` (catalogue, template survey, builder trees, migrations) | 114 s | 113 s | 251 MB |
| Fresh Math section, module 1 + module 2 (22 + 22) | 0.50 to 1.61 s | same | 253 MB |
| Fresh R&W section, module 1 + module 2 (27 + 27) | 0.15 to 0.23 s | same | |

So one restart runs `startup()` five times (once in `ExecStartPre`, then once per worker): roughly 9 to 10
CPU-minutes, or about 2.5 minutes on 4 free cores, while Caddy holds requests for only 30 s. Generating a test is
single-threaded CPU work on the request path; nothing in serving calls a model. Question-bank generation, waves
and `satbank check` are offline jobs: on the new host they should not run at all (they stay on the build box
and arrive as code).

The repo's own load survey (`spec/v2-state/followups/load-test.md`, one worker on a Mac, after the Task 17
fixes): 0 errors at 10, 50 and 200 concurrent learners, but drill-create p95 4.65 s at 50 and Shell p95 10 s at
200. The service comment records that "a class of about 100 handing in at once queued for a minute on one
process (load test, 2026-10-23)", which is why it runs 4 workers.

### Users and requests a launch might bring (assumptions)

The repo holds no real usage numbers (the databases above are fixtures or a September sandbox). From what it
does hold:

- Anchors: the 100-student class in the service comment; the fictional academy the admin pages were tested with
  (300 students in 4 groups and 30 without, `spec/admin-stats/REPORT.md`); the 10 / 50 / 200 load stages.
- **Assumed:** 300 to 500 accounts in the first month, 100 to 200 active on a busy day, a peak of **100
  students sitting a test at the same moment** (one class), and 200 concurrent as the stress case.
- Request rate while sitting: Math is 22 questions in 35 minutes (95 s each), R&W 27 in 32 minutes (71 s each).
  Allowing for state saves and page loads, about 3 requests a minute per student: **5 requests/s at 100, 10
  requests/s at 200.** Bandwidth is negligible (the whole `web/` tree is 7.6 MB).
- The burst that decides the size: 100 students pressing Start within a minute is 100 fresh modules at 0.5 to
  1.6 CPU-seconds each, 50 to 160 CPU-seconds: 13 to 40 s of queueing on 4 cores, half that on 8.

### Target size

| | Minimum | Recommended |
|---|---|---|
| vCPU | 4 shared | 4 dedicated (or 8 shared) |
| RAM | 8 GB | 16 GB (4 workers at up to 0.6 GB, room to go to 8 workers, room for a check run) |
| Disk | 80 GB NVMe | 160 GB NVMe (code 0.7 GB, venv, the database, 22 backup copies, logs) |
| Transfer | 1 TB / month | anything included is plenty |
| OS | Ubuntu 24.04 (the same Python 3.12 as today) | |

## 2. Provider options

Prices were read from each provider's own pricing page on **2026-12-08**. Latency from Tashkent was **not
measured** (this box is not in Tashkent, and the brief rules out our own site); see the check under the table.

| # | Provider and plan | Spec | Monthly price | Where | Source |
|---|---|---|---|---|---|
| 1 | **Hetzner Cloud CCX23** (dedicated vCPU) | 4 vCPU, 16 GB, 160 GB NVMe, 20 TB | **EUR 73.49** HEL1, EUR 86.49 NBG1, excl. VAT | Helsinki, Nuremberg | https://www.hetzner.com/cloud/general-purpose/ |
| 2 | **Hetzner Cloud CPX42** (shared vCPU) | 8 vCPU, 16 GB, 320 GB NVMe, 20 TB | **EUR 59.49** HEL1, EUR 69.99 NBG1, excl. VAT (CPX32, 4 vCPU / 8 GB / 160 GB: EUR 30.49 HEL1) | Helsinki, Nuremberg, Falkenstein | https://www.hetzner.com/cloud/regular-performance/ |
| 3 | **DigitalOcean** Droplet | Basic 4 vCPU, 8 GiB, 160 GiB, 5 TB: **USD 48**; General Purpose (dedicated) 4 vCPU, 16 GiB, 50 GiB: USD 126. Backups 20% weekly or 30% daily | | Frankfurt (FRA1) | https://www.digitalocean.com/pricing/droplets |
| 4 | **Akamai (Linode)** | Shared "Linode 8 GB" 4 vCPU, 160 GB, 5 TB: **USD 48**; Dedicated G6 8 GB 4 vCPU: USD 72; G7: USD 86. The page warns some plans cost more in some regions | | Frankfurt | https://www.akamai.com/cloud/pricing/cpu |
| 5 | **Serverspace** (vStack cloud) | 4 cores, 8 GB, 160 GB SSD, 500 Mbps, unmetered transfer | **EUR 91.74** excl. VAT, plus IPv4 (EUR 1.5 listed for other locations) | Tashkent is a listed location | https://serverspace.io/pricing/ |

Also looked at and left out: Vultr (its pricing pages returned HTTP 403 to every fetch, so no price could be
checked; it has no Central Asian location either) and Servercore, which advertises a Tier III Tashkent region
and pay-as-you-go cloud servers but publishes prices only through a calculator (https://servercore.com/services/cloud-servers/).

Off-box backup store: Hetzner Storage Box BX11, 1 TB, **EUR 3.20 a month** excl. VAT, Helsinki or Falkenstein,
SFTP / rsync / BorgBackup / restic, 10 snapshots (https://www.hetzner.com/storage/storage-box/bx11/, 2026-12-08).
Hetzner server backups (7 daily image slots) are priced per instance "from EUR 1.098" on the plan pages.

### Reliability, payment, invoices

| | Reliability record | Personal card | Invoice for expensing |
|---|---|---|---|
| Hetzner | Long-running German host with its own data centres; SLA target 99.9% monthly, "commercially reasonable efforts", credits only (https://docs.hetzner.com/general/company-and-policy/slas-cloud/) | Visa, Mastercard, AMEX, UnionPay, PayPal (manual) (https://docs.hetzner.com/general/billing-and-account-management/billing-at-hetzner/payment-overview/). New accounts may be asked for an ID or a prepayment, and should not sign up through a VPN (https://docs.hetzner.com/general/security-and-identify/fraud-prevention-faq/) | Monthly invoices in the account |
| DigitalOcean | SLA 99.99% per Droplet per month, credits (https://www.digitalocean.com/sla/cpu-droplets) | Card or PayPal | Monthly PDF emailed to owner and billers; team name editable on invoices (https://docs.digitalocean.com/platform/billing/invoices/) |
| Akamai (Linode) | Large network; not checked further | Card | Not checked |
| Serverspace | Smaller provider; SLA page linked but its terms not shown on the pricing page | Not stated on the page (top-up model, bonuses from EUR 100) | Not stated |

### Latency to Uzbekistan

The app makes one request per question, so 50 to 120 ms of round trip is not felt; seconds of CPU queueing are.
Still, measure before ordering: from an ordinary Tashkent home connection and a mobile connection, run
`mtr -rwc 50` (or `ping -c 50`) to each provider's public speed-test or looking-glass host for Helsinki,
Nuremberg/Falkenstein and Frankfurt (host names are on the providers' sites), and pick the location with the
lowest median and the least loss. A Tashkent host on TAS-IX (option 5) would be a few milliseconds away; Europe
is expected (not measured) to be roughly 60 to 120 ms.

### Recommendation

**Hetzner Cloud CCX23, Helsinki (HEL1)**, or NBG1 if the Tashkent latency test clearly favours Germany:

- 4 dedicated vCPU remove the steal and the noisy neighbours that are the point of the move; 16 GB holds today's
  1.7 GB of workers ten times over and allows `--workers 8` later on a bigger plan.
- EUR 73.49 + server backups + Storage Box EUR 3.20: about **EUR 80 to 90 a month excl. VAT**.
- Card payment and monthly invoices; Germany and Finland are both on Uzbekistan's list of countries for
  simplified personal-data transfers (see risks).
- **Caveat seen on 2026-12-08:** every CCX "Create" button read "This product is currently unavailable". If it
  still does on the day, take **CPX42 in HEL1 (8 shared vCPU, 16 GB, EUR 59.49)**; the extra cores cover the
  start-of-test burst even with some steal.

**Fallback: DigitalOcean, Frankfurt, Basic 4 vCPU / 8 GiB (USD 48) with daily backups (USD 14.40): USD 62.40 a
month.** A different company, so it also covers a refused Hetzner account verification; the strongest published
SLA of the five. Move to General Purpose (USD 126) if CPU steal shows up.

Keep **Serverspace Tashkent** in mind if the owner wants the data inside Uzbekistan or the latency test to Europe
is poor: it costs more for half the RAM, and its payment and invoice terms need asking first.

## 3. Migration steps

Timing: **launch on the current host on Dec 9 and move afterwards** (a weekday night the week after, with no
class test booked). Steps 3.1 to 3.5 can happen days ahead with no effect on the live site.

### 3.1 Provision (owner, about 15 minutes)

1. Create the provider account in the owner's name, from Uzbekistan without a VPN, card attached, billing name
   and address as the expense claim needs them. Add a second person to the project so the account is not a
   single point of failure.
2. Upload an SSH public key (ed25519) at sign-up so the server never has a root password.
3. Create the server: Ubuntu 24.04, the plan above, IPv4 + IPv6, backups on, the provider's firewall attached
   (inbound 22, 80, 443 only). Order the Storage Box in the same location.
4. Create a temporary DNS name for staging, for example `new.fsat.io`, pointing at the new IP (TTL 300).

### 3.2 Harden (about 20 minutes)

```
adduser ops && usermod -aG sudo ops && rsync -a /root/.ssh /home/ops/ && chown -R ops:ops /home/ops/.ssh
# /etc/ssh/sshd_config.d/10-hardening.conf
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
systemctl reload ssh                       # test a second login as ops BEFORE closing the root session
ufw default deny incoming && ufw allow OpenSSH && ufw allow 80,443/tcp && ufw enable
apt install -y unattended-upgrades fail2ban && dpkg-reconfigure -plow unattended-upgrades
timedatectl set-timezone Asia/Tashkent; fallocate -l 4G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
```

Unattended upgrades: security updates only, `Automatic-Reboot "false"`. A reboot restarts the app and costs
about 2.5 minutes (measured startup), so reboots are done by hand in a quiet hour when `/var/run/reboot-required`
appears.

### 3.3 Install the stack (about 15 minutes)

1. On the laptop, tidy the copy set first: add `--exclude '*.bak-*' --exclude '/cache.pkl' --exclude '/hits1.txt'
   --exclude '/*.json' --exclude '/scratchpad'` (or equivalent) to `deploy/push.sh`, so the September sandbox
   database (real-looking learner rows) and 32 MB of stray cache are not copied to the new host.
2. On the **old** host, record the exact package versions: `/srv/satbank/.venv/bin/pip freeze > prod-freeze.txt`.
   Install those on the new host (or pin them into `deploy/requirements.txt`), so cryptography, reportlab and
   pillow are not silently upgraded by the move.
3. Run `bash deploy/push.sh ops@NEW_IP` as documented in `deploy/README.md` (it installs Python, Caddy, the
   `freshbot` user, the venv and both systemd units). Do **not** enable the mail timer yet:
   `systemctl disable --now fa-satbank-mail.timer` right after.
4. Copy `/etc/freshbot/satbank.env` from the old host by `scp` between the two hosts (never through the repo or
   chat). Keep `SATF_BASE_URL=https://prac.fsat.io` so passkeys and Google sign-in work after the cut-over.
5. Caddy on the new host serves both names:
   ```
   prac.fsat.io, new.fsat.io {
       encode zstd gzip
       reverse_proxy 127.0.0.1:3020 { lb_try_duration 30s }
   }
   ```
   `new.fsat.io` gets its certificate at once; `prac.fsat.io` gets its own when DNS moves.

### 3.4 Copy the data for staging (about 10 minutes, no downtime)

1. On the old host: `SATF_DB=/var/lib/freshbot/satbank/satfreshman.db SATF_BACKUPS=/root/satf-backups
   .venv/bin/python tools/backup_db.py` (online, safe while the app runs), then `--verify`.
2. Copy that snapshot and `/srv/satbank/server/{reports,outbox,cache}` to the new host with `rsync -a` over SSH.
3. On the new host, with the service stopped: `tools/backup_db.py --restore <copy>
   /var/lib/freshbot/satbank/satfreshman.db`, `chown freshbot:freshbot`, start `fa-satbank`, and time the start.

### 3.5 Staging check (about 30 minutes)

On the new host, from `/srv/satbank` as `freshbot` (both checks use their own scratch databases):

```
PYTHONPATH=. .venv/bin/python server/test_flow.py
PYTHONPATH=. .venv/bin/python server/checks/rw_bank.py
SATF_BACKUPS=/var/backups/satf .venv/bin/python tools/backup_db.py --verify <the restored copy>
PYTHONPATH=. .venv/bin/python tools/load_test.py --seconds 10      # its own app and temp DB on an ephemeral port
```

The load test gives the first real 10 / 50 / 200 numbers on the new hardware; compare them with
`load-test.md`. Then click through `https://new.fsat.io` as a student: a practice set, a fresh Math section to
the end, results, the mistakes page, the admin pages with the token. Passkey sign-in will fail on the staging
name (its origin is not `prac.fsat.io`); that is expected and works after the cut-over. Throw this staging
database away afterwards; the cut-over copies a fresh one.

### 3.6 DNS and the cut-over window

- **T minus 2 days:** lower the TTL on the `prac.fsat.io` A record (and AAAA, if there is one) to 60 s.
- **T minus 1 day:** rehearse 3.4 end to end with a fresh snapshot and write down each step's time.
- **The window (15 minutes booked, about 5 expected), a late weekday evening:**
  1. Old host: `systemctl stop fa-satbank fa-satbank-mail.timer` (no more writes). Optionally, Caddy answers
     `respond "SAT Freshman is moving; back in 5 minutes" 503` meanwhile.
  2. Old host: snapshot with `backup_db.py`, verify; `rsync` the snapshot and `server/{reports,outbox,cache}` to the
     new host (seconds for a database of tens of MB).
  3. New host: stop, `--restore --force` into place, `chown`, start; wait for `/api/health` to answer on the new
     host itself (about 2.5 minutes, the measured startup).
  4. Old host: point its Caddy at the new host instead of 127.0.0.1:3020
     (`reverse_proxy https://new.fsat.io { header_up Host {upstream_hostport} }`) and reload. **The site is back
     up here**, served by the new host, so nothing is written to two databases.
  5. Change the DNS A record to the new IP. Clients move within the TTL; anyone with a stale record still
     reaches the new app through the old Caddy. The new Caddy obtains the `prac.fsat.io` certificate as soon as
     DNS resolves to it.
  6. New host: `systemctl enable --now fa-satbank-mail.timer` (on the new host only, or parents get two emails).
  7. Smoke test from a phone off Wi-Fi: sign in (passkey and Google), start and answer a test, open results.
- **Downtime estimate:** steps 1 to 4, about 3 to 6 minutes, most of it the app's startup. Shortening
  `startup()` (114 s of CPU per process here) would shorten every future restart too.

### 3.7 After the move: monitoring and backups

- **Uptime:** an outside HTTP check of `https://prac.fsat.io/api/health` every minute from a free monitoring
  service, alerting the owner by email or Telegram (owner signs up; outside both hosts).
- **On the host:** `Restart=always` is already in the unit. Add a small timer that mails or messages when disk
  passes 80%, available memory drops under 1 GB, or `journalctl -u fa-satbank` shows a worker exit or
  `database is locked`. The provider's console graphs CPU, disk and network for free.
- **Database backups:** a systemd timer running `tools/backup_db.py` **every hour** (the script keeps the newest
  copy of each day for 14 days and 8 weekly copies), with `SATF_BACKUPS=/var/backups/satf`.
- **Off-box:** after each run, `restic` (encrypted) to the Storage Box: the backup directory, `server/reports`,
  and the env file. Weekly, pull the latest copy to the laptop as well.
- **Whole-machine:** the provider's daily server backups (7 slots).
- **Restore drill, monthly:** restore the newest off-box copy to a temp file, `--verify`, start the app on a
  spare port with `SATF_DB` pointing at it, check a known account's history, delete it.

## 4. Rollback

The old host stays exactly as it is for **14 days** after the cut-over: code, venv, env file and Caddy config in
place, `fa-satbank` and the mail timer stopped and disabled, so only one database ever takes writes.

- **Before the DNS change (steps 1 to 4 fail):** start `fa-satbank` and the timer on the old host again and
  restore its Caddy block. Nothing was written elsewhere. About 3 minutes (the startup).
- **After the cut-over, new host still reachable:** stop `fa-satbank` on the new host, snapshot its database and
  `server/reports` with `backup_db.py`, copy them back, `--restore --force` on the old host, start it, restore the
  old Caddy block, and point DNS back (60 s TTL). Everything written after the cut-over comes back with it.
  About 5 to 8 minutes.
- **New host unreachable:** restore the newest hourly off-box copy (Storage Box) on the old host instead; at
  most an hour of writes is at risk until the new host's disk can be read again. Taking the off-box copy every
  15 minutes during the first week narrows that.
- Raise the TTL back to 3600 s only after a week without incidents; shut the old host's copy down after 14 days.

## 5. Risks and open questions for the owner

1. **Timing.** Moving the day before or the day of launch adds risk for no gain; launch on the current host and
   move the week after, unless the current host fails first.
2. **Why the workers restarted last night** (all four between 21:10 and 21:35, Dec 7). Read the journal before the
   move: if it is memory, 16 GB fixes the symptom; if it is a leak or a crash, it moves with the app.
3. **Startup takes about 2 minutes of CPU per process**, five passes per restart. Every deploy, reboot and
   rollback pays it. Worth profiling separately; it sets the downtime figure above.
4. **DNS:** who holds `fsat.io`, at which registrar or DNS host, and can the TTL be set to 60 s?
5. **Data law.** Since the March 2026 amendment (Law No. 1125) only biometric, genetic and telecom subscriber data
   must stay on servers in Uzbekistan, and the July 29 resolution lists 49 countries, including Germany, Finland
   and the USA, for simplified transfers
   (https://kun.uz/en/news/2026/08/04/uzbekistan-approves-49-countries-for-simplified-personal-data-transfers,
   https://daryo.uz/en/2026/03/29/uzbekistan-amends-personal-data-law-for-domestic-storage-and-regulated-foreign-processing/).
   Passkeys store a public key, not a fingerprint. Confirm with counsel that student names and emails may sit in
   the EU, and note the 24-hour breach-notice duty.
6. **Payment and expensing.** Does an Uzbek personal Visa or Mastercard pass the provider's checks (Hetzner may ask
   for an ID or a prepayment)? Is an invoice in the owner's personal name, in EUR or USD, enough for the expense
   claim, and who reimburses currency fees and VAT?
7. **A personal account is a single point of failure:** an expired card can lock a new account quickly. Add a
   second member, keep the login in the company's password manager, and plan to move billing to the company
   later.
8. **Outgoing mail.** Some providers block outgoing SMTP ports on new accounts. Check the port the mail provider
   uses (587 in the env example) before the cut-over, or parent emails and sign-in links stop.
9. **Secrets** in `/etc/freshbot/satbank.env` (admin token, SMTP password, `OPENROUTER_API_KEY`, Google client id)
   move host to host by `scp` only. Rotate the admin token after the move.
10. **Unpinned packages** would upgrade silently on a fresh install; install from the old host's `pip freeze`.
11. **`push.sh` copies stray files** today (the Sep 24 sandbox database, `cache.pkl`, root JSON files); exclude
    them before the first push to the new host.
12. **The old host must stay up for at least 48 hours after the DNS change**, because stale resolvers still send
    people to its Caddy, which forwards to the new host.
13. **Scope.** Only the SAT platform moves. Do any of the other apps on this box (the Next.js sites, the CRM) serve
    `fsat.io` or depend on the SAT app? If so, they need their own plan.
14. **Latency** to the chosen location is unmeasured from Tashkent; do the `mtr` test before ordering.
15. **Capacity is still an estimate:** the 100-at-once burst costs 13 to 40 s of queueing on 4 cores by the
    numbers above. Watch the first real class test; if starts queue, move to 8 vCPU and `--workers 8`.

## Sources (all checked 2026-12-08)

- Hetzner CPX: https://www.hetzner.com/cloud/regular-performance/
- Hetzner CCX: https://www.hetzner.com/cloud/general-purpose/
- Hetzner overview: https://www.hetzner.com/cloud/
- Hetzner Storage Box BX11: https://www.hetzner.com/storage/storage-box/bx11/
- Hetzner SLA: https://docs.hetzner.com/general/company-and-policy/slas-cloud/ (read through search results)
- Hetzner payments and verification: https://docs.hetzner.com/general/billing-and-account-management/billing-at-hetzner/payment-overview/ and https://docs.hetzner.com/general/security-and-identify/fraud-prevention-faq/ (read through search results)
- DigitalOcean prices: https://www.digitalocean.com/pricing/droplets
- DigitalOcean invoices: https://docs.digitalocean.com/platform/billing/invoices/
- DigitalOcean SLA: https://www.digitalocean.com/sla/cpu-droplets (read through search results)
- Akamai (Linode): https://www.akamai.com/cloud/pricing/cpu
- Serverspace: https://serverspace.io/pricing/ (the Uzbekistan page https://serverspace.io/services/vps-server/vps-in-uzbekistnan/ returned 404 to a direct fetch)
- Servercore: https://servercore.com/services/cloud-servers/ (no public Tashkent price)
- Vultr: https://www.vultr.com/pricing/ (HTTP 403, not priced)
- Uzbekistan data law: the kun.uz and daryo.uz articles linked under risk 5
