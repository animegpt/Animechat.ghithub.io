# Pre-registration #170 — batch of literature-motivated ideas (written 2026-12-07 BEFORE any run)
The user: "don't give up, search until you find something strong". Rather than mining, every idea below comes from a
published effect with an economic reason, parameters are fixed here from the papers (no tuning), and all are
corrected together. Cumulative trials before: 350,345.

## Data / periods / costs
H1 BID bars (Dukascopy; Binance for BTC/ETH). Gold: DISC 2004-2016, CONF 2017-2023 (vault 2024+ closed).
Other markets (2012+, crypto 2017-08+): first half / second half of their own history before 2024-01 (H1 = to 2018-12,
H2 = 2019-2023); 2024-2026 = their vault, opened only for a winner.
Round-trip costs (spread + 2 × 0.1 bp): XAU 0.24 $; XAG 0.025 $; US500 0.6; NASDAQ 2.0; WTI 0.04; USDJPY 0.012;
EURUSD 0.0001; BTC 6.40 $; ETH 5 bp of price. No swap (swap-free account; positions are intraday except TSM/GSR,
for which swap is reported separately as information).

## Ideas (tests)
1. IM — Intraday momentum (Gao, Han, Li & Zhou 2018 JFE; Baltussen, Da, Lammers & Martens 2021 JFE: dealer gamma
   hedging pushes the close in the direction of the day). Signal = return from the close of the 15:00-16:00 NY bar of
   the previous weekday to the close of the 09:00-10:00 NY bar today. Trade: enter at the open of the 15:00 NY bar, in the
   sign of the signal, exit at its close (16:00 NY). Markets: US500, NASDAQ, XAU, WTI, BTC, ETH (6 tests).
2. TSM — Time-series momentum (Moskowitz, Ooi & Pedersen 2012). Position for day key d = sign(close(d-1) / close(d-61) − 1),
   held from the open to the close of day key d (17:00 NY days); cost charged only when the sign changes.
   Markets: XAU, US500, NASDAQ, WTI, USDJPY, EURUSD, BTC, ETH (8 tests). Unit = per-day net.
3. GSR — Gold/silver ratio reversion (pairs literature; Gatev et al. 2006 style). Daily closes; z = (log(XAU/XAG) − mean60)
   / sd60. |z| > 2 -> short the rich leg, long the cheap leg (equal dollars), exit when z crosses 0 or after 20 days.
   1 test, gold periods (silver 2008-2023 being downloaded; if it is not complete this test is reported as "not run").
4. WKG — Weekend gap fade (gap reversal literature): first bar of the week vs the last close of the previous week; if
   |gap| > 0.10 % trade against the gap from the open of the first bar, exit 6 hours later.
   Markets: XAU, US500, NASDAQ, WTI (4 tests).
Total 19 tests.

## Gates
1. One-sided p (net > 0) on the first period (gold DISC / others H1), Holm over the 19 tests < 0.05, n ≥ 30.
2. Second period (gold CONF / others H2): net > 0, one-sided p < 0.05.
3. Random-direction p < 0.05 on the first period (sign flips of gross), except TSM (direction IS the signal: use a
   random-sign-change placebo instead, p < 0.05).
4. Cost × 2 stress: still net > 0 in both periods.
A pass -> independent audit (look-ahead, fill realism) -> that market's vault. Nothing loosened. Trials added: 19.
