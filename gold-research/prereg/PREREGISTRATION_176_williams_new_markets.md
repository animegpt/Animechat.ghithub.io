# Pre-registration #176 — frozen Williams #112 on 6 NEW markets (2026-12-07, BEFORE downloading their data)
Williams works on gold (vault Sharpe 1.83), BTC, ETH; failed on US500/NASDAQ/DAX/WTI/USDJPY/EURUSD (#165, "gold-
specific"). Question: is there a second family where it works (other commodities / other index regions)?
Markets (Dukascopy H1, never used by the lab): COPPERCMDUSD, BRENTCMDUSD, GASCMDUSD (natural gas), USA30IDXUSD (Dow),
JPNIDXJPY (Nikkei), GBRIDXGBP (FTSE). Cumulative trials before: 350,380.

## Rule: frozen #112 exactly (17:00 NY day keys, open ± 0.6 × previous range, first touch, exit at the day close).
Costs (round trip, typical Exness-like spread as a fraction of price, + 2 × 0.1 bp): copper 6 bp, Brent 5 bp,
natgas 10 bp, Dow 2 bp, Nikkei 3 bp, FTSE 2 bp. Also reported: cost × 2.
## Periods: data 2012-01 .. 2026-10. DEV = 2012-2023 (H1 = 2012-2017, H2 = 2018-2023); VAULT = 2024-01..2026-10,
opened only for a market passing the dev gates + audit, with the user's OK.
## Gates (per market): DEV net > 0 one-sided p, Holm over the 6 < 0.05; both halves net > 0; random-direction p < 0.05;
cost × 2 > 0 on DEV. Verdict "second Williams market" per passing market after its vault: vault net > 0 (p < 0.10).
Trials added: 6.
