# Pre-registration #192 — Williams day-2 hold (does the breakout keep paying after the day close?), DEV only
Written 2026-12-07 BEFORE computing anything below. Cumulative trials before: 350,459.
Idea ("scale what works"): a Williams breakout marks new information. If traders under-react, the move continues past
the day close. The account is swap-free, so holding one more day adds NO swap and NO extra spread (the position's single
round trip is just closed one day later). Who loses: late traders who chase on day 2 / counter-trend faders.
Frozen #112 trades (features149.williams). For each trade with entry day d and side s:
incremental return = s × (close of day d+1 / close of day d − 1) (day = 17:00-NY day key; d+1 = next trading day key,
across weekends for gold; crypto weekend keys are dropped, so Friday -> Monday includes the weekend, as live).
Cost of the increment: 0 (no extra round trip); for gate 4 we charge 1 × the market's round-trip cost per trade
("cost × 2" stress: the extra day is billed a full extra round trip).
## Tests (6)
D2_all_{XAU, BTC, ETH}: every trade. D2_win_{XAU, BTC, ETH}: only trades whose day-d net was > 0 (known at day close).
Periods: gold P1 2004-2016, P2 2017-2023; BTC/ETH P1 2018-2020, P2 2021-2023. Unit = per-trade increment.
## Gates (as #170, never loosened)
1. P1 mean > 0 one-sided t-test, Holm over 6 < 0.05. 2. P2 mean > 0, p < 0.05. 3. Random direction p < 0.05 (P1+P2).
4. With 1 extra round-trip cost per trade: mean > 0 in P1 and P2. 5. Audit before any further step.
Vault: gold spent; BTC/ETH 2024-26 prices were seen for Williams but this increment was never computed -> treated as
"seen data, informational" unless the user decides otherwise. A pass leads to a forward demo, not a live change.
Trials added: 6 (cumulative after: 350,465).
