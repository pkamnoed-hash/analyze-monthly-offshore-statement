# Changelog

## New: Thai / English switch (v5.3)

- **Setup → Initial → Display** now switches the whole app between English (default)
  and Thai. Sentences, buttons, hints, warnings and chart titles change; menu names,
  tab names, table headers and finance words (Dividend, P/L ...) stay English.
- In Thai, years show as Buddhist Era (2569); in English as A.D. (2026).
- Your choice is remembered.

## New: Setup menu and baht beside dollars (v5.2)

- A new **Setup → Initial** page holds the app-wide settings: change password,
  Face ID / Touch ID, the USD → THB rate (live or a fixed rate you type), a button to
  update the Bank of Thailand daily rates, and the database backup. They are no longer
  in the sidebar.
- Dollar amounts now show baht in brackets, e.g. $1,234.56 (฿41,383), on the
  Dashboard, Stock Monitor, Option Monitor, Rebalance, Target Allocation, Record Trade
  and Record Dividend. Tables get a ฿ column next to the main $ columns.
- The Tax pages are unchanged: they keep using the Bank of Thailand rate of each
  transaction's own date.

## New: Tax Year page -- prepare a ภ.ง.ด.90 filing (v5.1)

- A new **Tax Year** page under Tax, one year at a time, in six tabs: pick
  the lots to declare (with select all / deselect all and a running total),
  a document checklist with Dropbox links, a tax estimate for your bracket
  (foreign tax credit included), a "what if I transfer" simulation, an Excel
  export with the ภ.ง.ด.90 lines, and a list of documents still to request.
- Mark a year as filed and Money Out locks that year so nothing changes by
  accident.
- Clearer colours on the Tax pages, readable in dark mode.
- A helper for preparing data, not tax advice.

## New: Tax menu -- track foreign-stock tax money (v5.0)

- A new **Tax** section in the sidebar with three pages: **Tax Dashboard**,
  **Money Out** and **Source Ledger**.
- Source Ledger splits every dollar in the account into "lots" -- your own
  principal, gains per sale, dividends, interest, options -- and shows where
  each came from, including the KKP bank statement that proves a deposit was
  your own money.
- Money Out records money brought back to Thailand (or Nern card spend),
  suggests which lots it came from, and stops the same lot being used twice.
- Evidence files are shown as Dropbox links you can open in the browser.
- A helper for preparing data, not tax advice.

## New: Rich can list your current Dividend/Growth holdings (v4.26)

- Ask Rich "what's in my Dividend portfolio right now" (or Growth) and it now
  checks your real current positions instead of answering from memory or an
  old classification list. A stock you've fully sold will no longer show up,
  even if it was once tagged Dividend or Growth.

## New: Regenerate All on Auto Trendline (v4.25)

- Auto Trendline now has a "Regenerate All" button that recaptures support/
  resistance lines for every currently held symbol in one go, instead of one
  symbol at a time. Asks you to confirm first (it discards any manual drags,
  deletes, or added lines across your whole portfolio and can't be undone in
  bulk), then runs paced at about one symbol per second so it doesn't trip
  Yahoo Finance's rate limit. If a symbol fails to fetch mid-run, its previous
  lines are left untouched rather than cleared.

## Fixed: a fully-sold stock could still show up on Stock Monitor (v4.24.1)

- If a stock's buy and sell share counts were recorded to very slightly different
  precision (a difference smaller than a thousandth of a cent's worth of shares --
  real for BP and GOOY), it could keep showing up as a "current position" on Stock
  Monitor even after being completely sold. Fixed so a position that's effectively
  fully closed is treated as closed.

## New: Quarterly view on Company Fundamentals (v4.24)

- Company Fundamentals now has a View toggle -- Annual or Quarterly -- next to the
  category filter. Switching it updates the KPI row, Key ratios, the Revenue/Net
  Income chart, and all 3 statement tabs together.
- In Quarterly view, a second toggle lets you choose how the % change is shown: QoQ
  (vs last quarter) or YoY (vs the same quarter last year, which avoids seasonal
  swings looking like real growth or decline).
- The Health rating in Quarterly view is based on the trailing twelve months
  (the last 4 quarters added together), not a single quarter -- so a normal
  seasonal dip doesn't get flagged the same way a real annual loss would. It'll
  tell you if there isn't enough quarterly history yet to do this.
- Ask Rich for a stock's quarterly fundamentals too -- just ask for "quarterly"
  figures and it'll use the same logic as the page.

## An option trade Rich recorded now shows up within 5 minutes (v4.23.1)

- Same fix as v4.19.1, now for options: an option trade Rich recorded only appeared
  on the web app after a manual Reboot. It now refreshes on its own within 5
  minutes -- option trades you add through the Option Monitor page itself still
  show up immediately, as before.

## New: Tell Rich about your option trades, plus a few UI tweaks (v4.23)

- Tell Rich about an option trade -- from a Dime! screenshot or just chat -- and it
  records it to Option Monitor the same way Record Trade already works, previewing
  before it saves and catching duplicates or a close that exceeds what you have open.
- Ask Rich "how are my options doing?" or "what's the status of my MNST call?" for
  your win rate, total P/L, open positions by expiration date, or one specific
  contract's status.
- Dashboard's "Since Last Statement" trade/dividend tables now show the newest rows
  first.
- "Monitor Stocks" is now called "Stock Monitor" in the sidebar.
- Dashboard's Duration filter moved out of the sidebar and into the main page, now
  styled as the same pill buttons + From/To fields Option Monitor uses.

## New: Option Monitor page tracks your option trades (v4.22)

- Record option trades -- manually or by uploading a Dime! trade-confirmation
  screenshot -- on a new **Option Monitor** page (under Overview). Handles buying
  AND selling to open (covered calls, cash-secured puts) correctly, including when
  you close a position in separate partial sells over time.
- See your win rate, total realized P/L, which contracts are still open, and which
  have closed -- filter by contract name or by date range.
- The 6 option trades already sitting in your history (from your original
  statement) now show up here too, with the same win/loss figures.
- Dashboard's "Investment Gain/Loss" now includes option P/L as well, so the
  headline number stays complete.

## Tell Rich you bought something, and Monitor Stocks refreshes itself daily (v4.21)

- Just tell Rich something like "ICLO bought" or "ซื้อ ICLO แล้ว" and it will tick that
  symbol's Bought status on your Rebalance & Reallocate plan -- same as before, it
  shows you what it's about to change and waits for your confirmation first.
- Monitor Stocks' price/dividend/ex-date data now refreshes automatically once a day
  (11:00 AM), and company fundamentals once a day (11:00 PM) -- you no longer have to
  remember to click "Refresh now" yourself. The button is still there if you want
  fresher data right away.

