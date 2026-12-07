# Pre-registration #184 — Pre-breakout flow: was the fight already won before the level broke?
Written 2026-12-07 BEFORE running. Builds on #183: taker flow separates real from absorbed Williams breakouts
(ETH P1 kept +97bp vs dropped −127bp) but that information arrived only at the close of the entry hour.
Here we use ONLY hours that are fully closed before the entry hour j0, so the filter is known at entry (no lag).
Cumulative trials before: 350,416.

## Rule
Frozen #112 Williams trades on BTC and ETH (features149.williams, same costs as #183: BTC 6.40$/side, ETH 5bp).
Pre-flow F = sum(takerbuy − takersell) / sum(vol) over a window of closed hours before j0. Keep the trade if F·side > 0.
If the window is empty (the touch happens in the day's first hour), keep the trade (no information).
Windows (2): D = from the day start (17:00 NY) to j0−1; K3 = the last 3 hours j0−3..j0−1.
Tests: 2 windows × 2 coins = 4.

## Gates
P1 2018-2020, P2 2021-2023 (DEV < 2024), vault 2024-01..2026-10 untouched.
1. Holm over 4 on the P1 one-sided Welch test kept > dropped, < 0.05.
2. P2: kept − dropped > 0 with one-sided p < 0.05.
3. Kept net mean > 0 and > the full-baseline mean in both periods; kept fraction ≥ 40 %.
4. Cost ×2: kept net > 0 in both periods.
Trials added: 4.
