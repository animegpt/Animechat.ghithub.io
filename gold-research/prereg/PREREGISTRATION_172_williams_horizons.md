# Pre-registration #172 — Williams at other horizons (2026-12-07, BEFORE running)
#171: range breakout is general across day boundaries in gold 2004-2016. Next structural question: does it work on
shorter (4H) and longer (weekly) windows? Frozen rule otherwise: window open ± 0.6 × previous window range, OCO stops,
first touch wins (both in one bar -> worse), exit at the close of the window's last H1 bar. Cumulative before: 350,369.

## Tests (4)
- W4H_XAU: 4-hour windows = the 6 blocks of each 17:00-NY day (as snr168.tf_bars "4H"); previous = previous block.
- W4H_BTC, W4H_ETH: same on Binance BTC/ETH (weekday keys only, as #165/#166).
- WW_XAU: weekly windows (day keys grouped by ISO week); previous = previous week.
Costs: XAU 0.24 $ at price 4000 + 2 × 0.1 bp (no swap; weekly holds would pay swap on a swap account, reported);
BTC 6.40 $ / price; ETH 5 bp; + slippage.
Periods: XAU DISC 2004-2016 / CONF 2017-2023; crypto H1 to 2018-12 / H2 2019-2023 (gates), 2024-26 = vault.

## Gates (as #170): Holm over 4 on period 1 < 0.05; period 2 net > 0 with p < 0.05; random-direction p < 0.05;
cost × 2 still > 0 in both periods. Pass -> audit -> vault. Trials added: 4.