## Rich can now read and adjust your Rebalance & Reallocate plan (v4.20)

- Ask Rich for your current plan -- $ amount, % allocated/remaining, each holding's
  % Reinvest and Bought status, and the resulting change to your expected monthly
  dividend -- without opening the app.
- Ask Rich to change the amount, a symbol's %, or tick something Bought, or to reset
  the plan entirely -- it shows you exactly what would change first and waits for
  your confirmation before saving, same as recording a trade.
- This only manages the plan -- it never buys anything or records a trade. The
  Rebalance & Reallocate page itself is unchanged.

## A trade/dividend Rich recorded now shows up within 5 minutes (v4.19.1)

- Before, something Rich recorded only appeared on the web app after a manual Reboot,
  since the app's cache had no way to know an outside write had happened. It now
  refreshes on its own within 5 minutes -- nothing in the app recorded through the
  normal pages changed; those still show up immediately, as before.

## Rich can record trades and dividends from a screenshot (v4.19)

- Send Rich (the Telegram bot) a photo of your Dime! Activity list, and it can read
  every trade and dividend on it, check what's already recorded, and record only
  what's new -- after showing you the full list and waiting for your confirmation.
  Nothing is ever written on the first message.
- Anything already in the database, or repeated within the same screenshot, is listed
  as skipped, not recorded twice. A sell that would exceed what you held at the time
  is flagged, not blocked.
- Record Trade and Record Dividend on the web app are unchanged -- this is an
  additional way in, not a replacement.
- No breaking changes. Full test suite: 839/839 passing.

## Production trades/dividends caught up to Q3 (v4.18.1)

- Your real trades and dividends for July-September, previously logged live, are now
  replaced by the broker's own precise figures from the official statement -- your
  current share counts match the statement exactly. October's real activity (10
  trades, 7 dividends) was left exactly as you entered it.
- Run from a script you confirmed yourself, with a fresh backup taken first. Verified
  afterward every symbol you hold matches the statement, and that nothing else in the
  database changed.

## Q3 2026 statement import (v4.18)

- Imported the official July, August and September 2026 broker statements. The app's
  reference workbook now covers January 2023 through September 2026.
- All three statements reconciled cleanly: every cash, transaction, dividend and
  holdings check matched to the cent, and each month's beginning balance matched the
  prior month's ending exactly.
- Code-only change: no page looks or behaves differently. The local dev database was
  re-seeded to match; production was caught up separately (see v4.18.1 above).
- No breaking changes. Full test suite: 807/807 passing.

## Rebalance save refresh and buy progress (v4.17.1)

- Rebalance & Reallocate: after **Save changes**, the % allocated, % remaining and
  Invest $ figures now update at once. Before, they kept showing the previous numbers
  until the next click, even though the save had been stored.
- New **Buy progress** line under the Div Contrib % / New Contrib % row: how many of
  the planned symbols are ticked Bought?, and how much of the planned amount that is.
- Bought? is still only a reminder; nothing is recorded as a trade.
- No breaking changes. Full test suite: 807/807 passing.

## Record Trade preview and collapsed fees (v4.17)

- Record Trade shows your position now next to the position after this trade, once
  quantity and price are entered, before Save. Covers buys and sells, with shares,
  average cost, cost basis and P/L at the cached price. Nothing is saved from the
  preview.
- Order details and fees are collapsed by default, and open by themselves after a
  slip upload that filled in a fee. Save Trade sits below the section.
- No breaking changes. Full test suite: 807/807 passing.

## Company Health Summary (v4.16)

A plain "is this company healthy?" read for every stock, in three places.

- **Summary of Health** on Company Fundamentals, just above the Valuation
  section: an overall **Healthy / Mixed / Weak** verdict, three groups (Profit &
  cash flow, Debt & risk, Growth) with every measure shown as a green / yellow /
  red light next to its value, and a "Watch" line naming what is holding the
  verdict back. Hover the "?" for the rules.
- **Fits the company.** The thresholds depend on its sector -- a supermarket's
  thin margins or a utility's heavy debt aren't judged like a software company's
  -- and cover all eleven sectors, including ones you don't hold yet. Banks,
  lenders and fund-like statements are rated on the measures that make sense for
  them and marked "(partial)". ETFs and funds have no financial statements, so
  they show no health section.
- **Health column** on Monitor Stocks' Highlight tab, next to Fundamental
  Assessment -- the same verdict as the Company Fundamentals page, for every
  holding at once.
- Monitor Stocks: **Target Status, Rebalance Action and Trade $ are now hidden**
  on the Highlight and Overall tabs. Nothing was deleted -- Analysis -> Target
  Allocation still shows them, and they can be brought back with a one-line
  change.
- Rich (Telegram) can answer "is KO healthy?" -- the health rating now comes
  with `get_company_fundamentals` -- and "which of my stocks look weak?" through
  a new read-only `get_holdings_health` question that lists your holdings as
  Weak / Mixed / Healthy with the reasons.
- It is a rule of thumb on annual figures, not investment advice, and the page
  says so. The rules were cross-checked against two published scores (Piotroski
  F-score, Altman Z-score): they agree with those at least as well as those
  agree with each other, and every big disagreement had an explanation.
- Percent measures show one decimal, like the Key ratios beside them.
- No breaking changes. Full test suite: 794/794 passing.

## Company Fundamentals for Rich (v4.15)

Ask Rich about a company's fundamentals in Telegram, the same numbers as the
Company Fundamentals page.

- New question Rich can answer: "is KO overvalued?", "what are AAPL's key
  ratios?" -- the company profile, the Analyst Target verdict (Overvalued /
  Undervalued / Fair value), latest-year Revenue, Net Income, Free Cash Flow and
  Total Debt with year-over-year change, and the five key ratios.
- Works for any ticker, not just your holdings. A ticker looked up for the first
  time is fetched live and saved; ask for a refresh to update older data.
- ETFs and funds get their profile and price (they have no financial statements
  or analyst targets). Companies that report in another currency, such as TSM,
  say so instead of showing a misleading "$".
- The ratio formulas moved into shared code, so the page and the bot use the
  same maths. The page looks and behaves exactly as before.
- No breaking changes. Full test suite: 577/577 passing.

## Database Backup Button (v4.14)

Back up your real database whenever you like, with one click.

- New **DB Back up** section in the Dashboard's sidebar: click **Backup DB**,
  then **Download backup** -- you get one file holding every table, saved to
  your PC's Downloads folder. Works on the deployed app too.
