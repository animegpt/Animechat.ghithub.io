# Pre-registration #168 — Malaysian SNR 2.0 (PITCHOU.FX) mechanised, on gold — written 2026-12-07 BEFORE any SNR number
Source: the user's PDF (639 p.), rules summarised in `snr/SNR_RULES_DRAFT.md`. The user asked: "test every timeframe the
book talks about, try everything". Cumulative trials before: 350,301. No SNR code has been run on any data yet.

## Mechanical translation (frozen)
Bars are built from Dukascopy H1 BID. Day = 17:00 NY key (as #112). 4H = 6 blocks of each day key. Weekly = day keys
grouped by ISO week of the key. Monthly = calendar month of the key. Only CLOSED bars are used for any decision.
- Levels on the level TF (L), from closed bars i, i+1 (known at the close of i+1):
  A-shape: bar i bullish, bar i+1 bearish -> resistance at c[i]. V-shape: bearish then bullish -> support at c[i].
  Bull gap: both bullish -> support at c[i]. Bear gap: both bearish -> resistance at c[i].
- Freshness from bar i+2 on: the first time price reaches the level, the level is USED (an event happens only if this
  first touch is by a wick, i.e. the bar's body does not close beyond it). If the first crossing is a body close beyond
  it, the level flips role (resistance -> support or vice versa) and is fresh again (once). A touched level is dead.
- Event = first wick touch of a fresh level (support touched from above, resistance from below) on TF L.
- QM breakout on the breakout TF (B), within the event window: for a support touch (bullish), H = the last A-shape level on
  B formed before the touch bar, Lv = the last V-shape on B before H; the low reached between H and the breakout must be
  < Lv (lower low); breakout = first closed B bar with close > H. Mirror for resistance (bearish).
  Window: from the touch until 3 L-bars later; cancelled if an L bar closes beyond the touched level (level broken).
- Pairs (book p.99): P1 Monthly->Daily, P2 Weekly->4H, P3 Daily->1H, P4 4H->1H.
  (4H->15m/30m and 1H->15m/30m, and the M1/M5/M15 confirmation types, need minute data that is still downloading:
  they will get their own amendment 168-A written BEFORE they are run.)

## Variants (all reported; 32 trials)
- Entry E1: market at the open of the B bar after the breakout close. Entry E0: limit at the broken H level (RBS/SBR,
  book's first-priority level), valid for 3 L-bars after the breakout, filled when price returns to it.
- Stop S1: 30 pips scaled to price = 0.125 % of entry (= $3 at $2400, the book's era). Stop S2: beyond the QM apex
  (the extreme between H and the breakout) + 0.02 %. Stop never smaller than S1 (book: "never less than 30 pips").
- Target: the nearest fresh level on TF L beyond entry in the trade direction (book: "next fresh level"); if none, no target.
  Time stop: 10 L-bars (P4: 10 four-hour bars ... P1: 10 months is too long -> P1 time stop = 3 months).
- Alignment A0: none. A1: take only trades in the direction of the latest breakout of the next-higher pair
  (P3 uses P2, P4 uses P3, P2 uses P1, P1 uses its own previous breakout) — book's "MTF alignment".
4 pairs × 2 entries × 2 stops × 2 alignments = 32.

## Costs and metric
- Primary: net_c = gross − spread (0.24 $ at both ends, price-scaled) − 2 × 0.1 bp, NO swap (the user's account is
  swap-free). Also reported: net1 (with research swap).
- Per trade net bp, t, n; win rate; average R; max DD. Periods: DISC 2004-2016, CONF 2017-2023. Vault 2024-26 closed.

## Gates (a variant "works" only if ALL hold)
1. DISC: one-sided p of net_c mean > 0, Holm-adjusted over the 32 variants, < 0.05; n ≥ 30.
2. CONF: net_c > 0 with one-sided p < 0.05 (same variant, no re-selection).
3. Random-direction p (sign flip) < 0.05 in DISC, and random-time p < 0.10 (lab.summ).
4. Silver clean ground 2017-2023 (XAGUSD, never used for SNR): net_c > 0.
5. DSR on daily P&L DISC+CONF with N = 350,333 trials: prob > 0.95 is "proven", 0.5-0.95 "probable".
Only a variant passing 1-4 goes to an independent audit and then the vault. Nothing is loosened after the numbers.
If no variant passes: verdict "not supported by data (as mechanised)" — the discretionary parts (trendlines, refinement,
storyline phases, LTF confirmations) are not tested until amendment 168-A.
