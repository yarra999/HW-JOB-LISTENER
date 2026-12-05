# HW-JOB-LISTENER

Phone alert within minutes of a new **Spring / Summer / Fall 2027 hardware internship** that is at least **40% related**
to my profile (digital design · RTL · verification · physical design · architecture · SRAM/memory · FPGA · embedded ·
electrical). Forked from a friend's software-internship listener; the role rules were rewritten for hardware.

```
GitHub Actions (every 3 min) ──▶ alerts.csv (branch "state") ──▶ HW_JOB_APP (phone + Mac)
                              └─▶ ntfy (one push per job) / app push / Telegram / email ─▶ 🔔
```

| Listener | Watches | How |
|---|---|---|
| 1 – own sites | Google, Microsoft, Amazon, AMD, Oracle-Cloud sites (TI, Dell, onsemi, Nokia, Oracle) | their careers APIs |
| 2 – job systems | ~60 hardware targets on Workday, Greenhouse, Ashby, Lever, SmartRecruiters (NVIDIA, Marvell, Broadcom, Micron, Astera Labs, Etched, Cerebras, Tenstorrent, Samsung Semi, SK hynix, ADI, KLA ...) | public job-board APIs |
| 3 – checker | Simplify + vanshb03 Summer-2027 lists (both tag Hardware) + Jobright SWE list | catches anything 1/2 missed and covers every other company (Apple, Qualcomm, Meta, Tesla, Arm, ...) |

Targets: `targets.json` (90 companies, ranked; top 25 auto-starred). Rules: `rules.py`.

## The match score (🎯)
Every job gets a 0-100% **hardware match** (`rules.py` → `HW_TIERS`):

| Score | Title family |
|---|---|
| 100 | RTL / digital design, design verification (UVM, SV), physical design / STA, DFT, computer architecture / perf modeling, SRAM / memory design, FPGA, ASIC / SoC, VLSI CAD |
| 80-85 | analog / mixed-signal, post-silicon validation, hardware engineer, firmware / embedded, semiconductor |
| 65-75 | electrical / electronics, SI/PI, board / PCB, GPU / compiler / accelerator software, RF / DSP / photonics |
| 50-60 | hardware test & validation, semiconductor process, mechatronics / sensors, hardware systems |

- Alerted when the score is **≥ 40** (`MIN_MATCH` in `rules.py`; raise to 60 for fewer, closer jobs).
- The description adds up to +10 when it names hardware tools/terms (Verilog, UVM, PrimeTime, PCIe, SRAM ...).
- **Vague titles** ("Engineering Intern", "Design Engineering Intern (CCE2)") are judged by the description alone:
  10+ distinct hardware terms ≈ 80%, 4 terms = 45%, fewer = dropped. Plain software titles at non-hardware companies are
  dropped without reading the description.
- Never alerted: sales/support, quant, HR/finance/legal, PM, and pure web/mobile/data/cloud roles.

## Eligibility (kept from the original, important for F-1)
Dropped when the posting requires US citizenship / green card / clearance / US persons, mentions ITAR, says F-1/CPT/OPT
not eligible, says no sponsorship (now or future, any wording), is undergrad-only or PhD-only. Otherwise the alert
quotes the posting's own sponsorship sentence (💬). 🎓 flags a graduation window that excludes May 2028.

## Files on the `state` branch (updated every run)
`alerts.csv` (what the app shows) · `backlog.csv` (everything already open on the first run: **go through these first**)
· `dropped.csv` (every filtered job + reason) · `borderline.csv` (judgment-call drops) · `last_run.log` · `health.json`.

## Setup
See `SETUP.md` (or just run `bash setup.sh` from the parent folder).

## Local test
```
python3 -m unittest discover -s tests
python3 main.py --dry-run --only greenhouse:asteraearlycareer2027   # one source, save nothing
python3 main.py --state-dir /tmp/s --no-notify                        # full run, print alerts instead of sending
```