- The same backup is available from the terminal with
  `scripts/backup_turso.py`, saving into `data/backups/`.
- The file name says which database it came from (`bk-turso-dev-...` or
  `bk-turso-prod-...`).
- The old **System Backup** page is hidden: it backed up a local file the app
  stopped using when the data moved to Turso, so it never protected your real
  data.
- Read-only -- nothing in the database changes. No breaking changes. Full
  test suite: 500/500 passing.

## Portfolio Q&A via Hermes/Telegram (v4.13)

Ask real questions about your portfolio in Telegram -- a new MCP server
lets the "Rich" Hermes bot answer from your actual data instead of
guessing.

- **Five questions Rich can now answer**: how many stocks you hold,
  which held symbols have an Ex-Date this month, your current-holdings
  Total P/L (live), your lifetime Total P/L (all-time, matches
  Dashboard), and which holdings have passed their nearest support or
  resistance line.
- Every answer is computed by the SAME tested logic this app already
  uses (`core/calculations.py`/`core/db.py`) -- Rich's numbers can
  never quietly disagree with what the app itself shows.
- Two formulas (Ex-Date-this-month, Total P/L) were extracted into
  shared functions during this work, so Dashboard and Monitor Stocks
  now call the exact same code the bot does.
- Runs as a small standalone process alongside your existing Hermes
  bots -- no changes to how the web app itself works or looks.
- No breaking changes. Full test suite: 483/483 passing.

## Free-Text Symbol Search + Company Profile (v4.12)

Two requested additions to Company Fundamentals: look up any stock, and
see its business profile at a glance.

- **Search any symbol** -- a new free-text box alongside the holdings
  picker, not limited to your current holdings; any ticker `yfinance`
  can resolve now works.
- New **Company Profile** section (business description, Industry,
  Sector, Employees, Market) shown before the Valuation card -- sourced
  from data already fetched, no extra load time.
- Existing cached symbols are backfilled with profile data automatically
  behind the scenes.
- No breaking changes. Full test suite: 469/469 passing.

## Fundamentals on Monitor Stocks (v4.11)

Brings Company Fundamentals' Analyst Target valuation into Monitor
Stocks, across every current holding at once.

- New **Fundamentals** tab -- Analyst Target, the Overvalued/
  Undervalued/Fair value assessment, and the % gap for every holding
  at once.
- **Highlight** tab gets a combined "Fundamental Assessment" column,
  e.g. `Undervalued (-8.0%, $47.63)`.
- **Overall** tab gets the same Analyst Target, Assessment, and %
  columns.
- "Refresh now" pulls fresh Analyst Target data alongside everything
  else the page already refreshes.
- No breaking changes. Full test suite: 465/465 passing.

## Company Fundamentals (v4.10)

New **Company Fundamentals** page (Analysis section) -- one holding's
real income statement, balance sheet, and cash flow, plus an Analyst
Target valuation.

- Pick a holding (same category filter as Auto Trendline) to see its
  Current Price vs. real sell-side analysts' own average price target,
  labeled Overvalued/Undervalued/Fair value.
- Revenue, Net Income, Free Cash Flow, and Total Debt at a glance, each
  with a year-over-year change and a 4-year trend.
- Key ratios (Gross Margin, Operating Margin, Return on Equity,
  Debt/Equity, Current Ratio) and a Revenue/Net Income chart.
- Full Income Statement, Balance Sheet, and Cash Flow tabs -- the
  common line items up top, everything else Yahoo Finance reports
  available in a "View all line items" expander.
- Flags when a holding's statements are reported in a different
  currency than its quote (e.g. a foreign ADR like TSM), and when an
  ETF/fund has no financial statements or analyst coverage to show.
- No breaking changes. Full test suite: 456/456 passing.

## Hotfix: Rebalance & Reallocate's Blank Pie Charts (v4.9.3)

Fixes the Summary section on Rebalance & Reallocate (four pie charts)
rendering completely blank, even after clicking "Refresh now."

- **Root cause**: the underlying price fetch had no fallback -- if it
  failed even briefly (a temporary Yahoo Finance rate-limit), every
  chart had nothing to plot, and Refresh just retried the same
  unprotected fetch.
- **Fix**: now uses the same safe, fallback-protected price data every
  other page in the app already relies on -- a failed fetch shows your
  last known values instead of going blank.
- No breaking changes. Full test suite: 429/429 passing.

## Target Allocation Tracker (v4.8, refined in v4.9)

Set portfolio targets at three levels -- Category, Sector, and Stock --
and see how far your actual holdings have drifted, with a suggested
Buy/Sell/Hold action.

- New **Target Allocation** page (Analysis section): set targets, see
  Over/Short/Hit status for every level, with a suggested trade $
  amount to close the gap.
- Sector and Stock targets are set **relative to their own parent**
  (e.g. "30% of Growth"), not the whole portfolio -- so adjusting one
  level doesn't require retyping everything underneath it.
- The same target/status numbers now show up as reminders on Record
  Trade, Rebalance & Reallocate, and Monitor Stocks, so every page
  agrees.
- No breaking changes to existing data -- your dividend/growth symbol
  classifications carry over unchanged. Full test suite: 429/429
  passing.

## Change Password (v4.7)

Change your password right from the app -- no more hand-editing
deployment config.

