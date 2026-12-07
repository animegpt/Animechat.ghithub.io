# Pre-registration #179 — weekend crypto as information for Monday (2026-12-07, BEFORE running)
Idea (new to the lab): gold/indices are closed on weekends, BTC trades. Weekend BTC return = weekend risk sentiment
that the Monday open may only partly price in (slow diffusion across markets; Hong & Stein 1999 style).
Signal: BTC return from Friday 17:00 NY to Sunday 17:00 NY (Binance 1h opens). Trade the Monday day key (Sunday 17:00
-> Monday 17:00 NY) from its FIRST BAR CLOSE (i.e. after the gap is known, entry = close of the first H1 bar) to the
key close. Side: US500 / NASDAQ = sign(BTC weekend) (risk-on); gold = −sign (safe haven) — fixed now.
Only weeks with |BTC weekend| > 1 % (meaningful move). Costs as #170 (no swap).
Tests: US500, NASDAQ, XAU = 3. Periods: 2018-2020 (P1) / 2021-2023 (P2); vault 2024-2026 per market (gold vault spent
-> gold would need forward). Gates as #170 (Holm over 3, P2 p < 0.05, random-direction p < 0.05, cost × 2 > 0).
Trials added: 3.
