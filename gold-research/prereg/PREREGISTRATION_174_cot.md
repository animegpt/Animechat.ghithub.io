# Pre-registration #174 — CFTC Commitments of Traders for gold (NEW information) — 2026-12-07, BEFORE running
Data: CFTC Disaggregated Futures-Only, COMEX gold (088691), 2006-06-13 .. 2026-12-01, via publicreporting.cftc.gov
(/home/user/lab/raw/COT/gold_disagg.json). Cumulative trials before: 350,376.

## Timing (no look-ahead)
Positions are as of Tuesday, published Friday 15:30 ET. A report dated Tuesday D is used for the trading week that
starts with the first day key after Friday D+3 (= the Monday key opening Sunday 17:00 NY), entry at that key's open,
exit at the close of the last day key of that ISO week. One trade per week (flat weeks skipped).
Costs: 0.24 $ at 4000 + 2 × 0.1 bp per weekly trade (conservative: charged every week); no swap (swap-free account).

## Signals (3 tests, from the literature)
- C1 Hedging pressure (Bessembinder 1992; de Roon, Nijman & Veld 2000): HP = (producer/merchant long − short) / OI.
  Long if HP < its median of the previous 156 reports, else short.
- C2 Liquidity provision (Kang, Rouwenhorst & Tang 2020): trade AGAINST last week's change of managed-money net
  position: side = −sign(MMnet_D − MMnet_{D−1}).
- C3 Crowding extremes: z = (MMnet/OI − mean156) / sd156 (previous 156 reports). z > 1.5 -> short, z < −1.5 -> long, else flat.
## Periods / gates
DISC 2006-06 .. 2016-12, CONF 2017-2023, vault 2024-2026 closed. Gates as #170: Holm over 3 on DISC < 0.05;
CONF > 0, p < 0.05; random-direction p < 0.05; cost × 2 > 0 both periods; n ≥ 30. Trials added: 3.