- New **"Change Password"** section in the sidebar (next to "Set up
  Face ID / Touch ID"): enter your current password plus a new one
  twice, and it's updated instantly.
- Your current password is always checked first, so a wrong entry
  never gets close to changing anything.
- Face ID / Touch ID login is completely unaffected by a password
  change -- no need to re-register any device.
- No breaking changes -- existing deployments keep working with their
  original password until the first time it's changed.
- Full test suite: 349/349 passing.

## Hotfix: Face ID / Touch ID Registration on the Deployed App (v4.6.1)

Fixes registration getting stuck on a blank/loading screen on the real
deployed app (it worked locally in v4.6, but not on
`myinvestment27.streamlit.app` itself). Login was never affected.

- **Root cause**: registration opened a popup window to complete the Face
  ID/Touch ID ceremony, but Streamlit Community Cloud's own private-app
  sign-in didn't reliably carry over into that popup on iOS Safari,
  leaving it stuck forever instead of reaching the registration page.
- **Fix**: registration no longer uses a popup at all -- it now runs
  directly on the same page you're already on.
- No breaking changes -- everyone who already registered a device is
  unaffected; only the registration flow itself changed.
- Verified end-to-end (register + Face ID/Touch ID login) on real iPad
  hardware. Full test suite: 343/343 passing.

## Biometric Login: Face ID / Touch ID via Passkeys (v4.6)

Log in with Face ID or Touch ID instead of typing your password every
time -- additive only, your password still works exactly as before and
is the only way to register a new device.

- **Set up Face ID / Touch ID** from a new sidebar section once logged
  in with your password. Registering one device (e.g. your iPad) also
  unlocks Face ID/Touch ID login on any other device signed into the
  same Apple ID (Face ID/Touch ID passkeys sync automatically via
  iCloud Keychain) -- no need to register each device separately.
- **Unlock with Face ID / Touch ID** now appears above the password
  field on the login screen whenever a device is registered. Canceling
  it, or using an unregistered device/browser, always falls back to
  the password field -- never a dead end.
- Verified end-to-end on real iPad and iPhone hardware, since this
  can't be tested any other way.
- No breaking changes -- password login is completely unaffected.
- Full test suite: 343/343 passing.

## Monitor Stocks Cleanup: Toolbar Polish, Cache Fix, Remove Trendline Tab (v4.5.2)

Three fixes from a live-testing round: a toolbar cleanup on Auto
Trendline, a real cache-staleness bug fix, and removal of Monitor
Stocks' old "Trendline" tab.

- **Auto Trendline toolbar simplified**: removed the redundant "Show
  Latest Price" checkbox (that line is now always shown, same as the
  "Latest Price" stat already above the chart); "Show Cost/Sh" moved
  out of the "Levels" popover into its own toggle next to Reference
  Lines/Lock.
- **Fixed a real bug**: Regenerate/drag/delete/add on Auto Trendline
  reset a line's "passed" state correctly in the database, but Monitor
  Stocks' Nearest Resistance/Support summary could keep showing the
  old highlighted/passed state for up to 5 minutes afterward. Now
  updates immediately.
- **Removed Monitor Stocks' "Trendline" tab** (the Pivot Points
  S1-3/Cost·Sh/R1-3 ladder), superseded by the swing-based Reference
  Lines feature -- along with its now-unused database table. The
  separate "Auto Trendline" page (Reference Lines/chart) is unaffected.
- No breaking changes for anyone using Reference Lines, Highlight, or
  any other Monitor Stocks tab.
- Full test suite: 323/323 passing.

## DB-First Monitor Stocks Fetch + Dashboard Rate Refresh (v4.5.1)

Makes Monitor Stocks' profile data (Description/Sector/Beta/Dividends/
90-day history) read from the database on every normal page load
instead of fetching live from yfinance -- navigation is instant, and
yfinance is only touched when you explicitly click "Refresh now".

- **Monitor Stocks reads the database first, always.** A symbol
  that's genuinely new (never captured before) still fetches live
  automatically the first time, same as before.
- **New "last refreshed" caption**: shows when your data was last
  captured, with a warning line naming a specific symbol only when
  one is genuinely out of date -- not for symbols captured moments
  apart in the same batch (an early version got this wrong, caught
  and fixed against real data before shipping).
- **Dashboard's USD → THB rate** gets the same visible "Refresh now"
  button and "last refreshed" label. Manually-typed rates are never
  overwritten by a refresh.
- No breaking changes.
- Full test suite: 338/338 passing (9 new).

## Reduce Redundant Reloads + Durable yfinance DB Cache (v4.5)

Traces and fixes three real causes of the app "always reloading" when
navigating between pages, plus a durable fallback for a real
production incident where Yahoo Finance rate-limited Streamlit
Community Cloud's shared IP right after v4.4.1's first deploy,
blanking every yfinance-derived column app-wide.

- **`init_db()` now runs once per browser session** instead of on
  every single navigation/rerun -- it was unconditionally re-running
  its whole table-creation check every time.
- **Trades/dividends/symbol type reads are now cached**, invalidated
  explicitly the instant something is actually saved, edited, or
  deleted -- previously uncached on 8 different pages, paying a real
  database round trip on every load even when nothing had changed. A
  save still shows up immediately; plain navigation no longer pays for
  a redundant fetch.
- **A new durable cache for yfinance's stock profile data**
  (Description, Sector, Beta, Dividend fields, 90-day history): when a
  live fetch fails, Monitor Stocks now falls back to the last
  successfully captured values for that symbol instead of showing a
  blank row, with a warning banner naming how many symbols fell back.
  A symbol that's never successfully fetched at all still shows blank,
  same as before.
- No breaking changes.
- Full test suite: 329/329 passing (12 new).

## Monitor Stocks Reference Line Summary, Highlight Tab, Overall Rename (v4.4.1)

Portfolio-wide "nearest Reference Line" summary across all held
symbols, requested as a direct follow-up once v4.4's per-symbol
Reference Lines were working.

- **Monitor Stocks "Reference Lines" tab** -- Nearest Resistance/
  Support reading for every held symbol, computed on first load rather
  than requiring each symbol's own Auto Trendline page be visited
  first. Once current price reaches a captured level, that specific
  cell highlights amber and a new sortable "Passed R/S" date column
  records when.
- **"Highlight" tab** (moved to the leftmost position) -- consolidates
  the columns that matter most for "where do I need to pay attention"
  from across the other tabs: Ex-Date, Expt. Div/Mth, Total P/L(%),
  Div Yield %, and Nearest Resistance/Support.
  - **"Overview" renamed to "Overall"**, and its now-redundant Pivot
  Points columns (S3/S2/S1/Pivot/R1/R2/R3) dropped -- Nearest
  Resistance/Support cover the same "where's the watch-worthy level"
  question more directly; the full Pivot Points ladder stays on the
  dedicated Trendline tab.
- **Auto Trendline's own Zone 5 table** gets a matching "Passed R/S"
  column, reading the same underlying data Monitor Stocks does.
- Fixed a real pre-existing bug: opening a symbol's Auto Trendline
  page in a fresh session -- without editing anything -- silently
  wiped that symbol's whole "passed" state. Root cause was an unseeded
  guard on the database-hydration path; caught via live-data testing,
  not a synthetic test.
- New `captured_side`/`passed_at` columns on `reference_lines`, with a
  self-healing backfill for rows captured before v4.4.1.
- No breaking changes.
- Full test suite: 317/317 passing (18 new).

## Auto Trendline: Monitor Stocks Trendline tab + Reference Lines (v4.4)

Finally builds automatic support/resistance drawing, deferred since v4.2.

- **Monitor Stocks Trendline tab** -- classic Pivot Points (S3/S2/S1/
  Pivot/R1/R2/R3) for every current holding, anchored to your average
  cost rather than a market average, with amber highlighting when the
  latest price reaches a level. A "view" cell opens a new per-symbol
  chart page.
