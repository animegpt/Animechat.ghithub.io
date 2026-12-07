# Pre-registration #181 — pre-FOMC drift (2026-12-07, BEFORE running)
Lucca & Moench (2015, JF): US stocks earn a large share of their premium in the 24 h before scheduled FOMC
announcements (uncertainty-resolution premium; Hu, Pan, Wang & Zhu 2022 extend it to other assets). New calendar data:
scheduled FOMC announcement dates 2012-2026 parsed from federalreserve.gov (/home/user/lab/raw/FOMC/fomc_dates.txt).
Trade: LONG from the close of the 13:00-14:00 NY H1 bar the day before the announcement to the close of the
13:00-14:00 NY bar on the announcement day (just before the 14:00 statement). Costs as #170, no swap.
Tests: US500, NASDAQ, XAU = 3. P1 2012-2017, P2 2018-2023. Vault 2024-2026 for US500/NASDAQ (gold vault spent ->
forward only). Gates as #170 (Holm over 3 on P1, P2 > 0 p < 0.05, random-time placebo: same window on random
non-FOMC days, p < 0.05; cost × 2 > 0). Trials added: 3.
