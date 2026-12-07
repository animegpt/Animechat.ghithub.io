# Pre-registration #180 — BTC implied volatility (Deribit DVOL) as sizing information for BTC Williams (2026-12-07)
Written BEFORE computing anything with DVOL. Data: Deribit DVOL daily 2021-03-24..2026-11 (/home/user/lab/raw/DVOL).
Rationale: Williams earns when the day's range expands beyond 0.6 × yesterday's. Implied vol above realized vol means
the options market expects bigger moves than recently seen -> breakouts should follow through more often.
No look-ahead: for day key K (starts 17:00 NY), use the DVOL daily value whose timestamp is ≤ K − 1 calendar day 00:00 UTC
(i.e. the previous completed UTC day). RV30 = annualised sd of BTC daily close-to-close returns over the 30 days before K.
Base: frozen BTC Williams (#165 rule, weekend keys dropped, cost 6.40 $ + slip). Cumulative trials before: 350,401.

## Tests (2), size multiplies the trade, mean size ≈ 1
- V1 premium: ratio = DVOL / RV30; size 1.5 if ratio > its median of the previous 180 days, else 0.5.
- V2 trend: size 1.5 if DVOL(K−1) > DVOL 10 days earlier, else 0.5.
Metric: monthly Sharpe difference vs plain BTC Williams, JKM t (as #149-#159).
Periods: DEV 2021-04..2023-12 (one period: too short to split — gate = JKM t ≥ 2 AND both 2021-22 / 2023 halves D > 0),
Holm over 2. VAULT 2024-01..2026-10 for the sizing (BTC trades themselves were seen in #165 — the sizing information was
not) -> user's OK; vault gate D > 0. Trials added: 2.