- **New "Auto Trendline" page** -- candlestick chart, MA 50/100/200,
  a Stochastic oscillator, Heikin Ashi, Day/Week/Month intervals, and
  1M-through-All timelines.
- **"Reference Lines"** -- the chart's support/resistance concept,
  consolidated from several earlier iterations into one: swing highs
  and lows nearest to your current price (not a fixed formula),
  captured at a moment you choose via a "Regenerate" button rather than
  constantly recomputing while you browse, fully editable (drag,
  delete, or add your own), and saved so a future notification feature
  can watch them without this page needing to be rebuilt.
- Two real bugs found in live testing, both fixed: dragging a line felt
  sluggish (a slow database write was blocking every redraw); clicking
  a line's remove button sometimes did nothing (the chart's own drag
  detection was intercepting the click first).
- No breaking changes.
- Full test suite: 299/299 passing (68 new).

## Rebalance & Reallocate: tab reorder, Ex-Date column (v4.3.1)

Two small follow-ups to v4.3, applied directly to `main` (no feature
branch) per explicit request.

- **Analyze moved to the first tab** (before Overview) -- it's the
  only editable tab, so it's now what you see first.
- **`Ex-Date`** added to Overview and Analyze -- same source and
  current-month amber highlight as Monitor Stocks' own Ex-Date column.
- No database/schema changes.
- Full test suite: 231/231 passing (no new tests -- display-only change).

## Rebalance & Reallocate overhaul, Monitor Stocks Monthly Dividend chart (v4.3)

Splits Rebalance & Reallocate's single wide table into 5 focused tabs,
adds real Total P/L tracking, and fixes a real Streamlit rendering bug
found along the way.

- **5 tabs** (Overview, Weight, Dividend Impact, Performance, Analyze)
  -- **Analyze** is the new sole editable tab (`% Reinvest`, `Bought?`,
  plus `Beta` and every allocation-impact column); Overview and the
  other 3 are read-only.
- **`Dividends Received` / `Total P/L` / `Total P/L %`** (Current +
  New) added, mirroring Monitor Stocks' own Total P/L formula exactly.
- **`Beta`** column added -- already-fetched data that was never
  surfaced on this page before.
- **Standalone THB -> USD reference calculator** above "$ amount to
  invest" -- not wired to the real input, just a quick conversion aid.
- **Summary KPI cards redesigned**: explicit Current/New side-by-side
  pairs instead of a value + delta badge.
- **Monitor Stocks**: added a Monthly Dividend bar chart below the two
  donut charts, scoped to the category filter. Validated line-by-line
  against a real broker statement PDF -- exact match.
- **Fixed a real Streamlit rendering bug**: two bare `$` in one
  caption/message get silently treated as inline math, mangling the
  text. Fixed across Rebalance, Dashboard, Record Trade, and Record
  Dividend.
- No database/schema changes.
- Full test suite: 231/231 passing (4 new).

## Monitor Stocks: Ex-Date column with current-month highlighting (v4.2)

Adds a real ex-dividend date to Monitor Stocks, after a "Payout Date"
companion column turned out to be unshippable.

- **`Ex-Date`** per symbol (Overview + Dividends tabs) -- the most
  recent ex-dividend date on record, sourced from `Ticker.dividends`'s
  own history. Works for every payer, including weekly/monthly funds.
- **Highlighted amber** when the ex-date falls in the current calendar
  month -- a quick "this cycle's window already passed" signal.
- Explored and removed a **Payout Date** column: `yfinance`'s
  `info["dividendDate"]` is blank for most funds and confirmed *stale*
  for at least one ETF (SHV returned a 2018 date for a fund paying
  monthly in 2026) -- not reliable enough to ship.
- No database/schema changes.
- Full test suite: 227/227 passing.

## Fix Monitor Stocks crash on Streamlit Community Cloud (v4.1.2)

Monitor Stocks crashed on the live deployed app (`AttributeError`, not
reproducible in local dev) right after v4.1 shipped -- the Holding
Period calculation's `.map()` call can infer a non-datetime dtype
depending on the pandas/platform build, which then breaks the `.dt.days`
call right after it.

- **`app_pages/monitor_stocks.py`**: the mapped holding-period-start
  values are now explicitly coerced with `pd.to_datetime(..., errors="coerce")`
  before the `.dt.days` calculation, guaranteeing a real datetime dtype
  regardless of environment-specific inference behavior.
- No database/schema changes.
- Full test suite: 225/225 passing.

## Monitor Stocks: Total Return, Holding Period, and tabbed columns (v4.1)

Adds real (not projected) performance tracking to Monitor Stocks, plus
splits its increasingly wide per-symbol table into focused tabs.

- **`Total P/L` / `Total P/L %`** per symbol -- Unrealized $ + actual
  Dividends Received (all-time), the first time this page has shown
  real historical dividend income rather than just a forward-looking
  projection.
- **`Holding Period (Years)` / `Total P/L %/yr`** per symbol -- how long
  you've continuously held your current position (resets if you fully
  exited and later rebought), and your annualized return over that
  period.
- **Category Summary** gets a third "Total Return" group (`Total P/L`,
  `Total P/L %`) alongside the existing "Holdings & Valuation" and
  "Dividend Projections" groups.
- **Per-symbol table split into 5 tabs** (Overview, Position,
  Performance, Dividends, Classification) instead of one 23-column
  table -- `Symbol` and `90D Trend` pinned in every tab.
