# Pre-registration #169 — SNR deeper: (a) does a FRESH level really hold? (b) chapter-6 continuation setups
Written 2026-12-07 after #168 failed (all 32 Holm = 1.0), BEFORE running anything below. The user: "there must be a
hidden strategy, search more". Same frozen level/freshness definitions as #168 (snr168.py, look-ahead fix included).
Cumulative trials before: 350,333.

## (a) The premise (8 tests)
Claim of the book: a fresh A/V/gap level (body close of a 2-candle shape) stops price; once touched by a wick it is used.
- Event: first touch of a fresh level on TF L in {1H, 4H, D, W} (the #168 events, wick or body, decided at the touch).
- Trade: limit order AT the level in the bounce direction (buy at support / sell at resistance), filled at the level
  (or the bar open if it gapped through), exit after h hours, h in {4, 24}. No stop. Gross and net_c (swap-free) bp.
- Placebo (same machinery, same freshness rule): levels at the MID (h+l)/2 of the first bar of every 2-bar pair.
- Test statistic: mean net_c(fresh) − mean net_c(placebo), Welch t; also fresh alone vs 0.
- 4 TFs × 2 horizons = 8 tests, Holm over 8 in DISC 2004-2016; CONF 2017-2023 must have the same sign with p < 0.05.
  "Premise holds" for a TF if the Holm DISC p < 0.05 AND the fresh trade itself is net_c > 0 in both periods.

## (b) Continuation (4 tests)
- Direction: the latest #168 P3 (Daily level -> 1H QM) breakout direction, valid for 5 day keys after it or until an
  opposite P3 breakout (book: "trade in the direction of the daily storyline, parts 2-3").
- Entry: first touch of a fresh level on TF C in {4H, 1H} in the trend direction (support in a bull storyline,
  resistance in a bear one), limit at the level; one position at a time.
- Stop: X1 = 0.125 % of price (book's 30 pips); X2 = 0.5 % . Target: next fresh daily level (as #168); time stop:
  end of the 5-day storyline window.
- 2 TFs × 2 stops = 4. Gates as #168: Holm over 4 in DISC < 0.05, CONF p < 0.05 > 0, random-direction p < 0.05.

## After
Any pass -> silver 2017-2023 clean ground -> independent audit -> vault. Nothing loosened. Trials added: 12.
