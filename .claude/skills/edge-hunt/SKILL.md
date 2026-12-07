---
name: edge-hunt
description: Autonomous quant research loop for the user's gold/crypto lab (gold-research/). Use when the user says "edge-hunt", "كمّل البحث", "اخترع", or asks to keep searching for a strong new trading edge without stopping.
---

# Edge hunt — autonomous research loop (gold-research/)

Goal: find a NEW strong, real, tradable edge (or a strong improvement to the live portfolio) for the user's Exness
swap-free cent account. Keep working batch after batch without asking the user anything, EXCEPT the two stops below.
Honesty beats hope: a fake edge costs the user real money.

## Never break (the user's rules)
1. Pre-register BEFORE running: `gold-research/prereg/PREREGISTRATION_<id>_<name>.md`, commit + push first.
   Next id = last id in STATE.md + 1. Count trials; update the cumulative count.
2. Gates (never loosen after seeing numbers): first period one-sided p with Holm over the batch < 0.05; second period
   > 0 with p < 0.05; random-direction (or placebo) p < 0.05; cost x2 still > 0; then an independent audit
   (look-ahead, fill realism: limit fills need penetration of one spread, same-bar info, vault leakage).
3. Vaults: gold 2024+ is SPENT (#175). New markets have their own 2024-2026 vault. A vault look needs the user's
   explicit "افتح" (the permission system blocks it otherwise) -> that is STOP #1: report and ask.
4. Log every run in `test_log.jsonl` (lablog.log), append to `STATE.md`, commit + push after each batch
   (branch claude/williams-three-indicators-research-roosgl, attribution trailer lines, no model names).
5. Never change the live robots. Nothing on the real account. Keep downloaded data in /home/user/lab/raw.
6. Do not bypass site blocks (no fake browser headers). Use allowed hosts (environment) or ask for a host.

## Loop
1. Read STATE.md (QUEUE + what failed). Pick the next idea from the queue in `gold-research/RESEARCH_CHARTER.md`,
   preferring: NEW information or NEW markets > new rules on mined gold H1 (350k+ trials there).
2. Prereg -> code (`gold-research/code/<name><id>.py`, reuse lab.py, ideas170.py, snr168.py, stagger171.py) -> run ->
   audit anything that passes -> record -> push.
3. Every ~3 batches, or after 4 hours, send the user a SHORT Arabic (Gulf dialect) progress note: what was tested,
   honest verdicts, what is next. Then continue (schedule a check-in with send_later if waiting on downloads).
4. STOP #2: a candidate passes all dev gates + audit -> write the case, ask the user to approve the vault look.

## Reporting style
Arabic (Gulf dialect), short, tables, honest verdicts (✅ / ⚠️ probable / ❌), never oversell.