- No database/schema changes.
- Full test suite: 225/225 passing (5 new, covering the holding-period
  calculation's edge cases).

## Fix oversell false-positive on a full-position sell (v4.1.1)

Selling your *entire* position in a symbol built from many small buys
(e.g. a DRIP-style holding) could incorrectly trigger "this would sell
more than you have," even when selling the exact amount shown as your
current position.

- **`app_pages/record_trade.py`**: the oversell check now tolerates the
  same tiny floating-point noise `core/calculations.py`'s
  `estimate_sell_realized_pl()` already tolerates (`+ 1e-9`) -- a
  position accumulated across many FIFO lots can land a hair below its
  displayed, rounded quantity (e.g. shown as `82.0812`, actually stored
  as `82.081199999998`), which tripped a strict `>` comparison.
- No database/schema changes -- pure comparison-logic fix.
- Full test suite: 220/220 passing.

## Dashboard & Monitor Stocks polish (v4): grouped KPIs, a live FX default, and a real bug fix

Refines how the Dashboard and Monitor Stocks pages present their
numbers, worked out iteratively against a mockup and live screenshots,
plus a real display bug found and fixed along the way.

- **Dashboard KPI cards** regrouped into three labeled sections instead
  of unlabeled 4+3+3 rows: Portfolio Overview (Portfolio Value, Net
  Deposits, Total Fees), Returns & Performance (Investment Gain/Loss,
  ROI, Realized P/L, Unrealized P/L), Income & Dividends (Dividends,
  Avg. Monthly Dividend, Interest).
- **Monitor Stocks' Category Summary** now shows one category at a time
  (matching the "Filter by type" radio) instead of All/Others/Dividend/
  Growth side by side, regrouped into two rows, and the page's
  explanation text moved into a collapsed "What do these numbers mean?"
  expander instead of a permanent paragraph under the title.
- **USD -> THB rate** now defaults to a live quote (via the same
  yfinance dependency already used for Monitor Stocks) instead of a
  hardcoded `33.0` -- still fully editable.
- **Fixed a real bug**: a freshly logged trade with nothing realized yet
  (a buy, no sells) showed the literal text "None" in the "Since Last
  Statement" table instead of a blank cell -- traced to
  `compute_realized_pl()`/`compute_fifo_realized_pl()` silently
  defaulting to `dtype=object` on an empty result.
- Removed a misleading green up-arrow next to a negative Unrealized %
  delta on Monitor Stocks (a Streamlit delta-sign-detection quirk).
- No database/schema changes.
- Full test suite: 220/220 passing.

## Testing environment (v3.1): know which environment you're on, and a safe way to test v4

Fixes the gap left right after going live: local dev could break with no
clear cause, there was no way to test risky changes (schema changes
especially) without touching real data, and no way to tell at a glance
whether you were looking at production or a test environment.

- **Sidebar environment badge**: shows "DEV environment" (green) or "PROD
  environment" (red), driven by a new `APP_ENV` secret (defaults to
  "prod"). Originally shipped as 🟢/🟡 emoji circles; replaced with a
  solid-color badge after you reported they weren't visually
  distinguishable.
- **`docs/BACKUP_AND_TESTING.md`** (new): how Turso's automatic backup
  (Point-in-Time Recovery) and manual export work, how to roll back, how
  to safely test using a Turso database branch instead of production, and
  the pattern for adding a column to an existing table safely (`init_db()`
  previously had no way to alter existing tables, only create new ones).
- **Practice lab**: five hands-on scenarios, each actually run once with
  a real, confirmed checkpoint -- dev-branch isolation, a schema-change
  rehearsal, a point-in-time rollback recovery, a manual export/restore
  round-trip, and restoring back to production.
- Root-caused the local dev crash along the way: a freshly-created Turso
  branch's connection endpoint had a brief propagation delay -- not a
  code bug, and not a general Turso reliability issue (confirmed Turso
  databases don't sleep or cold-start).
- No user-facing feature changes to the app itself -- this is entirely
  about safely developing what comes next.
- Full test suite: 217/217 passing.

## Hosting migration (v3): now live on the web, with data that actually survives a restart

The app is no longer local-only -- it's deployed to **Streamlit Community
Cloud** at `myinvestment27.streamlit.app`, backed by **Turso** (a free,
hosted, SQLite-compatible database) so new trades/dividends entered on
the live app persist across restarts and redeploys, not just locally.

- **`core/db.py`**: `get_connection()` now targets Turso instead of the
  local `data/portfolio.db` file, for both local dev and the deployed app
  alike -- one shared source of truth. Two internal rewrites made this
  safe without a live connection to test against ahead of time: schema
  creation now runs each `CREATE TABLE` individually instead of one
  multi-statement script, and a new `_read_sql()` helper replaces
  pandas' automatic SQLite/SQLAlchemy connection handling, which doesn't
  recognize Turso's connection type.
- Chose Streamlit Community Cloud + Turso after Hugging Face Spaces (the
  original pick) turned out to require a paid plan for the Docker SDK
  Streamlit needs, and after confirming Streamlit Community Cloud and
  Render's own free tiers both reset their disk on every redeploy --
  decoupling compute (Community Cloud) from storage (Turso) was the only
  combination that was both free and actually durable.
- `data/portfolio.db` is now a frozen pre-migration snapshot, not read by
  the running app -- kept as-is for System Backup and historical
  reference.
- No user-facing feature changes -- this is entirely about where the app
  runs and where your data lives, not what it does.
- Full test suite: 217/217 passing (unaffected -- tests always use an
  in-memory database, never the real connection).

## Rebalance & Reallocate Investment (v2.4): decide where new dividend cash goes

Adds a **Rebalance & Reallocate** page (Tools nav) for splitting new cash
across your Dividend-classified holdings -- rebuilt from scratch after an
earlier attempt was discarded, per your own explicit call, with a fresh
wireframe/flow worked out through direct discussion rather than reusing
any of the discarded design.

- **`core/rebalance.py`** (new): `get_dividend_holdings()` merges your
  Dividend-tagged, currently-held symbols with live price/dividend data
  and computes `Current Value`, `Current Cat Weight %`, `Current
  Unrealized $/%`, `Current Expected Div/Yr/Mo`, and `Current Div Contrib
  %`; `apply_allocation()` adds the `New-*` counterparts for a proposed $
  amount split across per-symbol %s, buying at each symbol's own live
  price; `sector_breakdown()` groups by sector/asset class.
- **`core/db.py` additions**: `rebalance_plans`/`rebalance_plan_items`
  tables (in the same `portfolio.db`, so System Backup already covers
  them) persist your in-progress plan across visits -- amount, per-stock
  %, and which rows you've ticked Bought. Auto-completes and clears once
  every row is ticked; a "Reset plan" button can abandon it early.
- **`app_pages/rebalance.py`** (new page, Tools nav): a Summary section
  (existing-vs-new pies for basket composition and sector mix), an
  Amount-to-invest input, `% allocated`/`% remaining` and KPI numbers
  (Expected Div/Mo, Unrealized %, blended dividend yield), and an
  editable per-stock table (`% Reinvest`, `Invest $`, `Div Contrib %`/`New
  Contrib %`, and a `Bought?` reminder checkbox) with a "Save changes"
  button.
- Two real bugs were found and fixed during your own live testing: the
  table's row position/scroll was resetting on every `%` edit (fixed by
  freezing the table's data until Save, instead of rebuilding it on every
  keystroke), and saving a `%` edit alone (without also touching
  `Bought?`) sometimes didn't take effect (fixed by wrapping the table
  and Save button in a real `st.form`, Streamlit's own mechanism for
  reliably capturing an in-progress, not-yet-committed edit).
- Small unrelated fix along the way: the login page now submits on Enter,
  not just on clicking "Log in."
