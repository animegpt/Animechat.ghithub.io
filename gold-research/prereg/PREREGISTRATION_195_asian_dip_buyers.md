# Pre-registration #195 — Gold: Asian physical buyers absorb US-session selling (clientele effect), DEV only
Written 2026-12-07 BEFORE computing anything below. Cumulative trials before: 350,461.
Mechanism: two clienteles trade gold at different hours. US hours are dominated by futures speculators/funds
(momentum, macro); Asian hours by physical/price-sensitive buyers (China, India) who buy when price is cheap.
So a US-session DROP should be partly bought back in the following Asian session. Who loses: US sellers who push the
price below fair value at the end of their day. (#164 tested an UNconditional Asian long: weak. This is conditional.)
Data: Dukascopy XAUUSD H1 (dev 2004-2023). NY time (DST aware, lab.Mkt).
US session return U(d) = close of the 16:00 NY bar / open of the 08:00 NY bar − 1 (day key d).
Trade: if the condition holds, LONG at the open of the 18:00 NY bar (first bar of day key d+1), exit at the close of the
01:00 NY bar of day key d+1 (8 hours). Bars missing -> skip. Cost 0.24 $ round trip / price + 2 × 0.1 bp, swap-free.
## Tests (2)
D0: U(d) < 0. D1: U(d) < −1 × sd(U over the previous 60 day keys) (strong drop).
P1 = 2004-2016, P2 = 2017-2023 (lab.DISC / lab.CONF).
## Gates (as #170, never loosened)
1. P1 mean net > 0, one-sided t, Holm over 2 < 0.05. 2. P2 mean > 0 with p < 0.05.
3. Random-time placebo (lab.summ p_time: same hour and holding, random days) < 0.05 AND the unconditional long in the
same window must be weaker (conditional − unconditional > 0 in both periods; reported).
4. Costs × 2 > 0 in P1 and P2. 5. Audit. Gold vault spent -> a pass leads to a forward demo only.
Trials added: 2 (cumulative after: 350,463).
