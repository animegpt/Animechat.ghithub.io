# Pre-registration #182 — index "night effect" on a swap-free account (2026-12-07, BEFORE running)
Cliff, Cooper & Gulen (2008), Kelly & Clark (2011), Lou, Polk & Skouras (2019): US equity index returns accrue
overnight; intraday returns are ~0. On a swap-free account holding overnight is free (except the spread).
Trade: LONG from the close of the 15:00-16:00 NY bar to the close of the 08:00-09:00 NY bar next weekday (no Friday ->
Monday weekend holds: Friday nights skipped). Markets: US500, NASDAQ = 2 tests (DAX skipped: different session).
Costs as #170 (spread + slip), swap 0 (user's swap-free account; to verify that indices are swap-free there too).
Control placebo: the same length window starting at random hours on the same days (random-time p); and the
complementary intraday window 09:00 -> 16:00 reported.
Periods P1 2012-2017, P2 2018-2023; vault 2024-2026 (US500/NASDAQ clean). Gates as #170 with random-time p < 0.05
(the drift of the index itself must not explain it). Trials added: 2.