- Verified against your real 26 dividend holdings throughout, including a
  real-data sanity check before any UI existed. Full test suite:
  217/217 passing (28 new across `tests/test_rebalance.py` and
  `tests/test_db.py`).

## System Backup (v2.3): manual, on-demand safety net for your live data

Adds a **System Backup** page (Tools nav) for the two files most at risk
from an accident -- `data/portfolio.db` and the official Statement
workbook -- pulled forward ahead of Rebalance/Reallocate Investment
(shifted to v2.4) at the user's own priority call, right after discarding
and restarting the Rebalance build once already this session.

- **`core/version.py`** (new): `current_app_version()` derives a version
  label from the current git branch (e.g. `v2.3-system-backup` ->
  `v2.3`), falling back to the nearest tag, then `"unknown"` -- never
  hand-maintained, so it can't go stale. Also shown at the bottom of the
  sidebar on every page.
- **`core/backup.py`** (new): `backup_database()` uses SQLite's own
  online-backup API (not a raw file copy) reading the live db read-only,
  guaranteeing a consistent snapshot; `backup_statement_file()` matches
  the official Statement xlsx by glob pattern (not a hardcoded filename),
  since that file is periodically replaced with a new date-range name.
  Both embed the version label and a timestamp in the resulting filename;
  an optional free-text note is recorded in a `manifest.json` sidecar,
  not the filename itself. `delete_backup()` removes a file and its note
  together.
- **`app_pages/backup.py`** (new page, Tools nav): current-status section,
  two backup buttons each with an optional note field, and a backup-
  history table (All/Database/Statement filter) where every row carries
  its own Delete-with-confirm popover -- the same pattern
  `record_trade.py` already uses for deleting a logged trade.
  `data/backups/` is `.gitignore`'d immediately.
- Verified against the real `data/portfolio.db` and Statement file
  throughout: a database backup reproduced identical row counts (902
  trades, 895 dividends) to the live db; the Statement backup byte-
  matched the source exactly. Full test suite: 189/189 passing (25 new
  across `tests/test_version.py` and `tests/test_backup.py`).

## Monitor Stocks (v2.2): live market data for every current holding

Adds a **Monitor Stocks** page (Overview nav, alongside Dashboard) showing
every currently-held symbol in one table, filterable by Category (from
v2.1), enriched with live data from `yfinance` -- this project's first
non-Claude external network call.

- **`core/market_data.py`** (new): `fetch_stock_profile()` batches
  Description, Sector/Industry, Beta, Quote Type, and a 90-*calendar*-day
  price history per symbol (explicit `start`/`end` dates -- yfinance's
  `period="90d"` shorthand actually returns 90 *trading* days, ~131
  calendar days, confirmed by direct comparison). ETF fallbacks for two
  equity-only concepts yfinance otherwise leaves blank: Sector/Industry
  falls back to `fundFamily`/`category`; Beta falls back to `beta3Year`
  (confirmed to exactly match finviz.com's own displayed ETF Beta).
  Dividend figures (`Dividend Per Year`, `Dividend Yield %`, `Dividend
  Frequency`) are computed from `Ticker.dividends`' actual payout history
  rather than yfinance's `dividendRate` field, which is blank/$0 for ETFs
  despite real payouts. A bad/unresolvable symbol gets a NaN row rather
  than aborting the whole batch.
- **`app_pages/monitor_stocks.py`** (new): merges live holdings, Category,
  and market data; a **Refresh now** button + **Last refreshed** timestamp
  control the 5-minute cache. Per-symbol columns include Total Market
  Value, Unrealized/Unrealized %, Expected Div per Year/Month (net of the
  15% Thai withholding tax, matching Dashboard's own Dividends KPI
  convention), and Div Return Contribution % (applies the user's own
  Σ(wi × ri) portfolio-return formula to dividends, weighted by each
  symbol's share within its own category). A **Category Summary** KPI-card
  row (Holdings, Total Cost, Total Market Value, Unrealized %, Total
  Div/Yr, Total Div/Mth, Expected Div Return %) covers All/Others/
  Dividend/Growth at a glance, with resolved-symbols-only aggregation so
  one unresolvable holding can't produce a nonsensical percentage. Two
  pie charts (by Symbol, by blended Sector/Asset Class). Column labels
  abbreviated with full names kept as hover tooltips once the table grew
  past 20 columns.
- Verified against all 52 real current holdings throughout: ETF
  Sector/Industry blank count dropped from 28 to 1 of 52, Beta blank from
  29 to 2; every derived figure cross-checked by independent
  reconstruction (e.g. `Quantity x Avg Cost == Cost Basis` for all 52
  rows). Full test suite: 164/164 passing (16 new in
  `tests/test_market_data.py`).

## Allocation Type (v2.1): classify each symbol as Dividend or Growth

Adds symbol-level tagging to the "Tools" nav section, matching how the user
already tracks two parallel portfolios (Dividend / Growth) in a personal
Excel workbook. Tagging only -- no target-%/rebalance math yet, that's a
separately-deferred future feature this lays the groundwork for.

- **`core/db.py`**: new `symbol_types` table (`symbol` PK, `allocation_type`
  CHECK-constrained to `'Dividend'`/`'Growth'` -- `'Others'` is deliberately
  never a stored value) + `set_symbol_type`/`clear_symbol_type`/
  `fetch_symbol_types`. The fetch starts from every distinct symbol in
  `trades` (not just symbols someone has tagged), left-joins the type table,
  and fills missing rows with `"Others"` -- so a symbol that's been fully
  bought and sold (44 of 96 real symbols today) still shows up, not just
  current holdings.
- **`app_pages/allocation_type.py`** (new page): a `st.data_editor` grid
  covering every traded symbol, with two ways to classify -- bulk
  checkbox-select + "Set N selected to Dividend/Growth/Others" buttons for
  fast batch work, or edit a row's dropdown directly and click "Save
  dropdown changes" for one-off tweaks. A type filter (All/Others/Dividend/
  Growth) and a "Showing N of M" row count help work through a large
  backlog.
- **`app_pages/record_trade.py`**: an inline `Allocation Type` selectbox
  appears only when the symbol being saved has never appeared in `trades`
  before -- not merely "still Others" -- so the one-time bulk catch-up is
  never re-triggered on a symbol's later trades. Optional, defaults to
  Others, save proceeds either way.
- **`app_pages/dashboard.py`**: By Symbol tab gets an `Allocation Type`
  column; a new Dividend/Growth/Others metric row (Market Value + % of
  holdings) sits under the existing "Current Allocation" pie chart.
- Verified against real data: 96 traded symbols, all correctly defaulting
  to Others before any tagging; after live use, 43 Dividend / 29 Growth /
  23 Others, with the Dashboard's value-weighted breakdown (88.2% / 11.0% /
  0.7%) closely tracking the real Excel's own 87.1%/12.9% actual split.

