# Research charter — edge hunt queue (updated 2026-12-07)
What is proven and live: Williams #112 on gold (vault 2024-26 Sharpe 1.83), BTC Williams (#165/#167), Combo (Sonic +
Overnight AI, swap-free). Everything below must beat or add to that, by the rules in `.claude/skills/edge-hunt/SKILL.md`.

## Queue (in order)
1. #176 Williams on NEW markets with their own clean vault: copper, Brent, natural gas, Dow 30, Nikkei, FTSE
   (Dukascopy H1; downloads are throttled -> run in the background, one market at a time).
2. #177 Williams on silver 2008-2023 + GSR rerun (download running: /home/user/lab/dl_xag_old.log).
3. #178 Macro regime sizing from FRED (VIX level, dollar trend) for Williams — sizing only, judged on DEV + forward demo
   (gold vault spent).
4. #179 Crypto: Williams on the other coins Exness lists (BNB, DOGE, ADA, LINK, DOT, AVAX...) as clean ground for #166;
   crypto time-series momentum 1-4 weeks (Liu & Tsyvinski 2021).
5. #180 BTC options (Deribit DVOL, allowed host) as information for BTC Williams sizing.
6. Minute data (PAXG 1m on Binance 2020+, or MT5 export via the local session) for intraday execution ideas.
## Done / closed (do not repeat)
SNR (#168-169), literature batch (#170), staggered Williams (#171), 4H/weekly Williams (#172), real yields (#173),
COT (#174), magic mix (#175). See STATE.md.