## Reconciliation (v2): verify live-logged activity against each new official statement

Adds a **Reconciliation** page (new "Tools" nav section) that closes the
loop v1 opened: once a new official xlsx statement arrives, everything
logged live through Record Trade/Record Dividend up to that point needs
checking against it, not just trusted. Uses the `reconciled_month` schema
column that's existed since v1's Step 2 but was never read or written
until now.

- **`core/reconciliation.py`**: pure matching logic, no Streamlit/DB
  dependency. Trades match on `(Trade Date, Symbol, Quantity, Price)`;
  dividends match on the xlsx's grouped gross+withholding sum; interest
  matches on `(Trade Date, Net Amt)` only, deliberately ignoring xlsx
  Symbol since the seed script always blanks it. A shared duplicate-safe
  pairing helper (`_pair_1to1`) stops same-key duplicates on one side from
  fanning out and over-matching the other side.
- **Three sections on the Reconciliation page**: "Ready to confirm"
  (matched, grouped by statement month, bulk or per-month "Mark
  reconciled"), "Needs review" (logged rows with no xlsx match -- fix is
  delete-and-re-enter, same correction pattern as everywhere else in this
  app), and "Official activity not yet logged" (xlsx rows never logged at
  all -- arguably the highest-value check, since nothing else in the app
  would ever surface this).
- **`core/db.py`**: `fetch_unreconciled_trades`/`_dividends` (candidates:
  `<= cutoff` and not yet reconciled), `mark_reconciled`/`_bulk` (one
  transaction per statement month, since a bulk "mark all" can span dozens
  of months on a first run).
- Verified against this account's real broker slips/receipts (`labs/`) --
  the matching definitions line up exactly with the actual Gross/Withholding
  dividend split, fee-netting formula, and whole-share/fractional-share
  trade-leg splitting already documented in v1.
- First real run against this account's history: 902/902 trades and
  895/895 dividend+interest rows matched cleanly, 0 rows needing review, 0
  gaps -- confirming the audited xlsx and the live-logged data have agreed
  the whole time.

## Unified Portfolio Web App (v1): record trades and dividends, don't just view them

Adds a write path on top of the previously read-only dashboard, so new
activity no longer needs re-typing into a separate Excel workbook between
official broker statements.

- **Login gate**: a single shared password (salted SHA-256, `auth.py`)
  guards every page, including the Dashboard -- Streamlit binds to
  `0.0.0.0` by default, so this was a real, current exposure, not a
  hypothetical.
- **Persistent storage**: `data/portfolio.db` (SQLite, `db.py`), seeded once
  from the existing audited xlsx (`scripts/seed_from_xlsx.py`) so FIFO
  lot-matching and dividend continuity work from day one.
- **Multi-page shell**: `dashboard_app.py` is now a thin `st.navigation`
  router; the dashboard body moved to `app_pages/dashboard.py`.
- **Dashboard blending**: KPIs blend the audited xlsx (up to the last
  official statement) with a live FIFO recompute of anything logged since --
  see `docs/METHODOLOGY.md` for the full FIFO-vs-average-cost writeup. A new
  "Since Last Statement" panel shows what's been logged and the Realized
  P/L it produced, per row.
- **Record Trade page**: Upload Slip (Claude vision API parses a Dime!
  trade confirmation screenshot into an editable confirm form) and Manual
  Entry, both writing to the same trade record. Shows the current FIFO
  position and a live estimated Realized P/L as a sell is typed, before
  it's saved. Blocks saving a sell that exceeds the current position behind
  an explicit confirmation checkbox. Symbol is a searchable dropdown sourced
  from trade history, with a free-text fallback for a genuinely new symbol.
  Delete (with a confirmation popover) for mistakes -- editing is delete +
  re-enter, not in-place.
- **Record Dividend page**: a bulk entry grid (several rows in one sitting)
  taking Gross Amount + Withholding Tax as the two separate numbers Dime!
  itself shows, computing Net automatically -- deliberately not an assumed
  flat 15%, since Capital Distribution rows have no withholding line in the
  real data. A Recent list (with the same delete-with-confirm pattern) and a
  Matrix view (symbols x months, full history, with row/column totals).
- **`requirements.txt`** added, pinning all direct dependencies including
  the new `anthropic` SDK.

## Dashboard KPI clarity pass

- **Total Fees tooltip**: clarifies that the figure is the Fees sheet *plus*
  Transactions' Commission column, since the Fees tab table only shows the
  former (a real point of confusion when cross-checking against the raw
  tables).
- **Split "Dividends + Interest" into two KPIs**: Dividends (net of the 15%
  Thai withholding tax) and Interest, each with their own tooltip. Interest
  is genuinely $0 for most months in this account's history, so combining it
  with Dividends obscured which one was actually driving the number.
- **Added "Avg. Monthly Dividend"**: Dividends ÷ number of months in the
  selected period, so it stays meaningful across any duration filter.
- **Reorganized the KPI grid into three tiers**, mirroring the source
  statements' own sectioning (Cash/Account Summary vs. Realized Gain/Loss vs.
  Income Summary):
  1. Headline outcomes: Portfolio Value, Net Deposits, Investment Gain/Loss, ROI
  2. Income: Dividends, Avg. Monthly Dividend, Interest
  3. Capital gains/losses & costs: Realized P/L, Unrealized P/L, Total Fees
- **THB reference values**: a sidebar "USD → THB rate" input (adjustable,
  default 33.0) drives a small, unemphasized gray "≈ ฿..." line under every
  dollar KPI. It's a single flat rate applied uniformly -- not historically
  accurate for older months, just a present-day rough reference.

## Prior session: full-history data quality audit

See commit `41002b8` for the underlying data fixes this dashboard reports on:
- Reclassified $22,448.92 in misfiled "Journal Entry(Cash)" rows (Income →
  Deposits & Withdrawals), fixing Net Deposits (tracked).
- Fixed `compute_realized_pl`'s same-day transaction ordering, which had
  overstated MSTY's realized loss by $131.45 (a 2025-12-08 reverse split vs.
  same-day buy conflict).
- Hardened `compute_realized_pl` against unclassified Entry Types (e.g. a
  rights-offering distribution), currently a $0-impact fix.
- Re-verified all 42 months (Jan 2023 - Jun 2026) against source PDFs and
  against the workbook's own Validation sheet: fully clean.
