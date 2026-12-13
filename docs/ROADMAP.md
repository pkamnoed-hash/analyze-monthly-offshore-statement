# Roadmap -- build history and design record

The design record for this project's build history: how and why things were
built the way they were, including the real bugs found along the way. See
`CHANGELOG.md` and `docs/METHODOLOGY.md` for the user-facing changelog and
the calculation/methodology detail respectively -- this document is the
process/design side, not the user-facing side.

This file was originally `docs/V1_PLAN.md`, reconstructed as a permanent
record after the live Claude Code plan file (a planning-session artifact
outside this repo, at `~/.claude/plans/`) was overwritten once by a later,
unrelated planning session. **Lesson learned from that incident**: a Claude
Code plan file is not durable -- it gets overwritten the next time Plan Mode
is used for anything else. Every completed build's plan now lives here
instead, permanently. See `CLAUDE.md` for the reminder to keep doing this.

V1, V2, and V2.1 below are **done**. V1 and V2 are merged into `main`;
V2.1 is built and verified on its own branch (`v2.1-allocation-type`, see
`docs/VERSION_CONTROL.md`), pending merge.

## V1: Record Trade and View

### Context

Before this build, portfolio activity was split across three disconnected
surfaces: the Streamlit dashboard (`analyze monthly offshore statement/`,
read-only, refreshed only when a new broker PDF was manually processed), a
hand-maintained Excel workbook where every trade got re-typed across
multiple sheets, and a design prototype (`personal investment portfolio
tool/`) with good trade-entry UX but no data persistence at all. The user
does DCA (recurring small buys) and wanted one web application that both
*shows* portfolio performance and *records* new activity accurately, without
the multi-sheet manual re-entry.

Confirmed through conversation: one unified app, single portfolio (no
multi-user), trade entry supporting **both** slip-image upload (auto-parsed)
and a manual form, dividend entry as a **quick-entry grid** capturing **net
amount only** at the time this was planned (later revised during Step 6 --
see below). Rebalance planning and formal monthly reconciliation against the
official broker PDF were explicitly deferred to a later phase (v2).

### Workflow overview

End-to-end process, phased. Phase 1 (v1) is what got built; Phase 2 (v2) is
a reconciliation loop discussed but deferred, shown here so the full
lifecycle is visible.

```mermaid
flowchart TD
    subgraph V1["Phase 1 (v1) -- Record and View"]
        direction TB
        A["Trade happens (buy/sell)"] --> B{"Have a slip screenshot?"}
        B -->|Yes| C["Upload Slip page"]
        C --> C2["Vision parse via Claude API"]
        C2 --> C3["Confirm / edit extracted fields"]
        B -->|No| D["Manual Entry form"]
        C3 --> E[("trades table<br/>source = slip")]
        D --> E2[("trades table<br/>source = manual")]

        F["Dividend / interest posts"] --> G["Record Dividend grid<br/>batch entry"]
        G --> H[("dividends table")]

        E --> I[("portfolio.db (SQLite)")]
        E2 --> I
        H --> I

        I --> J["Dashboard"]
        K[("Offshore_Statements.xlsx<br/>official, pre-cutoff")] --> J
        J --> L["Blended KPIs and charts<br/>pre-cutoff: xlsx | post-cutoff: live FIFO"]
    end

    subgraph MO["Monthly, ongoing (existing pipeline -- unchanged)"]
        direction TB
        M["New broker PDF arrives"] --> N["scripts/extract_statement.py"]
        N --> O["scripts/merge_into_workbook.py"]
        O --> P[("xlsx updated<br/>cutoff advances")]
    end

    P -.->|"cutoff moves forward"| K

    subgraph V2["Phase 2 (v2, later) -- Reconciliation"]
        direction TB
        Q["Rows now inside the\nnewly-covered month"] --> R{"Match SQLite row to\nofficial row? (date + symbol\n+ qty + price)"}
        R -->|Match| S["Mark reconciled_month"]
        R -->|No match| T["Flag for review"]
    end

    P --> Q
    I -.->|"rows in newly-covered range"| Q
```

### Build steps (all DONE)

```mermaid
flowchart LR
    S1["Step 1<br/>Login gate"] --> S2["Step 2<br/>Storage + seed"]
    S2 --> S3["Step 3<br/>Multi-page shell +<br/>Dashboard blending"]
    S3 --> S4["Step 4<br/>Record Trade:<br/>Manual Entry"]
    S4 --> S45["Step 4.5<br/>Trade traceability +<br/>position visibility"]
    S45 --> S46["Step 4.6<br/>Live sell Realized<br/>P/L preview"]
    S46 --> S5["Step 5<br/>Record Trade:<br/>Upload Slip"]
    S5 --> S55["Step 5.5<br/>Oversell + delete<br/>confirmation"]
    S55 --> S6["Step 6<br/>Record Dividend:<br/>grid + matrix"]
    S6 --> S7["Step 7<br/>Polish +<br/>full regression"]
    S7 --> S8["Bonus<br/>core/ restructure"]
    S8 -.-> V2["v2 (separate round)<br/>Reconciliation, Rebalance"]
```

**Step 1 — Login gate. DONE.** `auth.py` (salted SHA-256, `hmac.compare_digest`)
+ a password gate wrapping `dashboard_app.py` -- nothing renders until it
passes. Validated: wrong password blocks with an error, correct password
reveals the dashboard, a new session requires logging in again. Added a
**Log out** button -- a real gap found during testing.

**Step 2 — Persistent storage + historical seed. DONE.** `db.py` +
`scripts/seed_from_xlsx.py`. Validated against real data: seeded 902 trade
rows and 895 dividend/interest rows, exact match to the xlsx's own counts;
re-running without `--force` correctly no-ops.

**Step 3 — Multi-page shell + Dashboard blending. DONE.** `app_pages/dashboard.py`
(router split out of `dashboard_app.py`), `compute_fifo_realized_pl`/
`blended_realized_pl`/`blended_dividends` added to `calculations.py`.
Validated against real data: with zero live trades logged, blended KPIs
matched the pre-blend values exactly.

**Step 4 — Record Trade: Manual Entry. DONE**, plus two things found
necessary from real testing:
- **Delete** capability for manual/slip-sourced trades, seed rows never
  shown/deletable. Editing a mistake is delete + re-enter, not in-place.
- **Duration-filter bug, found and fixed**: the dashboard's date-range
  filter was capped at the last official statement month, silently
  excluding any live trade/dividend dated after it from KPI calculations.
  Fixed via a `data_end` extended upper bound; Portfolio Value/Unrealized
  P/L/Holdings correctly continue to stay pinned to the last official
  statement regardless.

**Step 4.5 — Trade traceability & position visibility. DONE.** Two gaps
raised from live testing: show *why* a KPI changed (per-trade Realized P/L,
not just an aggregate), and show current holding + average cost for a
symbol while entering a new trade against it. `_run_fifo` factored out as a
shared internal helper so `compute_fifo_realized_pl` and the new
`compute_current_positions` don't duplicate lot-tracking logic. Validated
against real NVDY data: a test sell of 10 shares at $25 (above the $18.54
blended average) correctly showed a **-$6.93** loss, because FIFO drew from
a specific 2024 lot costing $25.69/share.

**Step 4.6 — Live sell Realized P/L preview. DONE.** `estimate_sell_realized_pl()`
simulates a FIFO sell against the current lot book (commission excluded,
not yet known at preview time) and shows it live as Quantity/Price are
typed -- Side/Symbol/Quantity/Price all moved outside `st.form(...)` so
they're reactive. Verified the live preview matches the actual recorded
result exactly (both -$6.93) before commission.

**Step 5 — Record Trade: Upload Slip. DONE.** `slip_parser.py` (Claude
vision, `claude-opus-5`, JSON-schema-constrained structured output) + an
Upload Slip tab in `app_pages/record_trade.py`. Symbol/Side/Quantity/Price
moved to sit above both tabs, shared -- parsing a slip pre-fills them via
`session_state` through an `on_click` callback (writing to a widget's
session_state *after* it's already been instantiated in the same script run
raises `StreamlitAPIException` -- hit and fixed during real testing).
Validated against the real slip images in `labs/`: both parsed exactly
right field-for-field (buy: NVDY, 7.3969607 sh @ $12.14, $0.13 commission,
$0.0092 VAT, Market Order, matching Order ID; sell: PFRL, 14 sh @ $49.28,
$1.04 commission, $0.03 reserved fee, $1.04 rebate -- net commission $0.03
exactly reproducing the slip's own $689.95 Total Credit). Two real bugs
found and fixed: (1) the schema didn't allow `trade_date` to be null, so a
slip with its date section cropped out of frame returned `""` and crashed
`pd.to_datetime()` -- fixed by making it nullable, falling back to today
(editable); (2) numeric prefill fields crashed on `float(None)` for fields a
buy slip genuinely doesn't show -- `prefill.get(key, 0.0)` only substitutes
the default when the key is *missing*, not when it's explicitly `None`, so
switched to `prefill.get(key) or 0.0`.

**Step 5.5 — Oversell confirmation + delete confirmation. DONE.** (1)
Selling more than the current FIFO position holds shows a warning *and*
requires an explicit checkbox (keyed per symbol+quantity, so confirming one
oversell never silently carries over to a different one) before
`render_trade_form` lets the save through -- applies identically to Upload
Slip and Manual Entry, since both call the same function. (2) Deleting a row
in Recent Trades opens a small `st.popover` confirmation ("Delete this
... ?" + a "Yes, delete" button) instead of deleting on the first click.

**Step 6 — Record Dividend: grid + matrix. DONE.** `app_pages/record_dividend.py`
-- entry grid, Recent list (manual-only, matching Record Trade's
convention), Matrix view (full history incl. seed, symbols x months via
`pivot_table` with margins). `db.delete_dividend(id)` added to mirror
`delete_trade`. Changed from the original design based on real usage:
- **Gross Amount + Withholding Tax, not a single Net Amount field.** Dime!'s
  activity feed shows a dividend as two separate line items (e.g. "Dividend
  HDV: 2.45 USD" and "Dividend Withholding Tax HDV: -0.36 USD") which the
  user was previously subtracting by hand in Excel. The grid takes both real
  numbers directly and computes Net = Gross - Withholding silently at save
  time -- deliberately *not* an assumed flat 15%, since Capital Distribution
  rows have no withholding line at all in the real data (confirmed from the
  user's own `labs/dividend receipt.JPEG`). `round(..., 2)` avoids binary
  float noise (2.45-0.36 != 2.09 exactly) leaking into stored data.
- **Symbol is required unless Entry Type is Interest.** A real gap found
  from testing: nothing stopped saving a Dividend row with a blank Symbol.
  Now blocked with a clear per-row error at save time.
- **Symbol autocomplete** via `SelectboxColumn`, sourced from trade history
  (a dividend can't happen before the stock was bought) -- a hard-constrained
  dropdown (no free-text escape hatch in this Streamlit version), unlike
  Record Trade's Symbol field below.
- **Delete-with-confirm**, matching Record Trade's `st.popover` pattern.

Also revisited on **Record Trade** while working through the same request:
- **Symbol** changed from `st.text_input` to `st.selectbox(..., accept_new_options=True)`
  -- sourced from trade history too, but *with* a free-text escape hatch
  (unavailable on the grid's `SelectboxColumn`), so a genuinely new symbol
  can still be typed.
- **Quantity/Executed Price and all four fee fields** default to blank
  (`value=None` + placeholder) instead of a pre-filled "0.0000" -- typing a
  real value no longer requires backspacing the default first. A parsed
  slip's real prefilled values (even a genuine $0.00) still show pre-filled,
  since those are meant to be reviewed, not retyped.

**Step 7 — Polish + full regression. DONE.** `requirements.txt` created
(pins streamlit, pandas, openpyxl, plotly, anthropic, pdfplumber, pytest);
`docs/METHODOLOGY.md` extended with the FIFO/blending and Record
Trade/Record Dividend methodology sections; `CHANGELOG.md` extended; full
`pytest` suite green; manual walkthrough covered piecemeal across the whole
build via live user testing rather than one final cold pass, plus a direct
SQLite persistence check (confirmed real entries survived ~16+ server
restarts across the session).

**Bonus, post-Step-7 — `core/` restructure.** Grouped `auth.py`,
`calculations.py`, `db.py`, `slip_parser.py` into a `core/` package (with
`dashboard_app.py` staying at the root as the Streamlit entry point);
untracked a generated audit-report artifact (`scripts/full_history_check.json`);
removed two stale log files. Surfaced two real, unrelated latent bugs via
post-move testing (not caused by the move's import-line changes themselves):
- `db.py`'s `DB_PATH` was computed relative to its own file location, which
  silently pointed at a *new, empty* database once `db.py` moved a directory
  deeper -- the app was reading/writing `core/data/portfolio.db` for one
  restart cycle before this was caught and fixed. No real data was lost
  (`data/portfolio.db` was never touched). Fixed by resolving from a proper
  `PROJECT_ROOT` two levels up; added a regression test.
- `compute_fifo_realized_pl`'s output columns (all of them, not just `id`)
  come back as `dtype=object` when there are zero realized rows, because
  `pd.DataFrame([], columns=[...])` can't infer types from no data -- this
  is what actually caused both the reported merge error and the `.dt`
  accessor crash (both were downstream symptoms of the empty-decoy-database
  bug above, not independent issues). `id` is now explicitly cast to
  `float64` regardless, since a genuinely empty result (e.g. an account with
  no sells yet) is a real, reachable state worth being robust to.

### Storage schema

SQLite file: `data/portfolio.db` (`core/db.py`, no Streamlit import, every
function accepts an optional injected `conn` for testing).

```sql
CREATE TABLE trades (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    trade_date    TEXT NOT NULL,                        -- ISO 'YYYY-MM-DD'
    entry_type    TEXT NOT NULL DEFAULT 'Trade Entry',
    side          TEXT,                                   -- 'buy' | 'sell'
    symbol        TEXT NOT NULL,
    description   TEXT,
    quantity      REAL NOT NULL,                          -- SIGNED: +buy, -sell
    price         REAL,
    amount        REAL,                                   -- SIGNED gross (qty*price)
    commission    REAL,                                   -- NET fee total
    vat           REAL, reserved_fee REAL, fee_rebate REAL,
    order_id      TEXT, order_type TEXT,
    source        TEXT NOT NULL DEFAULT 'manual',          -- 'seed' | 'manual' | 'slip'
    reconciled_month TEXT,                                 -- set by V2 Reconciliation, see below
    notes         TEXT,
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE dividends (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    trade_date  TEXT NOT NULL,
    symbol      TEXT,                                     -- NULL for Interest rows
    entry_type  TEXT NOT NULL CHECK(entry_type IN ('Dividend','Interest','Capital Distribution')),
    net_amount  REAL NOT NULL,
    source      TEXT NOT NULL DEFAULT 'manual',            -- 'seed' | 'manual'
    reconciled_month TEXT,                                 -- set by V2 Reconciliation, see below
    notes       TEXT,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
```

### Average-cost vs. FIFO -- decision

`compute_realized_pl` stays **untouched** for the frozen historical xlsx
data (already audited, documented, reconciled -- don't move numbers that
have already been checked). `compute_fifo_realized_pl` is used for
everything flowing through SQLite (seed + live), since per-trade
granularity now exists to track specific lots the way the broker actually
does. See `docs/METHODOLOGY.md` for the full writeup, including why a sell
above average cost can still realize a loss.

### File/module structure (as of end of V1)

```
analyze monthly offshore statement/
├── dashboard_app.py          # thin router (st.navigation) -- entry point, stays at root
├── core/                     # added post-Step-7 (see "Bonus" above)
│   ├── __init__.py
│   ├── auth.py                 # password hash/verify, no streamlit import
│   ├── calculations.py         # FIFO + average-cost realized P/L, blending, ROI
│   ├── db.py                   # SQLite schema, CRUD, no streamlit import
│   └── slip_parser.py          # Claude vision call + field mapping, no streamlit import
├── app_pages/
│   ├── dashboard.py
│   ├── record_trade.py
│   └── record_dividend.py
├── data/
│   ├── Offshore_Statements_2023-01_to_2026-06.xlsx   # unchanged, official source
│   └── portfolio.db
├── scripts/
│   └── seed_from_xlsx.py       # one-time import of xlsx Transactions/Income into SQLite
├── tests/
│   ├── test_calculations.py
│   ├── test_db.py
│   ├── test_slip_parser.py     # never touches the real API -- injected fake client
│   └── test_auth.py
├── requirements.txt
├── .streamlit/secrets.toml     # ANTHROPIC_API_KEY, APP_PASSWORD_SALT, APP_PASSWORD_HASH (gitignored)
└── docs/
    ├── METHODOLOGY.md          # calculation/KPI reasoning
    └── ROADMAP.md               # this file (then named V1_PLAN.md)
```

See "V2: Reconciliation" below for what was added on top of this structure.

## V2: Reconciliation

### Context

V1 (above) blends two sources at a `cutoff` date: the audited xlsx statement
for anything `<= cutoff`, live SQLite FIFO for anything after. Each time the
xlsx gets manually updated with a new month (that update process itself is
unchanged and out of scope here), the cutoff advances, and some SQLite rows
that were previously "live/after cutoff" now fall inside the newly-official
period. This feature verifies each such row actually matches an official
xlsx row -- proving the live entry was accurate -- and marks it via the
`reconciled_month` column (present in both `trades` and `dividends` schemas
since Step 2, but never read or written by any code until now). Rows that
don't match get flagged for manual review instead of silently ignored.

Scope: self-contained to matching SQLite against whatever xlsx is currently
live -- **does not** touch `scripts/reconcile.py` or
`scripts/merge_into_workbook.py` (both confirmed broken/one-off during
research, a separate concern). Shipped as a new **Reconciliation** page
under a new "Tools" nav section, filling the placeholder left in V1's
`dashboard_app.py`.

### Research findings (verified against real data, not assumed)

- **No unique ID exists on the xlsx side for trades.** The only usable key
  is `(Trade Date, Symbol, Quantity, Price)` -- empirically unique across
  all 902 historical rows, but same-day/same-symbol/same-price legs with
  *different* quantities are real (whole-share + fractional-share fills), so
  treat this as best-effort 1:1 pairing per `(date, symbol)` bucket, not a
  guaranteed lookup. **Exact match only, no fuzzy/tolerance matching** --
  except two *bounded* precision alignments that are really "match what the
  UI can produce," not fuzziness: round Quantity to 6dp (Record Trade's
  `number_input` format caps entry there; xlsx carries up to 9dp) and Price
  to 4dp before comparing.
- **Every real xlsx dividend is two Income rows** sharing `(Trade Date,
  Symbol)` -- a `Dividends` row (gross) and a `Div. Adj(NRA Withheld)` row
  (tax, negative). Must match against the **grouped sum**, exactly mirroring
  `scripts/seed_from_xlsx.py::build_dividend_rows()`. Round `Net Amt` to 2dp
  on both sides (unrounded float noise already sits in seeded data).
- **Interest correction**: real xlsx `Credit/Margin Interest` rows *do* have
  a real Symbol (e.g. `SHV`, `SGOV`) -- but `seed_from_xlsx.py` hardcodes
  `symbol=None` on the SQLite side regardless. Interest matching must ignore
  the xlsx Symbol column entirely and key on `(Trade Date, round(Net Amt,2))`
  only, mirroring the seed script's actual behavior, not the literal xlsx
  data. Same-day multi-symbol interest postings are real (e.g. `2024-04-05`:
  SGOV 0.14 + SHV 0.72, two separate un-summed SQLite rows) -- pair
  positionally, don't group/sum.
- **Entry-type vocabulary is never normalized** between xlsx (`Dividends`/
  `Div. Adj(NRA Withheld)`/`Credit/Margin Interest`) and SQLite (`Dividend`/
  `Interest`/`Capital Distribution`, CHECK-constrained) -- match dividends on
  `(date, symbol, amount)` only, never on entry_type, per the same
  "widen filters at the consumption site" convention
  `calculations.py::blended_dividends` already documents.
- **`pd.merge` treats NaN as equal on join keys** -- relevant because one
  real seed trade (a rights distribution) has `Price=NaN` on both sides.
  Verified working correctly with no special-casing.
- **First run surfaces the full history, not a trickle**: `reconciled_month`
  had never been written before this feature, so the first run found all
  902/902 trades and 895/895 dividend+interest rows unreconciled. The UI is
  designed for "confirm ~900 rows grouped by month," not "review a handful."

### Implementation

**`core/reconciliation.py`** -- pure logic, no Streamlit import, no `conn`
param (DataFrame-in/DataFrame-out except the xlsx loader):

- `load_xlsx_for_reconciliation(path)` -- loads Summary/Transactions/Income,
  parses Trade Date, computes `cutoff` the same way `app_pages/dashboard.py`
  does inline (`Summary["Month"].max() + MonthEnd(0)`) -- a second
  independent loader, same precedent as `seed_from_xlsx.py`'s own loader.
- `_pair_1to1(left, right, key_cols)` -- generic duplicate-safe 1:1 pairing
  via a shared `groupby(..., dropna=False).cumcount()` rank folded into the
  join key, used by every matcher below so a duplicate on one side without a
  duplicate counterpart on the other is correctly left unmatched rather than
  fanning out to match twice. `dropna=False` matters: a NaN-valued key
  column (the rights-distribution Price) still needs a real per-row rank,
  not every NaN-key row collapsing into one group.
- `match_trades(sqlite_trades, xlsx_transactions)` -- key: exact
  `(Trade Date, Symbol, round(Quantity,6), round(Price,4))`. xlsx side
  filtered to `Symbol.notna()` first.
- `match_dividend_rows` / `match_interest_rows` / `match_dividends` -- the
  non-Interest and Interest-only matchers described in Research findings
  above, concatenated by `match_dividends` (`entry_type` is a strict
  two-way partition, covers every input row once).
- `unmatched_xlsx_trades` / `unmatched_xlsx_income` -- the reverse
  direction: xlsx rows with no SQLite counterpart at all (official activity
  never logged). Both take the **full** trades/dividends table, not just
  unreconciled candidates -- otherwise a row a prior run already reconciled
  looks like a fresh gap. `since` optionally scopes to `Trade Date >= since`
  for speed.

**`core/db.py`** additions -- `fetch_unreconciled_trades`/`_dividends`
(candidates: `<= cutoff` and `reconciled_month IS NULL`),
`mark_reconciled`/`_bulk` (`table` validated against a fixed allowlist since
table names can't be parameterized via `?`; `month` is the xlsx statement
month the row matched against, not the cutoff date; bulk version is one
transaction, executemany + single commit, rollback on failure).

**`app_pages/reconciliation.py`** -- new page, five things on it:

1. Title + caption stating the cutoff date and what it means.
2. Fetches candidates, runs `match_trades`/`match_dividends` against the
   loaded xlsx.
3. **"Ready to confirm"** (matched rows) -- `st.metric` totals, grouped by
   `xlsx_month` into `st.expander`s (required at ~900-row first-run scale),
   a "Mark all N as reconciled" button behind an `st.popover` confirm, plus
   a smaller per-month "Mark just this month" button for steady-state use.
4. **"Needs review"** (unmatched SQLite rows) -- plain read-only table, no
   action buttons. Fix path is delete-and-re-enter in Record
   Trade/Record Dividend, matching this app's established
   mistake-correction model (see "Deferred / future" below for one gap this
   surfaced).
5. **"Official activity not yet logged"** (unmatched xlsx rows) -- defaults
   to the newest statement month only for speed, checkbox to scan full
   history. Read-only, informational. Arguably the highest-value check in
   the whole feature, since a never-logged entry has no other surface in
   the app that would ever mention it.

Nav wiring in `dashboard_app.py`: the "Tools" section placeholder left in V1
became `"Tools": [st.Page("app_pages/reconciliation.py", title="Reconciliation")]`.

### Edge cases (all explicitly handled)

| Case | Handling |
|---|---|
| Row never matched | Left-joins preserve every input row; unmatched ones surface with a `reason`, never dropped |
| Duplicate entries on either side | `_pair_1to1`'s per-key rank enforces strict 1:1; excess duplicates flagged unmatched |
| Already-reconciled rows reprocessed | Prevented structurally by the `reconciled_month IS NULL` filter in `fetch_unreconciled_*` |
| Capital Distribution (no xlsx vocabulary) | Matched on (date, symbol, amount) only, entry_type never part of the key |
| Interest Symbol mismatch | xlsx Symbol ignored entirely, matches seed script's actual (not literal-data) behavior |
| Same-day multi-symbol interest | Positional pairing, not grouped/summed |
| First-run ~900-row backlog | Grouped-by-month UI + bulk action, designed for from the start |
| Unmatched-xlsx false positives | `unmatched_xlsx_*` require the *full* table, not unreconciled-only candidates |
| Float precision | Quantity 6dp / Price 4dp (matches UI input ceilings) / dividend amounts 2dp |
| NaN price (rights distribution) | Works via `pd.merge`'s NaN-equality |

### Operational notes -- database/Excel effects and the cutoff relationship

**Effect on database vs. Excel**: the only function in this feature that
writes anything is `mark_reconciled_bulk()`, and it only ever sets
`reconciled_month` on existing rows -- never deletes a row or changes any
financial figure. The xlsx is never written to, under any button, ever --
every function only reads it. The write goes straight to the SQLite file on
disk (not session state), so it survives page refresh/`st.rerun()`/server
restart; only an explicit `reconciled_month = NULL` update or a restored
file backup undoes it.

**Relation between `cutoff` and reconciliation**: the Dashboard blends at
`cutoff` (`<= cutoff` = official xlsx figures, `> cutoff` = live SQLite data
in the "Since Last Statement" panel). Reconciliation only ever looks at
`<= cutoff` rows not yet reconciled. Rows in "Since Last Statement" are
**not** reconciliation candidates yet -- they only become candidates once
the xlsx is updated with a new statement and `cutoff` advances past their
date. This is also why the first-ever run has a large backlog:
`reconciled_month` was never written before this feature existed, so all
seeded history through the cutoff counted as "unverified" even though it
was correct. Going forward, each new statement only adds the small batch
logged live since the previous one.

**If a reviewed row turns out to be wrong**: this app has no in-place edit,
by design -- the fix is always delete-then-re-enter on the page that owns
it (Record Trade for trades, Record Dividend for dividends/interest,
"Recent list" view). `reconciled_month` does not lock or protect a row from
that delete button.

### Reconciliation flow diagram

```mermaid
flowchart TD
    A[Broker issues new monthly statement] --> B[xlsx file updated with new month]
    B --> C["cutoff advances to the new<br/>statement's month-end date"]

    D["Trade / dividend logged live<br/>(Record Trade / Record Dividend)"] --> E[("SQLite row saved<br/>reconciled_month = NULL")]

    C --> F{"Row date on or before<br/>the current cutoff?"}
    E --> F
    F -->|No| G["Not a candidate yet --<br/>shown in Dashboard's<br/>'Since Last Statement' panel"]
    G -.->|waits for the next statement| F

    F -->|"Yes, not yet reconciled"| H["Reconciliation page:<br/>fetched as a candidate"]
    H --> I{"match_trades / match_dividends:<br/>exact xlsx counterpart found?"}

    I -->|Yes| J["Ready to confirm"]
    J --> K["User clicks<br/>'Mark as reconciled'"]
    K --> L[("reconciled_month set --<br/>cleared from candidates")]

    I -->|No| M["Needs review"]
    M --> N["Delete the row<br/>(Record Trade / Record Dividend)"]
    N --> O["Re-enter it correctly"]
    O --> E

    C --> P["unmatched_xlsx_trades / _income:<br/>scan xlsx rows for the period"]
    P --> Q{"Any SQLite row at all<br/>(reconciled or not) matches?"}
    Q -->|No| R["Official activity<br/>not yet logged"]
    R --> S["Log it fresh via<br/>Record Trade / Record Dividend"]
    S --> E
    Q -->|Yes| T["Already covered --<br/>no action needed"]
```

### Testing

`tests/test_reconciliation.py` -- synthetic-DataFrame style matching
`tests/test_calculations.py`: exact-match happy path, no-match, price/
quantity mismatch (no tolerance), same-day different-quantity legs, duplicate
handling, `Symbol.notna()` filtering, 6dp/4dp precision, NaN-price
regression, grouped dividend sum matching, Capital Distribution vocabulary
mismatch, interest ignoring xlsx Symbol, same-day multi-interest positional
pairing, unmatched-xlsx-row detection, already-reconciled rows not
re-flagged, `since` filtering. Plus `tests/test_db.py` additions for
`fetch_unreconciled_*`/`mark_reconciled*`.

### Verification (results from the real first run)

Against the real `data/portfolio.db`/xlsx: **902/902 trades and 895/895
dividend+interest rows matched**, 0 rows needing review, 0 gaps found --
confirming the audited xlsx and the live-logged data had agreed the whole
time. All four app pages (Dashboard, Record Trade, Record Dividend,
Reconciliation) verified via Streamlit's `AppTest` headless harness with no
exceptions. Full test suite: 140/140 passing.

Matching definitions were independently cross-checked against this
account's real Dime! slip/receipt screenshots in `labs/` (a buy
confirmation, a sell confirmation, a dividend activity receipt) --
confirmed the Gross/Withholding split, the fee-netting formula, and the
whole-share/fractional-share leg pattern all match exactly what this
feature expects.

## V2.1: Symbol Allocation Type

### Context

The user manually tracks two parallel portfolios in a personal Excel
workbook (`labs/วางแผนการเงิน_Financial Planning v1.0 (20260706bk).xlsx`): a
`4.2.dividend (chaii)` sheet (income-focused holdings -- bond ETFs,
covered-call ETFs: SHV, SGOV, VRIG, PFRL, ICLO, FLTR, JAAA, GOOY, QYLD,
KLIP, RYLD) and a `4.2.growth (chaii)` sheet (capital-appreciation stocks:
KO, PLTR, TSM, ARM, NDAQ, RKLB, AIQ, and others). A symbol lives in exactly
one sheet -- that sheet membership *is* the allocation type. A third sheet
(`4.4.sum (chaii)`) computes a full target-allocation tracker on top of
this tagging (e.g. Dividend 87.1% actual vs. 80% target) -- that's the
**Rebalance planner** already named-but-deferred below; this version is
just the tagging foundation it will eventually need.

Scoped, through conversation, to exactly three things: **just the tagging**
(no target-%/rebalance math yet), **one tag per symbol** (not per trade --
matches how the Excel sheets themselves work), and **three buckets --
Dividend, Growth, Others** -- where Others is a catch-all default so no
symbol is ever left in a blank/ambiguous state, not a real target-allocation
type itself. Also decided on a **two-track classification** flow: a
one-time bulk catch-up page for symbols that already existed before this
shipped, plus an inline field in Record Trade that only fires on a symbol's
very first-ever trade going forward -- confirmed against real prior art
(`personal investment portfolio tool/NOTES.md`'s "Record box," which has a
Portfolio (Dividend/Growth) field right in trade entry).

### Data model

```sql
CREATE TABLE symbol_types (
    symbol           TEXT PRIMARY KEY,
    allocation_type  TEXT NOT NULL CHECK(allocation_type IN ('Dividend', 'Growth')),
    updated_at       TEXT NOT NULL DEFAULT (datetime('now'))
);
```

No stored "Others" value -- the CHECK constraint only allows the two
*actively chosen* types; absence of a row means "Others," mirroring how
`reconciled_month IS NULL` already means "not yet reconciled" elsewhere in
this schema. Full coverage (every symbol always shows a type, never blank)
is guaranteed at **fetch time** by `db.fetch_symbol_types()`, not by
writing a row for every symbol: it starts from every distinct symbol in
`trades` (not just tagged ones), left-joins `symbol_types`, and fills
missing rows with `"Others"`. This keeps the table small while still
satisfying "every stock always has a visible bucket" -- see
`docs/DATA_MODEL.md` for the full column reference.

### Implementation

**`core/db.py`**: `set_symbol_type`/`clear_symbol_type`/`fetch_symbol_types`
(described above), plus `TestSymbolTypes` in `tests/test_db.py` (9 tests,
including a regression for a fully-sold-out symbol still appearing in the
fetch -- real and common, not hypothetical: 44 of 96 traded symbols today
have net zero position).

**`app_pages/allocation_type.py`** (new page, under Tools nav alongside
Reconciliation): a metric ("N of M symbols still in Others"), a type filter
(`st.radio`: All/Others/Dividend/Growth) with a "Showing N of M" row count,
and a `st.data_editor` grid with two independent input paths -- bulk
checkbox-select + "Set N selected to Dividend/Growth/Others" buttons
(applied immediately), or edit a row's dropdown directly + "Save dropdown
changes" (diffs against prior state, only writes actual changes). The bulk
buttons were added after the first version shipped, in response to real
usage feedback that one-row-at-a-time dropdown editing was too slow for a
~96-symbol backlog.

**`app_pages/record_trade.py`**: `is_new_symbol = bool(symbol) and symbol
not in known_symbols`, computed right after the outer Symbol widget (the
same `known_symbols` list that already drives the Symbol autocomplete --
no new query needed). When true, an `Allocation Type` selectbox appears
(keyed by symbol, so a stale selection can't carry over to a different new
symbol before submitting), defaulting to Others. On save, calls
`db.set_symbol_type(symbol, allocation_type)` only if `is_new_symbol` and a
real choice was made -- leaving it at Others is a no-op, already the
default.

**`app_pages/dashboard.py`**: `symbol_types`/`symbol_type_map` fetched once
near the top (shared per-symbol aggregates section), merged into `by_symbol`
as a new `Allocation Type` display column, plus a Dividend/Growth/Others
`st.metric` row (Market Value + % of holdings) under the existing "Current
Allocation" pie chart -- grouped the same way that chart's data already
supports, just by allocation type instead of by symbol.

### Testing and verification

`tests/test_db.py`'s `TestSymbolTypes`: upsert behavior, the CHECK
constraint rejecting both invalid strings and `"Others"` itself as a stored
value, `clear_symbol_type` removing a row (unknown symbol = no-op), full
coverage including a fully-sold-out symbol, and an empty-database edge case
(caught a real bug -- see below). Full suite: 149/149 passing (9 new).

Verified against real data at every step:
- `fetch_symbol_types()` against the real `data/portfolio.db`: exactly 96
  symbols, all "Others" before any tagging, including sold-out spot-check
  symbols (AEE, BWB, CIBR).
- Allocation Type page: `AppTest` confirms it renders with no exception
  (96 of 96 symbols shown); `AppTest` doesn't support driving `st.data_editor`
  interactively, so the edit-and-save click-through was verified live in the
  browser instead (same pattern as Reconciliation's "Mark all" button).
- Record Trade: `AppTest` confirms the field appears for a genuinely new
  symbol (options `Others`/`Dividend`/`Growth`, default Others) and is
  absent for an existing one -- both directions checked. The full
  save-and-persist round trip hit an `AppTest` limitation (a
  `st.selectbox(accept_new_options=True)` pre-seeded with an out-of-`options`
  value resets to `None` on a second `.run()` call) and was deferred to a
  real-browser check with a throwaway symbol.
- Dashboard: By Symbol table has zero blank/NaN Allocation Type values
  across 95 rows (43 Dividend / 29 Growth / 23 Others after live tagging);
  the value-weighted metric row (88.2% / 11.0% / 0.7%) closely tracks the
  real Excel's own 87.1%/12.9% actual split.
- All 5 pages (Dashboard, Record Trade, Record Dividend, Reconciliation,
  Allocation Type) smoke-tested clean via `AppTest` in one final pass.

**Bug found and fixed**: `pd.DataFrame({"Symbol": []})` built from a plain
empty Python list defaults to `float64` dtype, not `object` -- broke the
merge against `symbol_types`' object-dtype `Symbol` column on an empty
database. Fixed by explicitly constructing `pd.Series(..., dtype="object")`
-- the same empty-collection dtype pitfall already hit twice elsewhere in
this project (see `compute_fifo_realized_pl`'s `id` column, V1's "Bonus"
section above).

## V2.2: Monitor Stocks

### Context

The user wanted one table showing every currently-held symbol, filterable
by Allocation Type (Dividend/Growth/Others, from v2.1), enriched with
**live market data** -- replacing the manual process from their Excel
workbook, where "live" price/change columns were actually frozen
`GOOGLEFINANCE()` values (Excel can't execute Google Sheets functions) plus
HTML-scraping of finviz.com/stockanalysis.com for supplementary fields,
several already broken (`"Loading..."` literal values) in the user's own
source spreadsheet -- the reason a proper free market-data library was used
instead of replicating either approach.

Scoped through conversation: **current holdings only** (not every symbol
ever traded -- a live-price monitor is for what's actually owned today),
and an **incremental column rollout** -- rather than build every column at
once, each addition below was tested with real data and shown in chat
*before* being implemented, then verified against real holdings afterward.
That request-by-request pattern is why this section reads as a sequence of
small, independently-motivated additions rather than one upfront design.

### Data source decision: `yfinance`

Google Finance has no server-usable API outside the Sheets-only
`GOOGLEFINANCE()` formula. Scraping is proven fragile (already broken in
the user's own data). `yfinance` (unofficial Yahoo Finance wrapper, free,
no API key) is the standard Python choice for this. First non-Claude
external network call in this project -- `yfinance==1.5.2` pinned in
`requirements.txt`.

**Market price is kept in-memory only** (`@st.cache_data(ttl=300)`), never
persisted to `data/portfolio.db` -- every other table in that database
holds data the user actually owns/entered; a `market_data` table would be
the first one holding a third party's cached data, and a "monitor" should
show what's fresh (within the TTL) or visibly being refetched, not a
number that's silently stale after a restart.

### Implementation

**`core/market_data.py`** (new module, no Streamlit import, mirrors
`slip_parser.py`'s dependency-injection test pattern -- `yf_module` can be
swapped for a fake in tests). `fetch_stock_profile(symbols)` batches, per
symbol, inside one `try`/`except` so a bad symbol never aborts the batch:

- **Description, Sector/Industry, Beta, Quote Type** from yfinance's
  `info` dict, plus **daily closes over the trailing 90 calendar days**
  (`History90D`) for the sparkline and as the latest-close price source
  (yfinance's `currentPrice`/`regularMarketPrice` fields were found
  inconsistent across symbol types during feasibility testing -- present
  for an equity, `None` for a short-duration bond ETF).
- **Explicit `start`/`end` dates, not `period="90d"`** -- confirmed by
  direct comparison that the shorthand returns 90 *trading* days (~131
  calendar days), silently diverging from the user's own reference formula
  (`GOOGLEFINANCE(symbol,"Price",TODAY()-90,TODAY())`, calendar-day
  arithmetic). A regression test asserts the requested span is exactly 91
  days (90 back + 1, since `end` is exclusive).
- **ETF fallbacks for two equity-only concepts**, same shape both times --
  yfinance leaves a field blank for funds, but a fund-appropriate field
  exists in the same `info` dict:
  - Sector/Industry blank for 28 of 52 real holdings (almost all ETFs) ->
    fall back to `fundFamily`/`category` (issuer / Morningstar-style fund
    classification) when the equity field is blank.
  - Beta (`beta`, Yahoo's 5-year-monthly figure) blank for 29 of 52 ->
    fall back to `beta3Year` (the 3-year-monthly figure funds are
    conventionally reported under) -- confirmed to exactly match
    finviz.com's own displayed ETF Beta for a real holding (SHV: 0.01 both
    ways). Confirmed no equity ever has `beta3Year` populated, so the
    fallback can't override a real equity beta.
- **Dividends**: yfinance's `dividendRate`/`trailingAnnualDividendRate`
  fields are blank/`$0.00` for ETFs despite real payouts (confirmed: SHV,
  SCHD). Fixed differently from the fallbacks above -- computed directly
  from `Ticker.dividends` (the actual per-share payout history with real
  dates), summed over the trailing 365 calendar days, which works for both
  equities and ETFs. Returns `Dividend Per Year` ($/share), `Dividend
  Yield %` (`= Dividend Per Year / Latest Price * 100`, computed here
  rather than using yfinance's own `dividendYield` field since that one
  doesn't always reconcile exactly to price/share), and `Dividend
  Frequency` (a label from the trailing payout count: 0->None,
  1->Annual, 2->Semi-Annual, 4->Quarterly, 12->Monthly, else->"Irregular
  (N/yr)"). A non-payer (confirmed real: ARM) gets `0.0`/`0.0`/"None" --
  valid data, distinct from an unresolvable symbol's NaN/NaN/None.

**`app_pages/monitor_stocks.py`** (new page, under **Overview** nav
alongside Dashboard -- it's a read-only view, not data entry or a
maintenance tool). Merges `calculations.compute_current_positions()`
(already excludes sold-out symbols) + `db.fetch_symbol_types()` (renamed
`Category` on this page) + a `@st.cache_data(ttl=300)`-wrapped
`fetch_stock_profile()`, with a **Refresh now** button that clears the
cache on demand and a **Last refreshed** timestamp (`dd/mm/yyyy HH:MM`,
captured inside the cached function at cache-miss time, not recomputed
every rerun).

Page-level computed columns (all derived, not fetched -- built from the
merged frame since they need `Quantity` from `compute_current_positions()`
alongside `Latest Price` from the profile fetch):
- **Total Market Value / Unrealized / Unrealized %** -- `Quantity x Latest
  Price`; `Position Value - Cost Basis`; the % version guarded against
  `Cost Basis > 0` (NaN otherwise, not a divide-by-zero crash).
- **Weight % / Category Weight %** -- share of the whole portfolio vs.
  share of just the symbol's own Dividend/Growth/Others group.
- **Expected Div per Year/Month** -- `Total Market Value x (Dividend
  Yield % / 100) x 0.85`, net of the 15% Thai (NRA) withholding tax
  (`WITHHOLDING_TAX_RATE`), matching how Dashboard's own Dividends KPI is
  already net (there because the broker's recorded amount already is;
  here applied explicitly since yfinance's yield is gross). `% Div per
  Year` itself stays gross -- a fund's advertised yield is conventionally
  quoted pre-tax. A permanent `help=` tooltip on every tax-adjusted figure
  states the deduction, not just a mention in the page caption.
- **Div Return Contribution %** -- applies the user-supplied Portfolio
  Return formula (`Sigma(wi x ri)`) to dividends: `wi` = `Category Weight
  %`, `ri` = `Dividend Yield %`, net of tax. Summing this column within
  one category reproduces that category's blended yield exactly (proven
  algebraically and confirmed real: 8.3564% both ways for the Dividend
  category).
- **Category Summary** -- a KPI-card row (`st.metric`, matching
  Dashboard's own visual style) per category (All/Others/Dividend/Growth):
  Holdings (count), Total Cost, Total Market Value (delta: % of
  portfolio), Unrealized % (delta: $ amount), Total Div/Yr, Total Div/Mth,
  Expected Div Return %. A real correctness bug was found and fixed here:
  Total Cost sums *every* symbol (Cost Basis is always known, sourced
  from live trade history, never from yfinance), but Total Market
  Value/Unrealized/Total Div/Yr sum **resolved symbols only** -- pairing
  Unrealized %'s numerator and denominator from that same resolved-only
  subset is what avoids a nonsensical **-100%** for a category holding
  only one unresolvable symbol (naively dividing $0 resolved value by the
  all-symbol cost). A caption lists any excluded symbols by name when
  nonzero.
- Two **pie charts** (top-10-plus-"Other" grouping, shared
  `_grouped_pie()` helper): by Symbol, and by a blended Classification
  (Sector for equities, Asset Class for ETFs/unresolved symbols).

**Column labels/order** were abbreviated and reordered per the user's own
annotated proposal once the table reached 21 columns (Symbol, Desc., Cat.,
90D Trend, Asset Class, Port. Group, Weight %, Cat. Weight %, Shares,
Cost/Sh, Mkt. Price, Tot. Cost, Tot. Mkt., Unreal., Unreal. %, Div Yield
%, Freq., Expt. Div/Yr, Expt. Div/Mth, Beta, Div Contrib %) -- full names
kept as hover tooltips on every column so nothing is lost.

### Testing and verification

`tests/test_market_data.py`: 16 tests, injected `FakeYfModule`/`FakeTicker`
doubles (happy path, ETF Sector/Beta fallback + equity-not-overridden
pairs, dividend happy path + 365-day-window exclusion + non-payer,
90-calendar-day regression, unresolvable symbol, exception mid-fetch,
empty history, empty symbol list). Full suite: **164/164 passing**.

Verified against all 52 real current holdings at every step (not just the
first pass) -- ETF fallback coverage (Sector/Industry blank dropped from
28 to 1 of 52; Beta blank dropped from 29 to 2 of 52, the remainder
genuinely missing in both fields), the 90-day window fix (61 rows per
symbol instead of the previous ~90), and every derived column
cross-checked by reconstructing it independently (e.g. `Quantity x Avg
Cost == Cost Basis` for all 52 rows; `Expected Div per Year` for two real
holdings, CLOZ and SHV, reproduced by hand in chat before implementing and
matched exactly afterward: $64.26 and $216.13 net of tax). One live check
caught a real, naturally-occurring second failure mode: a transient Yahoo
timeseries error for a *different* symbol (HDV) than the already-known
unresolvable one, confirming the resolved/unresolved split handles an
arbitrary, changing set of failures, not just the one case already known
about. `AppTest` smoke-tested clean throughout; all 6 pages (Dashboard,
Monitor Stocks, Record Trade, Record Dividend, Reconciliation, Allocation
Type) verified together in a final pass.

**Considered and explicitly deferred**: an externally-sourced "Unified
Portfolio Category" proposal (5-6 functional buckets like Growth Equity/
Fixed Income/Cash Equivalents) -- flagged two concerns before declining to
bundle it in: its own example table referenced a symbol that doesn't match
any real holding (suggesting it wasn't checked against real portfolio
data, unlike everything else in this section), and it would be a *third*
classification axis requiring the same scale of build as v2.1's Allocation
Type (new table, new tagging page). Not rejected -- deferred to its own
properly-scoped pass later if wanted.

## V2.3: System Backup

### Context

Right after discarding and rebuilding the Rebalance branch (see
`docs/VERSION_CONTROL.md`'s branch history), the user wanted a safety net
before continuing further feature work: manual, on-demand backups of the
two files most at risk from an accident -- `data/portfolio.db` (live
trade/dividend data) and the official Statement xlsx (actively read by
Dashboard and Reconciliation, periodically replaced with a new date-range
file whenever a new month's statement arrives). Pulled forward ahead of
Rebalance/Reallocate Investment, which shifted from v2.3 to v2.4 as a
result -- and "simplify UX/UI," which shifted from v2.4 to v2.5.

Scoped through conversation: **backup-only for this pass** -- restoring
from a backup is a natural, separate follow-up once backup itself is built
and trusted, matching this project's incremental-rollout pattern. Two
pieces of user feedback after the first working version expanded the
scope mid-build: a free-text note per backup, and delete-with-confirm plus
a type filter on the history table.

### Design decisions

**Version label, not hand-maintained**: this project already identifies
each version by its branch name (`v2.3-system-backup`,
`v2.2-monitor-stocks`, etc. -- `docs/VERSION_CONTROL.md`'s own Branches
table). A manually-set `APP_VERSION` constant would risk quietly going
stale if a bump were ever forgotten, so `core/version.py`'s
`current_app_version()` instead reads the current git branch
(`git rev-parse --abbrev-ref HEAD`) and extracts its leading `vN.M`/`vN`
prefix; falls back to the nearest tag (`git describe --tags --always`) for
a branch without one (e.g. `main`); falls back to `"unknown"` if git
itself is unavailable -- this label is a convenience for filenames/the
sidebar and must never block a backup or crash the app shell. Also shown
in the sidebar (`st.sidebar.caption`, placed *after* `pg.run()` in
`dashboard_app.py` so it renders below the nav's page list).

**Database backup uses SQLite's own online-backup API**
(`sqlite3.Connection.backup()`), not a raw file copy -- guarantees a
consistent snapshot even if the app has the database open elsewhere,
unlike `shutil.copy` which can grab a torn, mid-write read. The source
connection is opened read-only (`mode=ro`) so backing up can never itself
write to the live db.

**Statement backup matches by glob pattern**
(`data/Offshore_Statements_*.xlsx`), not a hardcoded filename -- this file
is periodically replaced with a new date-range name whenever a new
month's official statement arrives (unlike `dashboard.py`/
`reconciliation.py`, which do hardcode the exact current filename and
need a matching edit each time it's renamed). Raises clearly if zero or
more than one file matches, rather than guessing.

**Notes live in a `manifest.json` sidecar**, not embedded in the backup
filename -- arbitrary user text isn't safe/parseable as part of a
filename already carrying type/version/date-range/timestamp fields.
`{filename: note}`, a missing or corrupt manifest treated as empty (a note
is a convenience, never load-bearing).

**`data/backups/` is `.gitignore`'d immediately** -- otherwise this
recreates the exact "binary files piling up in git" issue already present
for `portfolio.db`/the Statement xlsx themselves, at a new path.

### Implementation

**`core/version.py`** (new, standalone -- not backup-specific, since it's
used by both backup filenames and the sidebar): `current_app_version()` as
described above.

**`core/backup.py`** (new, pure logic, no Streamlit): `backup_database()`,
`backup_statement_file()`, `list_backups()` (Filename/Type/Version/
Created/Size/Note, sorted newest first, empty frame if the backup dir
doesn't exist yet, silently skips any stray file that doesn't match this
module's own naming shape), `delete_backup()` (removes the file and its
manifest entry together).

**`app_pages/backup.py`** (new page, under **Tools** nav): current-status
section (db/statement size, last-modified, last backup taken), two
buttons with an optional free-text note field each, and a backup-history
section with an **All/Database/Statement** type filter (same radio
pattern as Monitor Stocks/Allocation Type/Rebalance) and a manual per-row
layout (not `st.dataframe`) so each row can carry its own **Delete**
popover-with-confirm -- the exact same pattern `record_trade.py`'s
"Recent Trades" list already uses for deleting a logged trade.

### Testing and verification

`tests/test_version.py` (6 tests) and `tests/test_backup.py` (19 tests),
all against an injected fake git module or a `tmp_path`-based temp
directory -- never the real `data/` files or real git state. Full suite:
**189/189 passing**.

Verified against the real files throughout: `backup_database()` against
the actual `data/portfolio.db` reproduced identical row counts (902
trades, 895 dividends) between the live db and the backup; the Statement
backup byte-matched the source exactly (193,181 bytes); `current_app_version()`
against the real repo correctly returned `"v2.3"` on this branch. The
delete flow was verified end to end via a real button click: file removed
from disk, its manifest entry removed, other backups undisturbed.

One anomaly observed twice during manual testing, unexplained: files in
`data/backups/` disappeared between sessions without any corresponding
action in this build (not a `delete_backup()` call, not a git operation)
-- possibly OneDrive sync interference, since the project lives under
`OneDrive\Desktop\...`. Flagged to the user, not resolved.

### Considered and explicitly deferred

**Restore from a backup** -- a natural next step once backup itself is
trusted, but meaningfully riskier (needs careful handling of "the app may
have an open connection to the file being replaced") and wasn't asked for
in this first pass. **Retention/cleanup of old backups** -- not a real
problem at today's file sizes (~190-370 KB each); no expiry or "keep last
N" logic built yet.

## V2.4: Rebalance & Reallocate Investment

### Context

Rebuilt from scratch after the earlier attempt was discarded (see
`docs/VERSION_CONTROL.md`'s branch history) -- per the user's explicit
choice, none of the discarded design was reused; the wireframe and user
flow were re-derived through fresh discussion (a hand-drawn sketch plus
Q&A), independent of what came before.

**The actual use case**: the user regularly has new cash to invest and
wants to decide how to split it across their existing Dividend-classified
holdings -- a "where does new money go" tool, not a full buy/sell
rebalance of the whole portfolio. No selling of overweight positions is
in scope, matching the user's own described flow exactly.

### Design decisions

**Universe is Dividend-classified stocks currently held** (`quantity >
0`), from `db.fetch_symbol_types()` -- a Dividend-tagged symbol fully
sold out of doesn't appear.

**Both pies are scoped to the dividend basket itself, not the whole
portfolio**: Pie 1's slices are individual dividend symbols (their
relative weights within the basket, existing vs new); Pie 2 is sector/
asset-class mix, also among dividend holdings only. Confirmed explicitly
with the user -- the more obvious reading (portfolio-level Dividend/
Growth/Others split) was considered and rejected.

**"Bought?" is a visual reminder only** -- ticking it does not insert a
trade record (the user records the real purchase separately via Record
Trade) and does not lock the row; `% Reinvest` stays editable either way.

**Plan persistence lives in `portfolio.db` itself**, not a separate file
-- two new tables (`rebalance_plans`, `rebalance_plan_items`), same
pattern as `symbol_types`/`trades`. Means the in-progress plan is
automatically covered by the System Backup feature (V2.3) with zero extra
work, and stays consistent with this project's "one database, `core/db.py`
owns it" convention. Only one plan is ever active at a time; it
auto-completes and clears once every row is ticked Bought, or can be
abandoned early via a manual "Reset plan" button.

**`Div Contrib %` / `New Contrib %` columns + a blended-yield summary
metric**, added mid-build at the user's request -- mirrors
`app_pages/monitor_stocks.py`'s existing `Div Return Contribution %`
column and its algebraic property (summed across every row, reproduces
the whole basket's blended yield). Purpose: `Cat Weight %` alone can hide
that a small, high-yield holding contributes as much to actual dividend
income as a much larger, low-yield one.

**`% Reinvest`/`Bought?` edits are collected in the table and only
persisted via a "Save changes" button inside a real `st.form`** -- not
written through per keystroke. Two real, user-reported bugs drove this
change, both root-caused during live testing:
1. Rebuilding the table's underlying data fresh on every render (needed
   so the `New-*` columns can recompute) reset the `data_editor` widget's
   own scroll/selected-row position on every single edit -- and in an
   earlier version, before a fix landed, even reverted the just-typed
   value back to its old one.
2. A plain `st.button` *outside* the grid didn't reliably capture an
   in-progress cell edit that hadn't been explicitly committed (Tab/
   Enter/clicking another grid cell) -- confirmed by the user
   (`% Reinvest` alone + Save did nothing; also touching `Bought?` first
   made it work, since that click, being *inside* the same grid, forced
   the pending edit to commit as a side effect). `st.form` fixes this at
   the root: form submission is Streamlit's own purpose-built mechanism
   for flushing in-progress field state, regardless of what triggered it.

Trade-off accepted by the user: un-saved edits are lost if you navigate
away before clicking Save (no longer saved on every keystroke); and
`% allocated`/`% remaining` no longer update live while typing (forms
don't rerun on individual widget interactions) -- both now update
together with everything else, on Save.

**`st.fragment` scoping** (`st.rerun(scope="fragment")` for Amount/Save/
Reset) confines redraws to the Rebalance page's own body rather than the
whole app -- a plain `st.rerun()` was found to reset browser scroll to
the top of the page on every action, which read as the page "jumping."

### Implementation

**`core/rebalance.py`** (new, pure logic, no Streamlit): `get_dividend_holdings()`
(merges `fetch_symbol_types()`, `calculations.compute_current_positions()`,
`market_data.fetch_stock_profile()`; adds `Current Value`, `Current Cat
Weight %`, `Current Unrealized $/%`, `Current Expected Div/Yr/Mo`, `Current
Div Contrib %`), `apply_allocation()` (adds the `New-*` counterparts plus
`Invest $`, buying the extra shares at each symbol's own `Latest Price`),
`sector_breakdown()` (groups by the same blended Sector/Industry
`Classification` field Monitor Stocks uses).

**`core/db.py` additions**: `rebalance_plans`/`rebalance_plan_items`
tables plus `get_active_rebalance_plan()`, `start_rebalance_plan()`,
`update_rebalance_plan_amount()`, `update_rebalance_plan_item()` (also
auto-stamps `completed_at` once every item is bought), `reset_rebalance_plan()`.

**`app_pages/rebalance.py`** (new page, under **Tools** nav): a Summary
section (four pies -- Div Contrib %/sector breakdown existing-vs-new; KPI
numbers live below the table instead, per user request), an Amount input
(persists immediately, no Save needed), `% allocated`/`% remaining` + the
KPI pair + the blended-yield metric (all reading a `st.session_state`-held
snapshot that's only rebuilt on Amount change / Save / a live-price
refresh -- not on every keystroke), and the per-stock table
(`st.form`-wrapped `data_editor` + "Save changes"/"Reset plan").

**`dashboard_app.py`**: the login page's password field was wrapped in
`st.form` too (a small, unrelated fix requested along the way) so
pressing Enter submits, matching what clicking "Log in" already did.

### Testing and verification

`tests/test_rebalance.py` (17 tests) and `tests/test_db.py` additions (11
tests for the plan CRUD, including auto-complete-on-all-bought and manual
reset) -- full suite: **217/217 passing**.

Real-data sanity check against the actual 26 real dividend holdings,
printed in chat before any UI existed: `Current Cat Weight %` summed to
exactly 100%, `New Cat Weight %` summed to exactly 100% after a sample
$1,000 allocation, `New Unrealized $` matched `Current Unrealized $`
exactly per symbol (confirming buying at market price adds zero
unrealized gain/loss at the moment of purchase), sector breakdown summed
cleanly to 100% both before and after.

`AppTest` smoke check across all 8 pages, no exceptions. Every UI-facing
step was verified live in the browser by the user across this build,
including the two real bugs above -- both reported by the user during
testing, root-caused, fixed, and re-verified live before moving on.

### Considered and explicitly deferred

**Selling overweight positions** (a true two-way rebalance) -- explicitly
out of scope; this is a "where does new money go" tool only, per the
user's own described flow. **Starting a new position** in a Dividend-
tagged symbol not currently held -- Section 3 only lists symbols with
`quantity > 0`. **"Live while typing" `% allocated` feedback** -- lost as
a direct consequence of moving to `st.form` (forms don't rerun on
individual widget interactions); accepted since fixing the Save-not-
capturing-the-edit bug mattered more.

## V3: Hosting Migration

### Context

Up to this point the app ran as a single local instance on the
developer's own machine only (`docs/DEPLOYMENT.md`'s "not designed yet"
placeholder for cloud deployment). The user wanted to deploy it to the
web, for free, with one hard requirement: new trades/dividends entered on
the *live* deployed app had to actually persist, not just view a
snapshot of whatever was last pushed to GitHub.

### Design decisions

**Hugging Face Spaces was the original pick, reversed mid-build.** An
initial 4-way comparison (Streamlit Community Cloud, Render, Hugging Face
Spaces, Google Cloud Run), scored against the user's stated roadmap
(record trade, monitor stock, economic data, future AI/ML, future
auto-trendline/notifications), rated Hugging Face Spaces highest (8/10)
for its compute headroom and Docker-based flexibility. Real work started
on that path (`Dockerfile`, HF Space README metadata) before discovering,
while actually walking through HF's "Create Space" screen, that Docker
Spaces -- the SDK type Streamlit needs -- require a paid PRO subscription
($9/mo); only the Static SDK (no server-side Python) is free. That
invalidated the free-tier premise the score was built on.

**Compute and storage were deliberately decoupled**, once it became clear
no single free host offered both: Streamlit Community Cloud and Render's
free web services both reset their disk on every redeploy; Hugging Face
lost its free Docker tier (above); Google Cloud Run is stateless by
design. Landed on **Streamlit Community Cloud** (free compute, deploys
straight from GitHub, zero server config) + **Turso** (free,
SQLite-compatible hosted database, 5GB storage / 10M writes-per-month) for
persistence -- confirmed both genuinely free before committing.

**`get_connection()` always targets Turso now, local and deployed alike**
-- not a dual-mode local-SQLite-vs-remote-Turso branch. Since the real
data was already migrated into Turso (see Implementation), keeping a
second, diverging local-file code path would just reintroduce the
local/deployed data-consistency problem this migration exists to solve.
`data/portfolio.db` remains on disk as a frozen pre-migration snapshot
(still targeted by System Backup) but the running app no longer reads it.

**Two defensive rewrites in `core/db.py`, made without a live Turso
connection to test against** (no access to the user's auth token from
this environment, by design -- secrets stay out of the assistant's
reach): `pd.read_sql_query(query, conn)` only special-cases a stdlib
`sqlite3.Connection` or a SQLAlchemy connectable, and libsql's connection
is neither, so a new `_read_sql()` helper fetches rows manually instead
(portable regardless of connection type); `SCHEMA` was restructured from
one `executescript()` string into a list of statements looped through
individual `.execute()` calls, since `executescript()` support wasn't
confirmed on libsql's client. Both were verified correct once the app
actually went live (see Testing).

### Implementation

**`core/db.py`**: `get_connection()` now calls `libsql.connect(database=
os.environ["TURSO_DATABASE_URL"], auth_token=os.environ["TURSO_AUTH_TOKEN"])`
instead of `sqlite3.connect(DB_PATH)`. New `_read_sql()` helper used by
`fetch_trades()`/`fetch_dividends()`/`fetch_symbol_types()`. `SCHEMA`
became `SCHEMA_STATEMENTS` (a list), looped in `init_db()`.
`requirements.txt` gained `libsql==0.1.11`.

**`dashboard_app.py`**: bridges `TURSO_DATABASE_URL`/`TURSO_AUTH_TOKEN`
from `st.secrets` into `os.environ` at startup, before any `core.db` call
-- `core/db.py` deliberately has no Streamlit import (`CLAUDE.md`), so it
can't read `st.secrets` directly.

**Data migration**: the real `data/portfolio.db` was uploaded directly
into a new Turso database via Turso's own "Upload SQLite File" dashboard
feature, seeding it with real data in the same step the database was
created -- collapsed what was originally planned as a separate
dump/import step. One detour: the upload requires `journal_mode=WAL`,
which the file wasn't in by default; fixed with a one-line
`PRAGMA journal_mode=WAL;` against the local file before re-uploading.

**Reverted work**: the Hugging Face-specific `Dockerfile`, `.dockerignore`,
and README YAML metadata block, once the HF direction was abandoned --
none of it applies to Streamlit Community Cloud, which needs no
Dockerfile at all.

### Testing and verification

217/217 tests passing throughout (unaffected by any of this -- tests
always inject their own in-memory `sqlite3` connection, never touching
`get_connection()`).

Live verification, done by the user in the browser, in two parts: (1)
reads -- the deployed app's Rebalance & Reallocate page loaded with
correct real figures matching local data, confirming `_read_sql()` and
the schema-init rewrite both work against an actual Turso connection; (2)
writes persisting across a restart -- an edit made on the live app was
confirmed still present after a restart, the actual point of the
migration (proving data survives independently of Streamlit Community
Cloud's own ephemeral disk).

Real friction hit and resolved along the way, worth keeping as reference:
Streamlit Community Cloud's plain "Continue with GitHub" sign-in only
grants a weaker OAuth identity authorization, not the GitHub App
installation needed to see a **private** repo -- isolated by testing with
a throwaway public repo (visible immediately) versus the real private one
(silently "does not exist"), fixed by using Streamlit's interactive
repository picker to select the private repo directly, which triggers
GitHub's own access-grant prompt that the plain sign-in flow hadn't.

### Considered and explicitly deferred

**Hugging Face Spaces** -- explored first, reversed once Docker Spaces
turned out to require a paid plan; see Design decisions above.
**A local/remote dual-mode connection** -- rejected in favor of Turso
being the single source of truth everywhere, per Design decisions above.
**Hardening the single shared password** for a now-public URL -- flagged
during the original hosting discussion as worth reconsidering someday,
not addressed as part of this migration; `docs/DEPLOYMENT.md`'s "Auth
model" note carries this forward.

## V3.1: Testing Environment

### Context

Follow-up to V3: once real data lived in Turso, two gaps became obvious
in practice. First, local dev broke (`ERR_CONNECTION_REFUSED`) with no
clear cause -- root-caused to a Turso `dev` branch's connection details
having a brief propagation delay right after creation, not a code bug
(confirmed Turso databases don't sleep/cold-start in general; this was
specific to a freshly-created branch). Second, there was no way to build
or test v4 features (including schema changes) without risking
production data, and no visible way to tell which environment a running
instance was even pointed at.

### Design decisions

**An explicit `APP_ENV` secret, not URL-sniffing.** Considered inferring
dev-vs-prod from the `TURSO_DATABASE_URL`'s hostname pattern, rejected --
fragile (depends on an unconfirmed Turso branch-naming convention) versus
an explicit flag the user sets deliberately in the same edit as the
Turso credentials themselves. Defaults to `"prod"` if unset, so existing
`secrets.toml` files stay on the safe default without changes.

**Solid-color badge, not emoji.** First shipped as 🟢/🟡 circles;
user-reported they weren't visually distinguishable in practice (a real
example of "works on my rendering, not on theirs"). Replaced with an
HTML/CSS badge (green background = dev, red = prod) for guaranteed
contrast regardless of font/platform emoji rendering.

**Turso database branching as the safe-testing mechanism**, not a second
Streamlit Community Cloud deployment. A true parallel "staging" site was
considered and rejected -- the free tier only allows one private app, and
this app must stay private (real financial data). Branching is free on
every plan, instant (copy-on-write), and pairs with a local secrets swap
to fully sandbox both compute and data.

**PITR is branch-creation-based in Turso's actual UI**, not an in-place
restore -- corrected mid-session once the real "Create Branch -> From
Point-in-Time" flow was seen; the original assumption (a restore button)
was wrong.

### Implementation

**`dashboard_app.py`**: reads `st.secrets.get("APP_ENV", "prod")`,
renders the color badge in the sidebar below the version label.

**`docs/BACKUP_AND_TESTING.md`** (new): backup (Turso PITR + manual
export), rollback (PITR restore vs. re-upload), the safe-testing-branch
workflow (create `dev`, swap local secrets, toggle `APP_ENV`), the
schema-change pattern (`_add_column_if_missing()`, since `init_db()` only
handled `CREATE TABLE IF NOT EXISTS`, not `ALTER TABLE`, before this), and
a "Practice lab" section with five hands-on scenarios.

**No `core/db.py` changes shipped** -- the `_add_column_if_missing()`
helper was added, tested against the `dev` branch, and deliberately
reverted (`git checkout -- core/db.py`) once its practice checkpoints
passed, since v3.1's scope was the *pattern* and the *testing workflow*,
not a real schema change. It's documented in `docs/BACKUP_AND_TESTING.md`
ready to reuse whenever v4 actually needs it.

### Testing and verification

217/217 tests passing throughout (unaffected -- none of this touches
`core/` logic).

All five practice-lab scenarios run for real by the user, each with its
own confirmed checkpoint: **(1)** a throwaway trade logged on `dev`
confirmed absent from production; **(2)** a test column added via the
idempotent helper, confirmed present after one restart and non-erroring
after a second; **(3)** a deliberate mistake on `dev` recovered via a
`dev-restored` point-in-time branch; **(4)** a downloaded snapshot
restored into a fresh scratch database, confirmed to hold only the
pre-snapshot state; **(5)** local secrets restored to production,
confirmed via the sidebar badge and absence of any test data.

### Considered and explicitly deferred

**In-app pages for deploy/rollback/backup management** -- discussed and
deliberately not built. Deploy is inherently external (git push -> host
auto-redeploys) and doesn't fit inside the app being redeployed. Rollback
would require embedding a Turso *organization*-level API token (more
powerful than the per-database tokens used today) for a personal app that
already protects real financial data with just a single password --
judged not worth the added attack surface, and the manual Turso-dashboard
process has a real safety property (a separate login as a speed bump
against an accidental one-click rollback). Backup is the one plausible
future candidate -- repointing the existing (now-decorative) System
Backup page at Turso's export API -- but low priority, since PITR already
covers the last 24h automatically.

## V4: Dashboard & Monitor Stocks Grouping, Live FX Default

### Context

First v4 batch under the "advance dashboard, tools v2, integration"
theme (see `docs/VERSION_CONTROL.md`'s version quick note). Cut from
`main` after V3.1 was merged in, on `v4-dashboard-tools-integration`.
Four independent, user-driven refinements to the Dashboard and Monitor
Stocks pages, worked out iteratively against a mockup and live
screenshots rather than a single upfront design.

### Design decisions

**English section headers**, matching the app's existing convention, for
the Dashboard KPI grouping (translated from the user's Thai-labeled
mockup). Total Fees was moved into the Portfolio Overview row rather
than kept as its own single-metric section, after the user flagged a
single-card row looked sparse next to the others.

**Single-category display on Monitor Stocks**, not four side by side --
the existing `type_filter` radio previously only affected the pie
charts/table further down the page, not the Category Summary cards
above it. Moved the radio above the summary so it gates both.

**yfinance reused for the USD/THB default**, not a new FX API -- the app
already depends on it and already has the exact "quote a ticker, cache
it, degrade gracefully" pattern in `core/market_data.py`
(`fetch_stock_profile`); yfinance quotes FX pairs (`THB=X`) through the
same `Ticker`/`.history()` call.

**The Realized P/L "None" was a real bug, not a display quirk** -- traced
to `compute_realized_pl()`/`compute_fifo_realized_pl()` defaulting to
`dtype=object` (not `float64`) whenever the result had zero rows (e.g.
only buys logged, nothing sold yet). Fixed at the source rather than
patched around in the display layer.

### Implementation

**`app_pages/dashboard.py`**: KPI cards regrouped into 3 labeled
sections -- Portfolio Overview (Portfolio Value, Net Deposits, Total
Fees), Returns & Performance (Investment Gain/Loss, ROI, Realized P/L,
Unrealized P/L), Income & Dividends (Dividends, Avg. Monthly Dividend,
Interest) -- each with `st.subheader()` + `st.divider()`. The `USD ->
THB rate` field now defaults from a cached (1hr TTL) live quote instead
of a hardcoded `33.0`, falling back to that same default if the fetch
fails; still fully editable.

**`app_pages/monitor_stocks.py`**: `type_filter` radio moved above
Category Summary, now shows one category's numbers at a time instead of
All/Others/Dividend/Growth side by side, regrouped into two rows
(Holdings & Valuation: Holdings/Total Cost/Total Market Value/Unrealized
%; Dividend Projections: Total Div/Yr/Total Div/Mth/Expected Div Return
%). The page-top explanation is now a collapsed "What do these numbers
mean?" expander instead of a permanent paragraph under the title. Added
`delta_color="off"` to the Unrealized % metric, fixing a misleading
green up-arrow on a negative delta (Streamlit's sign detection missed
the `-` landing after the `$` prefix in the delta string).

**`core/market_data.py`**: new `fetch_usd_thb_rate()`, same
`Ticker`/`.history()` shape as `fetch_stock_profile`, quoting `THB=X`.

**`core/calculations.py`**: `compute_realized_pl()` and
`compute_fifo_realized_pl()` now explicitly cast `Realized P/L` to
`float64`. Previously, `pd.DataFrame([], columns=[...])` silently
defaulted every column to `dtype=object` whenever there were zero
realized rows -- that object-dtype `NaN` survived into `dashboard.py`'s
"Since Last Statement" merge and rendered as the literal text "None" in
a `NumberColumn` cell instead of blank.

**No `core/db.py` changes** -- confirmed via `git diff`, this batch is
entirely app-logic/UI, no schema or column changes, no new dependency,
no new secret.

### Testing and verification

220/220 tests passing (217 + 3 new: `fetch_usd_thb_rate` happy
path/network failure/empty history in `tests/test_market_data.py`, plus
2 dtype regression assertions added to the existing "no sells" tests in
`tests/test_calculations.py`). All UI changes visually confirmed by the
user via live screenshots through several rounds of iterative
refinement (initial 4-section Dashboard layout -> merged Costs into the
Portfolio Overview row; initial 3-group Monitor Stocks layout -> merged
Unrealized Performance into the first row; arrow-removal confirmed).

### Considered and explicitly deferred

**A dedicated FX API** (exchangerate.host, Frankfurter, etc.) for the
USD/THB rate -- rejected in favor of reusing yfinance, which was already
a dependency and already wired for exactly this shape of problem.

**Whether v4 is "done" here** -- the version quick note's "advance
dashboard, tools v2, integration" theme is broad, and this batch only
touched the Dashboard and Monitor Stocks pages. Left open for a later
decision (a v4.x continuation, or moving on to v5).

## V4.1: Monitor Stocks Total Return, Holding Period, and Tabbed Columns

### Context

Continuation under the v4 theme, on `v4.1-revised-number-and-stats`
(cut from `main` after V4). Started as an open-ended scoping discussion
("what dividend/ROI numbers exist vs. need building") that produced a
one-off read-only script (`scripts/dividend_category_stats.py`) before
any UI work began, then moved into real Monitor Stocks features once
the scope and formulas were confirmed against real data. A separate,
unrelated bugfix (oversell false-positive) was pulled out into its own
`v4.1.1-fix-oversell-precision` branch and shipped independently, since
it had nothing to do with this branch's actual theme.

### Design decisions

**"Total P/L" reuses Dashboard's existing name**, not a new term --
Dashboard's By Symbol tab already computes this exact concept (Realized
+ Unrealized + Dividends). Monitor Stocks' version is Unrealized +
Dividends Received only (no Realized P/L term), since this page only
tracks currently-held positions -- flagged via the column's own
tooltip rather than inventing a different name.

**Dividends Received is a genuinely new data source for this page** --
Monitor Stocks previously only showed `Expected Div/Yr` (a forward-
looking projection); actual historical dividends received needed
loading the xlsx `Income` sheet and blending it with live db dividends
(`calculations.blended_dividends`), the same source/blending Dashboard's
own "Dividends" KPI already uses, just not previously wired into this
page.

**Holding Period resets on a full exit + rebuy**, not the original
first-ever purchase -- answers "how long have I held what I hold
today," not "how long ago did I first ever buy this." Implemented as
`calculations.compute_holding_period_start()`: walks each symbol's
trades in date order, tracking the most recent point cumulative
quantity crossed from ~0 to positive and hasn't returned to ~0 since.

**Category-level Total P/L %/yr was built, then explicitly removed**
after the user checked it live and asked for it back out of the
Category Summary metric cards -- there's no single "holding period" for
a whole category (each symbol bought at a different time), so it was a
Cost-Basis-weighted blend of each holding's own annualized rate. Removed
along with its now-unused calculation in `_category_summary()`, keeping
only `Total P/L`/`Total P/L %` in that group. The *per-symbol*
`Total P/L %/yr` column (Performance/Overview tabs) was untouched.

**One 23-column table split into 5 tabs**, Finviz-style column presets
(Overview/Position/Performance/Dividends/Classification), `Symbol` +
`90D Trend` pinned in every tab -- same `st.tabs()` mechanism Dashboard's
data section already uses. Overview shows every column (the original
unified table); the other four are focused subsets.

### Implementation

**`core/calculations.py`**: new `compute_holding_period_start()`.

**`app_pages/monitor_stocks.py`**: new `_dividends_received_by_symbol()`
(cached, loads the xlsx + blends with live db dividends); `Dividends
Received`, `Total P/L`, `Total P/L %`, `Holding Period (Years)`,
`Total P/L %/yr` added to the per-symbol `holdings` dataframe;
`_category_summary()` extended with category-level `Total P/L`/
`Total P/L %` (same resolved-rows-only pattern `Unrealized` already
uses); Category Summary gets a third "Total Return" metric group; the
per-symbol table is now 5 tabs instead of one wide table.

**`scripts/dividend_category_stats.py`** (new, not part of the running
app): one-off read-only script used throughout this branch's scoping
discussion to compute real dividend/ROI/yield-on-cost figures directly
against Turso (`dev` or production, whichever `secrets.toml` points at)
without exposing credentials -- prints only the labeled result numbers.
Kept as a reference tool, not deleted.

### Testing and verification

225/225 tests passing (220 + 5 new for `compute_holding_period_start`,
covering never-sold/fully-sold/sold-then-rebought/partial-sell/no-trades
cases). Every new calculation was cross-checked against real production
data via one-off scripts before being wired into the UI (dividend/ROI
figures for the Dividend category, per-symbol Total P/L for AMZP,
holding-period figures for GOOY/SCHD/SHV, category-level Total P/L for
"All") -- each check's numbers matched what the shipped code later
rendered live. No `core/db.py` or schema changes.

### Considered and explicitly deferred

**Applying the same "Total Return" concept to the Dashboard page** --
raised at the end of this branch's work, not yet scoped (Dashboard
already has overlapping-but-not-identical concepts: portfolio-wide
"Investment Gain/Loss"/"ROI (period)", and a per-symbol "Total P/L" $
figure with no % counterpart). Left for a future decision between
extending the existing Allocation Type breakdown with P/L figures,
adding a "Total P/L %" column to By Symbol, or both.

## V4.2: Monitor Stocks Ex-Date Column

### Context

Cut from `main` after V4.1.2, originally scoped as "automatic trend line
drawing" (`v4.2-auto-trend-line`) -- explored via discussion (chart-API
feasibility, a `lab_chart` JS prototype found and reviewed, a live MSFT
proof-of-concept published as a standalone Artifact demonstrating a
linear-regression trend line plus pivot/cluster support-resistance with
no external chart API needed) but never implemented in the app itself.
Mid-branch, the user redirected to a different, real Monitor Stocks gap
instead: knowing each holding's ex-dividend date. Branch renamed to
`v4.2-monitor-stocks-ex-date` to match what actually shipped; automatic
trend line drawing remains unbuilt, deferred to a future version.

### Design decisions

**Ex-Date is sourced from `Ticker.dividends`'s own index** (most recent
entry, unbounded by the existing 365-day trailing-yield window since
it's "when was the last one," not a sum) -- populated for every
dividend payer, including weekly/monthly funds (confirmed for
FLRT/GOOY/ICLO).

**A "Payout Date" column was tried and removed.** Sourced from
`info["dividendDate"]`, it was blank for every weekly/monthly fund
checked (FLRT/GOOY/ICLO/SJNK) -- and for one ETF (SHV) it wasn't blank,
it was actively *stale* (2018-04-06, for a fund paying monthly in
2026). A guard against past-dated values was shipped first, then the
whole column was removed once it became clear the underlying data
source has no reliable forward payment-date data for the fund types
that make up most of this portfolio's Dividend category.

**Ex-Date cells are highlighted when they fall in the current calendar
month** -- since Ex-Date is always a past date, "this month" alone
means "already happened this cycle," a quick visual signal that a
monthly/weekly payer's window has closed. Implemented via a pandas
Styler applied on top of `column_config` (both work together on
`st.dataframe` in modern Streamlit).

### Implementation

**`core/market_data.py`**: `fetch_stock_profile()` returns a new
`Ex-Date` column.

**`app_pages/monitor_stocks.py`**: `Ex-Date` added to the Overview and
Dividends tabs' column presets and `column_config`;
`_highlight_ex_date_this_month()` applies the current-month highlight
via `.style.apply(..., subset=["Ex-Date"])` before rendering each tab
that includes the column.

### Testing and verification

227/227 tests passing (230 at the Ex-Date+Payout-Date peak, net -3 once
Payout Date's 3 dedicated tests were removed alongside the feature).
Real yfinance data checked directly in chat for FLRT/GOOY/ICLO/TSM
(Ex-Date) and SHV/SJNK (Payout Date's stale-vs-blank failure modes)
before any UI change, same pattern as V4.1's scoping discussion. No
`core/db.py` or schema changes.

### Considered and explicitly deferred

**Automatic trend line drawing** -- this branch's original scope. A
live proof-of-concept was built and published (MSFT price chart, a
linear-regression trend line via `numpy.polyfit`, plus a Python port of
`lab_chart/supportResistance.js`'s pivot-and-cluster algorithm for 2
resistance + 2 support levels) confirming the approach needs no
external chart API -- just Plotly + numpy, both already dependencies.
Two open questions before building it for real: which chart it targets
(Dashboard's Portfolio Value chart vs. Monitor Stocks per-symbol, the
latter needing a rework since `LineChartColumn` sparklines can't be
overlaid), and what lookback window to use (the same MSFT data gave an
opposite trend direction and different support/resistance levels at
180 days vs. 1 year).

**Payout Date, in any form** -- tried, found unreliable at the
data-source level (not a bug in this app's code), removed rather than
shipped half-working.

**Predicted next ex-date** -- raised as an alternative to the shipped
"highlight if in current month" interpretation; not built, since it
needs frequency-aware date math (different intervals for
Monthly/Quarterly/Weekly/Irregular payers) that wasn't asked for.

## V4.3: Rebalance & Reallocate Overhaul, Monitor Stocks Monthly Dividend Chart

### Context

Cut from `main` after V4.2. Original scope ("add improvement column(s)
to the Rebalance & Reallocate page") was loose; landed through
iterative chat-shown mockups against real live plan data, revised
several times each. Grew to cover: splitting Rebalance & Reallocate's
single wide table into tabs (mirroring Monitor Stocks' V4.1 pattern),
adding real Total P/L tracking (mirroring Monitor Stocks' own Total
P/L), a new "Analyze" tab combining Beta with allocation-impact
columns, a THB -> USD reference calculator, a Summary KPI redesign, and
a real Streamlit markdown rendering bug fix applied across four pages.
Also added a Monthly Dividend chart to Monitor Stocks, validated
end-to-end against the account's real broker statement PDFs.

### Design decisions

**Tab split, and why Rebalance's version differs from Monitor Stocks'.**
Monitor Stocks' V4.1 tabs are all read-only, trivial to split.
Rebalance has a single editable grid (`% Reinvest`/`Bought?`) feeding
one Save button -- splitting the *same* editable columns across
multiple simultaneously-visible tabs isn't something Streamlit
reconciles automatically. First iteration kept Overview as the one
editable tab, with new Weight/Dividend Impact/Performance tabs
read-only. Once a 5th "Analyze" tab was added specifically to combine
`Beta` with allocation-impact columns, the user asked for Analyze to
be editable too -- rather than run two independent editable forms
(technically fine, since `st.tabs()` doesn't rerun the script on tab
switch, so two independent `st.form`s don't actually conflict, but
confusingly asymmetric), the simplest resolution flips the roles:
**Overview becomes read-only** (a full superset view, same pattern as
the other three), **Analyze becomes the sole editable tab**.

**Total P/L addition mirrors Monitor Stocks exactly** -- `Total P/L =
Unrealized $ + actual Dividends Received (all-time)`. Needed a new
page-level `_dividends_received_by_symbol()` cached helper (xlsx +
live db blend, same source Monitor Stocks' V4.1 version uses) since
`core/rebalance.py`'s `get_dividend_holdings()` has no dividends-received
data of its own. `New Total P/L`/`New Total P/L %` added to
`apply_allocation()` in `core/rebalance.py` -- numerically equal to
Current Total P/L (buying more doesn't change unrealized $ or
dividends already received), only the `%` moves since cost basis grows.

**Beta was already-fetched, unused data** -- `market_data.fetch_stock_profile()`
already returns it, already merged into `holdings` via
`get_dividend_holdings()`, just never surfaced in `DISPLAY_COLS`/
`column_config` before this branch. Added to both Overview and Analyze.

**THB -> USD quick calculator is a standalone reference tool, not wired
to the actual `$` amount input** -- type a THB figure, read the USD
equivalent, then type that into the real field yourself. No auto-fill,
no saved state. Reuses the same `fetch_usd_thb_rate()` Dashboard's own
rate widget uses, but as an independent copy -- Dashboard's widget has
no explicit session-state key to safely share across pages.

**Summary KPIs redesigned**: replaced single-value-plus-delta-badge
metrics (`Expected Div/Mo: $265.61, +$11.03`) with explicit
side-by-side Current/New pairs, matching the `% allocated | %
remaining` row's existing visual pattern -- easier to read both
numbers directly rather than doing the subtraction mentally.

**A real Streamlit rendering bug, found and fixed across 4 pages**: any
`st.caption`/`st.markdown`/`st.info`/`st.success` string containing two
bare `$` characters gets its middle span silently treated as inline
LaTeX math by Streamlit's markdown renderer, producing broken green
monospace text instead of literal dollar signs. Found while collapsing
Rebalance's intro caption into an expander; the same 2-bare-`$` pattern
was then found and fixed proactively (not reported broken) in
`dashboard.py` (a conditional reconciliation note), `record_trade.py`
(the "Current position" info box), and `record_dividend.py` (the
"Saved N row(s)" success message) via `\$` escaping.

### Implementation

**`app_pages/rebalance.py`**: `DATA_FILE`/`DIVIDEND_ENTRY_TYPES`/
`_dividends_received_by_symbol()` (new, mirrors monitor_stocks.py);
`Dividends Received`/`Current Total P/L`/`Current Total P/L %` added to
`holdings` at the page layer; `Beta` added to `DISPLAY_COLS`/
`column_config`; 5-tab structure (Overview/Weight/Dividend
Impact/Performance/Analyze) -- Overview and the 3 focused tabs are
plain read-only `st.dataframe`, Analyze holds the `st.form` +
`st.data_editor` + Save; Summary section's `st.metric` calls split
into Current/New column pairs; THB calculator expander; intro caption
collapsed into an expander; `\$` escaping throughout.

**`core/rebalance.py`**: `apply_allocation()` gains `New Total P/L`/
`New Total P/L %`, requires `Dividends Received` already present in
the input `holdings` (caller's responsibility, documented in the
docstring).

**`app_pages/monitor_stocks.py`**: new `_blended_dividend_rows()`
(refactored out of the existing `_dividends_received_by_symbol()`,
row-level not pre-summed) backing a new Monthly Dividend bar chart
(same shape as Dashboard's own), scoped to the page's existing
`type_filter` category radio instead of a date range (this page has no
date picker).

**`app_pages/dashboard.py`, `record_trade.py`, `record_dividend.py`**:
`\$` escaping fix for the same Streamlit inline-math rendering bug.

### Testing and verification

231/231 tests passing (227 + 4 new for `apply_allocation()`'s Total
P/L behavior: equals-Current-dollar-amount, moves-toward-zero-percent,
zero-cost-basis-gives-NaN). Real broker-statement validation: the
Monthly Dividend chart's underlying blended-dividend computation was
checked line-by-line against the March 2025 official Alpaca/Dime!
broker statement PDF (`reports/2025/account_statement_947159514_20250331.pdf`)
and matched exactly -- both the month total ($278.92 net) and a
specific symbol (KLIP, $20.40) that had appeared to mismatch against
the user's separate manual Excel tracker. That tracker turned out to
be the less reliable source (a July 2026 backup file with its own
date-bucketing quirks), not the app.

### Considered and explicitly deferred

**A shared Save button across Overview and Analyze** -- considered
(technically feasible, since Streamlit tabs don't rerun the script on
switch, so two independent forms don't actually conflict), rejected in
favor of the simpler one-editable-tab design once the user proposed it
directly.

**Centralizing `_dividends_received_by_symbol()`/`DATA_FILE` into
`core/`** -- not done; matches this repo's existing precedent of
small, independently-cached, page-local copies of this same
xlsx-loading logic (already duplicated between `dashboard.py` and
`monitor_stocks.py` before this branch).

**Sharing Dashboard's USD -> THB rate widget with Rebalance's
calculator** -- not done; Dashboard's widget has no explicit
session-state key to read from another page reliably.

## V4.3.1: Rebalance & Reallocate Tab Reorder + Ex-Date Column

### Context

Two small follow-ups requested right after V4.3 shipped, applied
directly to `main` (no feature branch, per explicit user instruction)
rather than through the usual branch-cut/merge/tag cycle: reordering
Analyze to the first tab, and adding an `Ex-Date` column to the page.

### Design decisions

**Analyze moved to the first tab position** (before Overview) -- the
user reaches for it first since it's the only editable tab; no other
column/behavior changes.

**Ex-Date sourcing and highlight reuse Monitor Stocks' V4.2 pattern
exactly** -- `market_data.fetch_stock_profile()` already returns
`Ex-Date`, already merged into `holdings` via `rebalance.py`'s
`get_dividend_holdings()` profile merge (same situation `Beta` was in
before V4.3), just not previously surfaced on this page. Added to
Overview (keeping it the full superset view) and Analyze.

**Styler-based highlight confirmed safe on the editable Analyze tab**
-- read Streamlit's own installed source (`data_editor.py`) to confirm
`st.data_editor` accepts a `pandas.Styler`, applying its styles "only
to non-editable columns." Ex-Date is never one of Analyze's editable
columns (`% Reinvest`/`Bought?` only), so the same `_styled()` helper
(current-month amber background, `(v.year, v.month) == (today.year,
today.month)`) applies cleanly to both the read-only Overview
`st.dataframe` and the editable Analyze `st.data_editor`.

### Implementation

**`app_pages/rebalance.py`**: `Ex-Date` added to `DISPLAY_COLS` (after
`Beta`) and `TAB_COLUMNS["Analyze"]` (after `Beta`); new
`column_config["Ex-Date"]` entry (`DateColumn`, `DD/MM/YYYY`); new
`_styled()` helper applying the amber background via `pandas.Styler`,
used on both the Overview `st.dataframe` and Analyze `st.data_editor`;
`st.tabs([...])` order changed to Analyze first.

### Testing and verification

231/231 tests passing (no new tests -- this repo has no dedicated
`app_pages/` test files by convention; verified via `py_compile`,
local dev server visual check on all 5 tabs, and confirming Ex-Date
renders/highlights correctly on both Overview and Analyze). No
`core/db.py` or schema changes.

### Considered and explicitly deferred

**Full branch-cut/merge/tag ceremony** -- explicitly skipped at the
user's direct request ("fix in main git and put to github") for both
of these changes, given their small, low-risk, clearly-scoped nature.
Committed straight to `main`: `c9f423d` (tab reorder), `fa1a24d`
(Ex-Date column). Retroactively tagged `v4.3.1` when this doc gap was
closed.

## V4.4: Auto Trendline -- Pivot Point Support/Resistance Analysis

### Context

Finally builds the "automatic trend line drawing" item deferred at the
end of V4.2 (see that section's "Considered and explicitly deferred"
above) -- but as classic **Pivot Points** (`S3/S2/S1/Pivot/R1/R2/R3`),
not the linear-regression/cluster approach V4.2's proof-of-concept
explored. Landed on through real back-and-forth: a live 10-symbol
mockup shown in chat first (real 90-day OHLC via yfinance) to validate
the numbers and highlight convention, then an interactive layout
mockup (a standalone HTML/Canvas Artifact, since Artifacts can't load
the real `lightweight-charts` CDN script) to validate the 5-zone
Symbol Analysis page redesign cheaply before writing the real
multi-file build -- roughly 10 rounds of screenshot feedback against
that mockup before starting real implementation.

### Design decisions

**`Pivot = Avg Cost` (Cost/Sh), not the classic High/Low/Close
average** -- anchors every level to what was actually paid, not just
where price sits in its own recent range, so R/S levels double as a
buy/sell reference against cost basis.
`core/calculations.py::compute_pivot_points(high, low, pivot)`'s third
parameter is literally named `pivot`; the caller decides the basis.
Clamped and resorted so `S3<=S2<=S1<=Pivot<=R1<=R2<=R3` always holds,
even when Pivot sits entirely outside the High/Low range (confirmed
real on RKLB, whose cost basis below its 90-day range made the raw
formula produce a "resistance" below Pivot). The clamp/resort's "mid"
candidate was originally `sum(candidates) - min - max`, which a
real-data check (not the unit tests' round numbers) caught losing 1
float ULP of precision on AIQ when two candidates clamp to the exact
same value -- fixed with a branchless min/max median-of-three formula
instead, which only ever returns one of the three exact input floats.

**Monitor Stocks' Trendline tab**: all 52 holdings, Pivot Points
computed off a fixed **90-day rolling window** (`High90D`/`Low90D`,
piggybacking the window `History90D` already fetches -- no new
yfinance call). Amber cross-highlight (`_highlight_pivot_crosses`,
row-aware `Styler.apply(axis=1)`) on R1-R3 when Latest Price has
reached/crossed above, S1-S3 when reached/crossed below -- same amber
convention as V4.2's Ex-Date highlight. An `Action` column
("view →") navigates to the Symbol Analysis drill-down page via
`st.dataframe(..., on_select="rerun", selection_mode="single-cell")`
+ `st.switch_page(..., query_params=...)` -- **not** a `LinkColumn`,
which was tried first and confirmed broken by this app's auth gate (a
`LinkColumn` href is a real `<a>` tag inside the grid's own iframe, so
clicking it triggers a full browser navigation, blowing away session
state and never reaching `st.navigation()`'s router since the auth
check's `st.stop()` runs first).

**Symbol Analysis, a 5-zone redesign** (`app_pages/symbol_analysis.py`
+ `app_pages/components/trendline_chart/`, reached via Monitor Stocks'
"view" cell or directly from a new "Analysis" sidebar group):

- **Zone 1** -- category filter (reusing Monitor Stocks' own
  Dividend/Growth/Others vocabulary) -> symbol picker (skipped when
  arriving via `?symbol=`) -> a stats row (Latest Price, Cost/Sh,
  Shares, Unrealized $, Unrealized %, the last two using Monitor
  Stocks' own `delta_color="off"` cross-reference convention).
- **Zone 2** -- three independent controls, TradingView-named:
  **Chart type** (Candlestick/Heikin Ashi/Line), **Interval** (Day/
  Week/Month -- what one bar represents; "minute" deliberately not
  offered, since this app only ever fetches daily OHLC), and
  **Timeline** (1M/3M/6M/YTD/1Y/2Y/All -- how much history is shown).
  A 5-year `HISTORY_DAYS` fetch covers every Timeline option in one
  network call; "All" means the full ~5-year fetch, not literally
  every day since the symbol started trading.
- **Zone 3** -- the chart itself (`trendline_chart` custom component,
  `lightweight-charts` under a hand-written Streamlit postMessage
  bridge, same technique as a sibling standalone project's
  `lab_chart/app.js`): draggable R1-R3/S1-S3 price lines (Pivot is
  always locked -- it's a fact, not a target), a non-draggable Latest
  Price reference line, per-level **×** delete buttons (real
  positioned DOM overlays, kept in sync via `requestAnimationFrame`
  since the library has no "price scale changed" event to hook), an
  **MA 50/100/200** overlay (always real Close, never Heikin
  Ashi-smoothed), and Show R/S / Show Latest / Show Cost/Sh / **Lock
  R/S levels** checkboxes (lock blocks dragging only -- delete stays
  live, since removing a level is always deliberate). Manual
  number-input editing (7 fields, pre-filled from the auto-calculated
  values) stays alongside dragging as a keyboard-accessible
  alternative. Zoom/pan/crosshair/axis-drag-to-stretch are native
  `lightweight-charts` behavior, no extra code. **R/S levels follow
  the selected Timeline's real High/Low**, not a fixed window --
  switching Timeline genuinely recomputes the levels, diverging from
  Monitor Stocks' table (which keeps a fixed 90-day window by design).
  Drag/delete/hit-testing use the Pointer Events API with
  `setPointerCapture`, not raw mouse events on `window` -- Streamlit's
  `declare_component` always iframe-isolates a component, so a fast
  drag whose release lands outside the iframe can silently miss a
  plain `mouseup` listener, leaving the drag permanently stuck. (This
  exact bug was first found and fixed in the design-mockup Artifact,
  which is *also* iframe-rendered for the same reason -- porting the
  fix into the real component preemptively, rather than waiting to
  hit it live, once the shared root cause was recognized.)
- **Zone 4** -- a Stochastic oscillator (`%K`/`%D`, standard 14/3
  settings), a second `lightweight-charts` instance inside the same
  component, time-axis-synced to the main chart both ways. Always real
  OHLC, resampled to the selected Interval, never Heikin Ashi-smoothed.
- **Zone 5** -- a Level/Price/Total P/L/% table (Total P/L = "if price
  reached this level and I sold my current position there," scaled by
  a **% to sell** slider + number input + a "= N of M shares" readout;
  % is per-share and doesn't scale with the simulator). Live BUY/SELL
  highlight reuses Monitor Stocks' own row-aware Styler technique --
  this **is** the BUY/HOLD/SELL signal (originally scoped as a
  separate badge, resolved as a table highlight instead: richer than a
  flat 3-tier label, since it lights up per-level rather than
  collapsing a deep cross into the same verdict as a shallow one).
  Each R/S row also shows a touch count ("R1 (4 touches)") -- a rough
  strength indicator (`count_touches`, floored at 2, 1.2% tolerance --
  a first-pass heuristic carried over from the mockup, not
  independently tuned against real data).

**Levels persist to a new `trendline_levels` table** (one row per
symbol, `is_override` flag distinguishing "auto-calculated, last
seen" from "user deliberately moved/typed this"), upserted on every
meaningful render -- not because notifications are being built now,
but so that future feature doesn't need this page rebuilt to support
it. Scoped to symbol only, not per-Timeline: reflects "the levels last
viewed for this symbol," which is what a future notification checker
would scan, not a per-Timeline history.

### Implementation

- **`core/calculations.py`**: `compute_pivot_points` (existing,
  precision-fixed as above), `compute_stochastic_oscillator`,
  `compute_moving_average`, `resample_ohlc` (Day/Week/Month via
  pandas' own `.resample()`), `to_heikin_ashi` (recursive, a plain
  Python loop -- genuinely sequential, not vectorizable), and
  `count_touches`.
- **`core/db.py`**: `trendline_levels` table,
  `save_trendline_levels()`/`fetch_trendline_levels()`, matching
  `set_symbol_type()`/`fetch_symbol_types()`'s upsert pattern exactly.
- **`core/market_data.py`**: `fetch_stock_profile()` gained
  `High90D`/`Low90D` (aggregates of the already-fetched 90-day
  history, no new call); new `fetch_price_history(symbol, days)` for
  the drill-down page's own longer, single-symbol OHLC fetch.
- **`app_pages/monitor_stocks.py`**: Trendline tab + Overview
  superset columns, `_highlight_pivot_crosses`, the `Action`
  cell-selection navigation.
- **`app_pages/symbol_analysis.py`**: the 5-zone page, new "Analysis"
  sidebar group (`dashboard_app.py`).
- **`app_pages/components/trendline_chart/index.html` +
  `trendline_chart_component.py`**: the chart component described
  above. Returns `{"action": "drag", "levels": {...}}` or
  `{"action": "delete", "name": "R1"}` (or `None` most reruns) --
  Python owns all state (visibility/lock/deleted levels/overrides),
  the component is a renderer plus a drag/delete event source, not an
  independent state holder.

### Testing and verification

273 tests passing (`compute_pivot_points`'s existing suite plus new
coverage for `compute_stochastic_oscillator`, `compute_moving_average`,
`resample_ohlc`, `to_heikin_ashi`, `count_touches`, and
`trendline_levels`'s save/fetch, including a regression test locking
in the floating-point precision fix using AIQ's real
High/Low/Pivot values). `py_compile` on every changed file; JS syntax
verified via Node's `new Function()` on the component's script.
Real-data smoke tests (outside Streamlit, against live Turso holdings
+ live yfinance data, not just synthetic unit-test numbers) run the
full pipeline -- Pivot Points, MA, Stochastic, touch counts, Heikin
Ashi, Interval resampling, and a real `trendline_levels` DB
round-trip -- across 6 real held symbols and every Timeline x
Interval x Chart Type combination; this is what caught the AIQ
precision bug in the first place. Local dev server (port 8502)
started clean on every change. Not independently verified: an actual
browser click-through of the finished page (handed to the user as
this feature's own UI test, same as every other version's manual
verification step).

### Considered and explicitly deferred

**"Line" chart type doesn't get its own distinct visual treatment
beyond a straight Close-price line** -- built as specified, no further
polish (e.g. area fill) requested.

**Notification delivery itself** -- `trendline_levels` establishes the
durable storage a future price-crossed-a-level checker would read
from; the checker/scheduler/delivery mechanism is out of scope here.

**New/prospective (not-yet-held) stock support** -- raised and
designed early (Pivot = Latest Price for an unheld symbol), then
explicitly dropped: "just focus on holding stocks in portfolios for
now, not new stock." The existing `if position_row.empty: st.stop()`
guard is unchanged.

**Per-Timeline level history in `trendline_levels`** -- the schema
is one row per symbol; a Timeline switch overwrites that row with
whatever's currently shown, rather than keeping a separate saved set
per Timeline. Revisit if the future notification feature turns out to
need Timeline-specific watching.

**Overview's duplicate "Cost/Sh" columns** -- Overview's original,
pre-existing `Avg Cost` column (labeled "Cost/Sh" via its own
long-standing `column_config`) now sits alongside the Trendline
columns' `Pivot` (also relabeled "Cost/Sh", since `Pivot = Avg Cost`
exactly). Both hold identical values, so not factually wrong, just
visually redundant -- flagged, not resolved.

## V4.4 (continued): Reference Line Consolidation

Same branch (`v4.4-support-resistance-analysis`), same unmerged version --
not a separate follow-up version number. (Note for future reference:
`docs/VERSION_CONTROL.md`'s own quick-plan note already reserves "4.4.1"
for a different, not-yet-built feature -- bio login -- so this section is
titled to avoid that collision rather than implying a `v4.4.1` branch that
was never cut.)

### Context

After V4.4 shipped (Pivot Points R1-R3/S1-S3, Zones 1-5), the Symbol
Analysis chart grew three more overlays in quick succession, each real
and independently validated: a fragment-scoping fix for the
double-rerun-per-drag pattern (`@st.fragment` + `st.rerun(scope="fragment")`,
after discovering Streamlit fragments can't render widgets into
externally-created containers -- forced Chart Type/Interval/Timeline
into the same fragment as the toggle controls, a documented tradeoff);
UI polish (removed manual number-input level editing in favor of
drag-only + Reset/Restore, MA 100 default-on, Timeline default YTD); a
TradingView-style single-row toolbar (from a draft mockup the user
reviewed and gave feedback on before real implementation); a swing-based
diagonal **Trend Line** overlay (`find_swing_points`/
`compute_swing_trend_lines` -- connects the 2 most recent confirmed
swing highs/lows); horizontal **S/R Zones** (`cluster_price_levels`/
`compute_horizontal_sr_zones` -- clusters repeated swing highs/lows,
top 2 per side); and a **Nearest Resistance/Support** readout
(`find_nearest_levels`).

A real bug was found and fixed along this arc via the user's own
screenshots (not synthetic tests): the Trend Line looked visually
identical across every Timeline, because swing detection used a fixed
window (3) -- "2 most recent swings" trivially favored the same short-
term squiggles regardless of how wide the Timeline's search range was.
Fixed by scaling the window with how many bars are actually in the
selected Timeline (`min(25, max(3, bars_in_range // 25))`), reused by
every swing-based feature afterward so the bug couldn't recur.

By the time Nearest R/S shipped, the chart had **four** separate line
concepts stacked on top of each other (Pivot Points anchored to Cost/Sh,
diagonal Trend Line, clustered S/R Zones, plus the readout) -- reported
back by the user as "I don't think that was what I want" immediately
after testing it live. Discussed item-by-item (a 10-point list covering
selection logic, manual editing, persistence, and UI); the real ask was
a **single, consolidated** line concept, not a 5th feature added on top.

### Design decisions

**One concept -- "Reference Lines" -- replaces Pivot Points R1-R3/S1-S3,
Trend Line, and S/R Zones entirely** on the Symbol Analysis chart (old
code commented out in `trendline_chart/index.html`, not deleted). A
Reference Line is a confirmed swing high/low (reusing
`find_swing_points`) selected by **proximity to current price** --
resistance candidates are swing highs above `latest_price`, support
candidates are swing lows below it, each sorted nearest-first and
capped at 2 per side (`compute_reference_lines`). A side with nothing
nearby (e.g. price at a new high) simply has no line -- a free
consequence of the above/below split, not a special case. Cost/Sh
(`avg_cost`) stops being a computed "Pivot" level and is passed to the
chart directly as its own fact, alongside Latest Price -- both
non-draggable.

**Side is derived live from price, never stored.** A line's color
(red/green) and its Zone 5 table classification come from `price vs.
latest_price` at render/drag time, not a fixed field -- so a line
dragged (or that the market moves) across `latest_price` recolors
correctly with no special-casing, and incidentally reproduces a real
TA principle for free (a broken resistance becomes support). One
consequence embraced deliberately: a "reached" highlight state is
structurally impossible under this rule (the instant price reaches a
line, it reclassifies), so Zone 5's table highlights the *nearest*
line on each side instead of trying to detect a crossing.

**Captured at a moment, not auto-recomputed on navigation** -- revised
after the user flagged that keying state by `(symbol, Timeline,
Interval)` meant simply browsing to a different Timeline silently
swapped in a new set. State is keyed by **symbol only**; switching
Chart type/Interval/Timeline only changes what the chart displays, never
the captured lines. A **"Regenerate"** button re-runs
`compute_reference_lines()` against whichever Timeline/Interval is
selected *at that moment* and overwrites the whole set -- the deliberate
capture action. First-ever view of a symbol (nothing captured yet, in
session state or the DB) auto-runs Regenerate once so the chart isn't
empty; every change after that is explicit.

**Full manual editing**: drag (id-keyed, not name-keyed, since lines
are created/deleted freely -- a small per-symbol id counter in session
state), delete (×, reusing the existing per-level button/positioning
mechanism), and **create** (new -- a "+ Add Reference Line" button
places one 2% above current price, dragged into place; deliberately a
button rather than click-on-chart, to reuse the existing drag protocol
instead of building new click-to-price coordinate handling).

**Persistence: a new `reference_lines` table** (one row per line,
variable count, keyed by symbol only -- not the fixed 7-column shape
`trendline_levels` used), `captured_timeline`/`captured_interval`
stored as informational-only metadata (a caption, not part of the
identity). `trendline_levels` and its functions are left in place,
unused, rather than migrated or dropped.

### Implementation

- **`core/calculations.py`**: `compute_reference_lines(dates, high, low,
  latest_price, window, search_from, max_per_side=2)`. `find_swing_points`,
  `compute_swing_trend_lines`, `cluster_price_levels`,
  `compute_horizontal_sr_zones`, `find_nearest_levels` all stay, unused
  by `symbol_analysis.py` after this change.
- **`core/db.py`**: `reference_lines` table, `save_reference_lines()`/
  `fetch_reference_lines()`.
- **`app_pages/components/trendline_chart/index.html`**: one dynamic-count
  price-line renderer (id-keyed drag/delete, color + price-tag %
  computed live from price vs. latest price) replaces the fixed-name
  Pivot Points renderer, the Trend Line series, and the S/R Zones
  renderer -- all three kept as one commented-out block at the bottom of
  the file, not deleted.
- **`app_pages/components/trendline_chart_component.py`**: `levels`
  (dict)/`trend_lines`/`show_trend_lines`/`sr_zones`/`show_sr_zones`
  params replaced with `reference_lines` (list)/`show_reference_lines`/
  `cost_per_share`.
- **`app_pages/symbol_analysis.py`**: toolbar down to 7 columns (Chart
  type/Interval/Timeline/Levels popover/Reference Lines toggle/Lock/
  Indicators); Zone 5's P/L table rewritten to iterate the Reference
  Line list instead of the fixed R3..S3 rows (built in the same round
  as the chart/toolbar rewrite once it became clear the table couldn't
  avoid touching the same state without crashing).

### Testing and verification

299 tests passing (6 new for `compute_reference_lines`). `py_compile`
+ Node `new Function()` JS syntax check on every change. Real-data
smoke tests against real Turso holdings + live yfinance data at each
stage, including a printed side-by-side comparison of the new
proximity-based selection against the old Trend Line/S/R Zones output
before any UI depended on it. Streamlit's `AppTest` harness ran the
actual page script (not just the pure calculation functions) against 5
real symbols with zero exceptions, including specifically re-testing
the "load an already-captured set back from the DB" path, not just
first-time auto-capture -- caught and fixed one real inconsistency this
way (the DB-loaded and freshly-captured paths formatted the "captured
on" date differently).

Two real bugs found via live user testing after all automated checks
passed, both fixed and re-verified:
- **Every drag caused a visible whole-toolbar flash.** Root cause:
  `save_reference_lines()` did a `DELETE` + a separate `executemany`
  INSERT, each its own network round trip to the remote Turso dev
  instance (~1.6s combined) -- and this write runs synchronously inside
  the same fragment rerun that redraws the chart after a drag. Measured
  directly against the real database before/after; fixed by batching
  both statements into one `executescript()` call (~500ms, matching the
  old single-upsert `save_trendline_levels()` speed). Values are inlined
  as escaped SQL literals rather than parameter-bound, since
  `executescript()` doesn't support `?` binding across statements --
  safe here since every inlined value is either a computed float/int or
  one of a small fixed set of internal Timeline/Interval labels, never
  freeform user text; verified with a value containing an embedded
  quote.
- **Clicking a line's × did nothing.** The delete button sits directly
  on top of its line, and the chart's drag-detection listener runs in
  the pointerdown event's *capture* phase -- which fires before the
  click ever reaches the button's own listener. The drag handler was
  finding the line underneath the button, calling `stopPropagation()`,
  and swallowing the click before delete ever ran. This bug existed
  identically in the original Pivot Points delete buttons too (same
  architecture), just never specifically caught before. Fixed by
  checking `event.target.closest(".level-delete-btn")` first and
  stepping aside if the click actually landed on a delete button.

### Considered and explicitly deferred

- **A portfolio-wide summary table** ("reference column... next focus,"
  so every held symbol's nearest Reference Line is scannable in one
  table, likely on Monitor Stocks) -- explicitly requested as a later
  step, not this round. `fetch_reference_lines()` is what it would
  query.
- **Notification delivery** -- unchanged from V4.4's own deferred note;
  `reference_lines` (superseding `trendline_levels` for this purpose)
  is the durable storage a future price-crossed-a-line checker would
  read from.
- **Minimum spacing between the 2 auto-selected candidates on a side**
  -- discussed directly (a close pair could waste a slot on a
  near-duplicate); explicitly kept simple (plain closest-N, no spacing
  rule) per the user's own choice.

## V4.4.1: Monitor Stocks Reference Line Summary, Highlight Tab, Overall Rename

Branch `v4.4.1-reference-line-summary`, cut from `main` after V4.4 merged
in (`23cf008`, tagged `v4.4`). Numbered `4.4.1` rather than the
originally-discussed `4.5` -- simply the next thing built after v4.4 in
chronological order, matching how every other `x.y.z` number in this
project has been assigned (see `docs/VERSION_CONTROL.md`'s Branches
table for the renumbering note). Not to be confused with the *other*
`4.4.1` mentioned in `docs/VERSION_CONTROL.md`'s old quick-plan note --
that was a placeholder reservation for biometric login, which never got
built under that number and remains unscoped.

### Context

V4.4 shipped per-symbol Reference Lines (swing highs/lows nearest to
current price, captured at a moment, drag/delete/create-editable) on a
new per-symbol Auto Trendline page -- but only ever for a symbol you'd
actually visited. Immediately flagged as the next real gap (already
named in V4.4's own "Considered and explicitly deferred" note): can the
"nearest Reference Line" reading exist for every held symbol as one
table, without opening each symbol's own page first? Confirmed via a
read-only chat preview (`compute_reference_lines()` run fresh against
all ~52 real holdings) before this branch was cut.

Built as three "Improvements" on the same branch, requested and
implemented in order, followed by a fourth tweak round based on live
testing feedback against the running app.

### Design decisions

**Improvement 1 -- Monitor Stocks "Reference Lines" tab.** Reads from
the persisted `reference_lines` table rather than recomputing fresh
every render; a held symbol with no captured row yet is auto-captured
on first load (YTD/Daily basis, same as a never-visited symbol on its
own page) -- the whole point of the tab. Two new nullable columns on
`reference_lines`: `captured_side` (`'resistance'`/`'support'`, set once
at capture time from price vs. `latest_price`, permanent -- distinct
from the per-symbol chart's own *live*-derived side used for coloring)
and `passed_at` (set the first time a line is observed crossed, cleared
only by a fresh Regenerate/drag/delete/add on that symbol's own page).
`nearest_reference_cell()` (`core/calculations.py`) picks the nearest
captured line per side and always shows a **live** reading
(`"$123.45 (+2.1%)"`, recomputed every render) with `passed_at` returned
separately as a real `pd.Timestamp` rather than baked into the string --
went through two rounds of user-driven redesign before landing here (an
earlier version replaced the whole cell with `"passed: dd/mm/yyyy"` on
crossing; the live-reading-plus-separate-column shape was chosen so the
date stays independently sortable). A self-healing backfill in
`mark_reference_lines_passed()` derives `captured_side` for any legacy
row saved before this column existed, the first time such a row is
seen -- caught live via a real-data smoke test showing several
already-captured symbols (AIQ, AMZP, ARM, BMY, PLTR) silently reading
"--/--" post-migration.

**Improvement 2 -- "Highlight" tab.** Pulls Ex-Date, Expected Div/Mth,
Total P/L(%), Dividend Yield %, and the two Reference Line columns
together from across the other tabs into one "where do I need to pay
attention" view -- no new computation, every column already exists
elsewhere. Validated the page's column-presence-driven styler pattern
(`if "<column>" in cols: ...`, keyed off which columns a tab happens to
include, not the tab's name) generalizes cleanly to a tab mixing columns
from several sources: Ex-Date's and the Reference Line highlight both
"came for free" once their columns were added to this tab's list.

**Improvement 3 -- rename "Overview" to "Overall".** `TAB_COLUMNS`'s
dict key change (`st.tabs()` reads the keys directly, so this also
renames the visible tab label); the two new Reference Line columns
appended so "shows every column" stayed literally true.

**Tweak round** (live-testing feedback against the running app, after
all three Improvements were built and committed):
- **Highlight moved to the "Nearest Resistance/Support" cells
  themselves**, not the "Passed R/S" date column. Needed each side's
  own `passed_at` independently (a shared "Passed R/S" column can only
  ever show the more-recent of the two dates, not which side it
  belongs to) -- solved by returning two hidden helper columns
  (`_R Passed At`/`_S Passed At`) from `_cached_reference_line_summary`,
  included in the `table` DataFrame passed to `st.dataframe()`'s
  Styler but excluded from the visible grid via `column_order=cols`
  (a documented Streamlit parameter: columns present in the data but
  left out of `column_order` are hidden, while still fully readable by
  a `.style.apply(..., axis=1)` function). `_highlight_passed_reference_line`
  (column-aware, applied to "Passed R/S") was removed entirely in favor
  of row-aware `_highlight_passed_nearest_reference`.
- **"Highlight" moved to the leftmost tab position** (`TAB_COLUMNS`
  dict order = tab order) as the most-used view.
- **"Overall" dropped its Pivot Points columns** (S3/S2/S1/Pivot/R1/R2/R3)
  -- Nearest Resistance/Support already cover "where's the watch-worthy
  level" more directly; the full Pivot Points ladder stays on the
  dedicated Trendline tab. Pivot itself was dropped too (not explicitly
  asked, flagged to the user) since it's a plain duplicate of the
  already-present "Avg Cost" column (both share the "Cost/Sh" label)
  once its S/R siblings are gone.
- **Auto Trendline's own Zone 5 table gets a "Passed R/S" column**,
  matching Monitor Stocks' data exactly -- looked up per line by price
  from the DB (not recomputed), after calling
  `db.mark_reference_lines_passed({symbol: latest_price})` for that one
  symbol so a symbol viewed directly (never through Monitor Stocks' own
  5-minute-cached batch check) still gets an up-to-date reading.
  Deliberately does *not* get the amber cell highlight Monitor Stocks
  has -- V4.4's own design note already established that a "reached"
  highlight is structurally impossible under Zone 5's live-derived-side
  rule (the row's Level label itself flips from Resistance to Support
  the instant price crosses it), unchanged by this round; only the date
  column was added.

### Real bug found and fixed (via the Zone 5 "Passed R/S" round above)

Visiting a symbol's Auto Trendline page in a **fresh session** --
without editing anything -- silently reset that symbol's whole
`passed_at` state to null. Root cause: the DB-persistence block's
snapshot-equality guard (added in V4.4 specifically to stop *unrelated*
reruns from re-saving identical values) compares against
`st.session_state[save_snapshot_key]`, which the DB-hydration path
(loading a symbol's already-captured lines fresh from the DB into
session state) never seeded -- so the very first render of any fresh
session always looked like "these values changed," triggering a resave,
and `save_reference_lines()` unconditionally nulls `passed_at` on every
save (correct for a real edit, wrong for a passive load of unchanged
data). Existed since V4.4 shipped `passed_at`'s predecessor concept was
introduced in this branch; invisible until now because nothing
previously displayed `passed_at` on this page. Fixed by seeding
`save_snapshot_key` at hydration time to match what was just loaded, so
the guard correctly recognizes "nothing changed" on first render too.
Verified end-to-end with a real held symbol (XLP) that had a genuine
`passed_at` on record: confirmed it survived a fresh-session page visit
after the fix (previously confirmed it did *not* survive, before the
fix, via a real symbol -- RKLB -- whose already-recorded `passed_at`
was incidentally wiped by this exact bug during that verification pass
and had to be manually restored afterward). One known, accepted loose
end from that incident: RKLB's `$80.00` line's `captured_side` is left
as `resistance` (the value it flipped to at the moment of the wipe,
derived live from price at that instant) rather than restored to
`support` -- cosmetic only (Monitor Stocks currently groups that one
line under "Nearest Resistance" instead of "Nearest Support" for RKLB
specifically), not corrected since it wasn't part of what was asked.

### Testing and verification

317 tests passing (18 new: `TestReferenceLines`/`TestMarkReferenceLinesPassed`
in `tests/test_db.py`, `TestNearestReferenceCell` in
`tests/test_calculations.py`). `py_compile` on every changed file.
Streamlit `AppTest` run against real Turso + yfinance data after each
Improvement and after the tweak round, checking tab order, exact column
lists, and zero exceptions each time -- caught the fresh-session
`passed_at`-wipe bug described above via a real before/after data
comparison, not a synthetic test.

### Considered and explicitly deferred

- **Only the single nearest captured line per side is tracked/shown**
  in Monitor Stocks' summary columns -- unchanged from Improvement 1's
  original scope; a symbol with 2 captured resistance lines only
  surfaces the nearer one there (both are still visible, and now both
  carry their own "Passed R/S" date, on that symbol's own Auto
  Trendline Zone 5 table).
- **No auto-expiry of a "passed" state** -- stays frozen indefinitely
  until a manual Regenerate/drag/delete/add, not after some time
  window.
- Biometric login remains fully unscoped, deliberately deferred to its
  own future branch (see `docs/VERSION_CONTROL.md`'s quick-plan note).

## V4.5: Reduce Redundant Reloads + Durable yfinance DB Cache

Branch `v4.5-yfinance-cache`, cut from `main` after V4.4.1 merged in.
Originally planned as two improvements on one branch (yfinance
caching + biometric login, user's explicit choice to combine rather
than split), but biometric login was deferred to its own future
branch before any of it was built -- the branch was renamed from
`v4.5-yfinance-cache-and-bio-login` to match, so only what actually
shipped is reflected in its name.

### Context

User asked directly why the app "always reloads" navigating between
Dashboard, Monitor Stocks, etc., and whether it's fixable. Traced (via
grep across `app_pages/` and `core/db.py`, not guessed) to three
separate, concrete causes:

1. `init_db()` ran fully, unconditionally, on every single rerun --
   called at `dashboard_app.py`'s module level with no guard, so every
   navigation or widget interaction re-executed the whole
   `SCHEMA_STATEMENTS` loop (one real Turso round trip per `CREATE
   TABLE` statement) plus the reference_lines migration check.
2. `db.fetch_trades()`/`fetch_dividends()`/`fetch_symbol_types()` were
   deliberately uncached (so a just-saved trade shows up immediately),
   but were called uncached from **8 different pages** -- Dashboard,
   Monitor Stocks, Auto Trendline, Record Trade, Record Dividend,
   Allocation Type, Reconciliation, Rebalance -- meaning every one of
   those loads paid a real Turso round trip even when nothing had
   changed.
3. yfinance itself was already cached (`st.cache_data(ttl=300)`), so
   it wasn't the main cause of the day-to-day feeling -- but that
   in-memory cache starts empty on every fresh process, which is
   exactly what turned a real production incident (Yahoo Finance
   rate-limiting Streamlit Community Cloud's shared IP right after
   V4.4.1's first deploy) into every yfinance-derived column going
   blank app-wide, confirmed not a code defect (the identical fetch
   worked cleanly from a local machine at the same moment).

User confirmed via AskUserQuestion: fix all three together as one
improvement, and for #2, use cache-and-invalidate-on-write (not a
short TTL) so a save is never stale, not even briefly -- same pattern
this app already used for yfinance's own "Refresh now" button.

### Design decisions

**#1 -- session-scoped `init_db()`.** Wrapped in a `st.session_state`
guard in `dashboard_app.py`: runs exactly once per browser session
instead of every rerun. A genuinely fresh session still initializes
its schema correctly, since the guard is per-session state, not a
one-time global flag.

**#2 -- `cached_db.py`** (new file, project root -- not `core/` since it
needs a `streamlit` import, which `core/` deliberately avoids; not
`app_pages/` since it's shared infrastructure, not a page). Three
`@st.cache_data`-wrapped readers (`cached_fetch_trades()`,
`cached_fetch_dividends()`, `cached_fetch_symbol_types()`, each a thin
wrapper around the matching `core.db` function) plus matching
`invalidate_trades()`/`invalidate_dividends()`/`invalidate_symbol_types()`
functions. Every read call site across all 8 pages swapped to the
cached version; every **write** call site (found via grep:
`insert_trade`/`insert_trades_bulk`/`delete_trade`/
`delete_trades_by_source`, `insert_dividend`/`insert_dividends_bulk`/
`delete_dividend`/`delete_dividends_by_source`, `set_symbol_type`/
`clear_symbol_type`, and `mark_reconciled_bulk` -- which also writes to
`trades`/`dividends` directly and needed the same treatment) gets the
matching `invalidate_*()` call right after the write succeeds. Only 3
files (`record_trade.py`, `record_dividend.py`, `allocation_type.py`,
plus `reconciliation.py` for `mark_reconciled_bulk`) have write call
sites, so this stayed a contained change despite touching every page
as a reader. Verified directly against real data, not just unit
tests: a write without invalidating stays invisible on the next read
(proves the cache is real), then `invalidate_trades()` makes it appear
immediately (proves invalidation actually works) -- both halves
proven, not assumed.

**#3 -- `market_profile_cache` table**, one new table in the existing
Turso database (created automatically via `init_db()`'s existing
`CREATE TABLE IF NOT EXISTS` loop, same as every other table -- no
manual Turso step). `save_market_profile_cache()`/
`fetch_market_profile_cache()` in `core/db.py`, same shape as
`save_reference_lines`/`fetch_reference_lines` (`INSERT OR REPLACE`
upsert batched into one `executescript()` call, since `symbol` is the
table's primary key -- always one row per symbol). Orchestration
stays in `app_pages/monitor_stocks.py`'s existing
`_cached_fetch_stock_profile` (the only caller of
`fetch_stock_profile`), matching how `_cached_reference_line_summary`
already orchestrates both `market_data` and `db` calls at the page
level rather than teaching `core/market_data.py` about persistence.
`calculations.apply_market_profile_fallback()` (new, pure, no
Streamlit/DB import) does the actual merge: a row's live fetch counts
as failed when `Latest Price` is NaN -- the one field
`fetch_stock_profile`'s success branch always sets and its `except`
branch never does, a more reliable signal than `Description` (which a
genuine success could theoretically still leave blank). A failed row
with a cached counterpart gets every yfinance-derived field replaced
from the cache and `Stale=True`; a failed row with nothing ever
cached stays blank, exactly like before this existed -- no
regression, just a better result when something WAS captured before.
Rows that succeed live are upserted back into `market_profile_cache`
right after (only the successful ones, so a still-blocked symbol never
overwrites a real captured value with another blank). Monitor Stocks
shows a warning caption naming how many symbols fell back, so stale
data reads as "we know, here's what we last captured" rather than
silently pretending to be current.

Deliberately scoped to `fetch_stock_profile()` only (Description/
Sector/Beta/Dividend fields/90D history) -- `fetch_price_history()`
(candlestick OHLC data, used by Auto Trendline's chart) is NOT
DB-cached this round; see Considered and deferred.

### Implementation

- **`dashboard_app.py`**: `init_db()` call wrapped in a
  `st.session_state` guard.
- **`cached_db.py`** (new): cached readers + invalidate functions for
  trades/dividends/symbol_types.
- **`core/db.py`**: `market_profile_cache` added to `SCHEMA_STATEMENTS`;
  `save_market_profile_cache()`, `fetch_market_profile_cache()`.
- **`core/calculations.py`**: `apply_market_profile_fallback()`.
- **`app_pages/monitor_stocks.py`**: `_cached_fetch_stock_profile`
  orchestrates fetch -> fallback-merge -> upsert; a `Stale`-count
  warning caption added near the existing "Last refreshed" caption.
- **Every `app_pages/*.py` file** reading trades/dividends/
  symbol_types swapped to `cached_db.cached_*()`; **`record_trade.py`**,
  **`record_dividend.py`**, **`allocation_type.py`**,
  **`reconciliation.py`** add the matching `invalidate_*()` calls.

### Testing and verification

329 tests passing (12 new: `TestMarketProfileCache` in
`tests/test_db.py`, `TestApplyMarketProfileFallback` in
`tests/test_calculations.py`). `py_compile` on every changed file.
Real-data verification at every step, not just synthetic unit tests:
the cache-and-invalidate mechanism proven against a real throwaway
trade insert/delete on the dev Turso branch; a real `fetch_stock_profile()`
call for AAPL/SGOV round-tripped through `save_market_profile_cache`/
`fetch_market_profile_cache` correctly (real Beta, real 90-day history,
real dividend fields); a simulated live-fetch failure for AAPL
correctly fell back to its real just-cached values with `Stale=True`,
while SGOV (which succeeded live) was left untouched. `AppTest` runs
against real data at every step -- all 8 touched pages, plus a full
Monitor Stocks run across all ~52 real holdings -- zero exceptions
throughout.

### Considered and explicitly deferred

- **Biometric login** -- originally this branch's planned Improvement
  2, deferred to its own future branch before any of it was built
  (branch renamed to drop "and-bio-login" from its name to match).
  Number to be decided when actually built, not reserved in advance.
- **`fetch_price_history()` (candlestick OHLC data) is not DB-cached**
  -- much larger per-symbol volume (up to 1825 daily bars) than the
  profile row, wasn't what broke in the actual incident, and the
  existing per-symbol try/except in `fetch_stock_profile`/callers
  already degrades reasonably. Revisit if this becomes a real pain
  point on its own.
- **`rebalance.py`'s `_dividends_received_by_symbol()` and
  `monitor_stocks.py`'s `_blended_dividend_rows()`** each wrap their
  own dividends read in a separate, indefinitely-cached
  `@st.cache_data` function -- `cached_db.invalidate_dividends()`
  clears `cached_fetch_dividends()` itself, but not these two outer
  wrappers, so a saved dividend's dollar amount in those two specific
  figures could stay stale for the rest of a session. Pre-existing
  gap (predates this branch), not made worse by this change, not
  fixed either -- flagged for a possible future fix.
- **No deeper staleness UX** (e.g. per-cell "as of" tooltips, an
  age-based color warning) beyond the simple warning caption -- keep
  the first version simple, iterate if that's not enough in practice.

## V4.5.1: DB-First Monitor Stocks Profile Fetch + Dashboard Rate Refresh

Branch `v4.5.1-fetch-data-improvements`, cut from `main` after V4.5
merged in. "Fetch data & small improvement" -- numbered `4.5.1` as a
natural continuation of V4.5's own theme, assigned now that it was
actually being built, not reserved in advance.

### Context

User asked to consult (explicitly, before any code) about reducing
yfinance download time further: keep a "global setting" so data
that's already been fetched doesn't need fetching again every load,
with a "Refresh" button and a label showing when data was last
fetched. Traced against what V4.5 already built: Monitor Stocks'
profile-data fetch (`_cached_fetch_stock_profile`) still tried yfinance
live on (roughly) every 5-minute window and only fell back to
`market_profile_cache` if that attempt failed -- fixed the "everything
goes blank" incident, but still meant a real network round trip on
essentially every normal page load.

Confirmed via discussion (AskUserQuestion, three separate times across
this branch):
1. **Behavior model**: DB-first always, live fetch only on explicit
   Refresh (not a lengthened TTL, not a separate toggle).
2. **Scope**: Monitor Stocks profile data now; Auto Trendline's
   price-history/chart data -- a real time-series table, incremental-
   fetch design, and stock-split revision risk, meaningfully bigger --
   sequenced as its own future branch instead of built alongside.
3. **"Last refreshed" label**: "Oldest + warning" style, confirmed with
   concrete chat mockups (real timestamps, not abstract) before
   building -- the main line always pairs the absolute timestamp with
   relative time (covers both "just refreshed" and "uniformly stale,
   no single outlier" -- a case the warning-line-only framing alone
   would have missed), a second line names a genuine outlier symbol
   only when one exists.

Once built, the user separately asked for the same Refresh/label
pattern on Dashboard's USD/THB rate, and asked a scoping question
about Rebalance & Reallocate that surfaced a related, unfixed
redundant-fetch gap (see Considered and deferred).

### Design decisions

**Monitor Stocks' normal read path never calls yfinance for an
already-captured symbol.** `_cached_fetch_stock_profile` split into
two functions:
- `_cached_read_stock_profile_from_db(symbols)` -- `@st.cache_data`,
  no ttl (matches `cached_db.py`'s own reasoning: a plain DB read is
  already cheap, the point of caching it at all is to skip even that
  on every rerun within a session). Reads `db.fetch_market_profile_cache()`
  directly. A symbol never captured before still works out of the box
  -- same precedent `_cached_reference_line_summary` already
  established for Reference Lines: fetched live exactly once, right
  there, and saved. Either that succeeds (and the row appears from
  then on) or it doesn't and the symbol is simply absent from the
  returned DataFrame -- the caller's left-merge already treats a
  missing row the same as an all-blank one, same no-regression
  behavior V4.5 already had for an unresolvable symbol.
- `_refresh_stock_profile_live(symbols)` -- the "Refresh now" button's
  handler, running V4.5's exact live-fetch-with-fallback logic
  (`market_data.fetch_stock_profile` -> `calculations.apply_market_profile_fallback`
  against the DB cache -> upsert whatever succeeded), now explicitly
  opt-in instead of automatic. Busts the read function's cache so the
  very next read reflects what was just fetched. The existing "N
  symbols couldn't be fetched live just now" warning moved to fire
  only right after a Refresh attempt -- there's no live attempt to
  fail on a normal load anymore, so nothing to report there.

**"Oldest + warning" label**, computed from `market_profile_cache`'s
`Fetched At` column via new pure helper
`calculations.describe_market_profile_freshness(fetched_at, symbols, tolerance=pd.Timedelta(minutes=5))`
-- Streamlit/DB-free, unit-testable. Returns `{"newest", "oldest",
"oldest_symbol", "has_variance"}`; the caption's main line always
shows `newest` with relative time, a second "⚠ Oldest: {symbol}..."
line appears only when `has_variance` is True.

**Real bug caught via the real-data verification itself, not
guessed**: an early version compared timestamps with strict `!=`,
which meant a genuine batch capture (dozens of symbols saved moments
apart from each other during the same Refresh or auto-capture run,
truly a few seconds apart) still triggered a false "Oldest" warning
naming one symbol as *the* outlier -- confirmed live against real
52-symbol data (`"Data last refreshed: 14/08/2026 17:58 (13 hours
ago)" / "⚠ Oldest: AIQ, captured 14/08/2026 17:58 (13 hours ago)"` --
both lines showing the same minute, an obviously meaningless warning
to a human reader). Fixed with a 5-minute tolerance
(`newest - oldest > tolerance`), matching this app's existing
"5-minute" cache convention elsewhere; re-verified clean against the
same real data afterward.

**Dashboard's USD/THB rate** gets the same visible "Refresh now" +
"Rate last refreshed: ... (relative time)" pattern, but deliberately
NOT the full DB-first treatment (confirmed via AskUserQuestion) -- no
new database table. `_cached_usd_thb_rate()` now returns
`(rate, fetched_at)` instead of just `rate`, still a plain 1-hour
in-memory cache; the button just calls `.clear()`. This is a single
non-critical convenience default for a calculator, not data that's
ever gone blank in a real incident the way Monitor Stocks' profile
data did, so the added weight of a new table wasn't justified.
`_relative_time()` duplicated into `dashboard.py` rather than shared
with `monitor_stocks.py`'s copy -- matches this page's own existing
`DATA_FILE`/`DIVIDEND_ENTRY_TYPES`-style precedent for small,
page-local pieces.

Also verified directly (not assumed) that a value the user manually
types into the rate field survives a Refresh click -- Streamlit's own
widget-state model only applies `value=` as the initial default;
once a widget has been interacted with, its own tracked value takes
over on subsequent reruns regardless of what `value=` would compute
to now.

### Implementation

- **`core/calculations.py`**: `describe_market_profile_freshness()`.
- **`app_pages/monitor_stocks.py`**: `_cached_fetch_stock_profile`
  replaced by `_cached_read_stock_profile_from_db()` +
  `_refresh_stock_profile_live()`; `_relative_time()` helper; caption
  block rewritten for "Oldest + warning".
- **`app_pages/dashboard.py`**: `_cached_usd_thb_rate()` returns a
  `(rate, fetched_at)` tuple; sidebar gets a "Refresh now" button +
  caption; own `_relative_time()` copy.
- **`core/db.py`**: no schema change -- `market_profile_cache`/
  `save_market_profile_cache`/`fetch_market_profile_cache` already
  existed from V4.5, reused as-is.

### Testing and verification

338 tests passing (9 new: `TestDescribeMarketProfileFreshness` in
`tests/test_calculations.py`, including the same-batch-tolerance
regression case above). `py_compile`, full `pytest -q` before/after.

Real-data verification against dev Turso + yfinance, not just unit
tests: confirmed a normal Monitor Stocks load does NOT change any
row's `Fetched At` (proves it truly isn't calling yfinance for
already-captured symbols); confirmed a symbol manually deleted from
`market_profile_cache` gets auto-captured on the next fresh-session
load (had to explicitly clear Streamlit's process-level cache to
correctly simulate a fresh session in the test harness -- the no-ttl
cache persisting across separate `AppTest()` instances in the same
process is itself the correctly-proven behavior from the prior check,
not a bug); confirmed clicking "Refresh now" updates every
successfully-fetched symbol's `Fetched At` and the very next read
reflects it. `AppTest` runs against real data throughout, zero
exceptions. Dashboard's Refresh section separately verified the same
way (initial load + simulated button click, zero exceptions, caption
renders correctly) plus the manual-edit-survives-Refresh check above.

### Considered and explicitly deferred

- **Auto Trendline price-history/chart caching** -- its own future
  branch, per explicit decision. Real time-series table, incremental
  vs. full refetch, and stock-split revision risk all need their own
  design pass.
- ~~**Rebalance & Reallocate's own redundant yfinance fetch**~~ --
  **fixed in V4.9.3.** Was found during a follow-up discussion here and
  not fixed this round; the exposure this note called out ("more
  rate-limit-exposed than it needs to be") turned into a real
  production bug (Summary pie charts rendering blank on a failed live
  fetch) before it got addressed. `get_dividend_holdings()` now takes
  an already-fetched profile as a parameter, sharing Rebalance &
  Reallocate's own DB-first fetch instead of running its own separate
  one -- see V4.9.3's section for the full fix.
- **Rebalance's/Monitor Stocks' own dividends-received staleness gap**
  -- unchanged from V4.5's own deferred note, still not fixed.
- **Per-symbol "Refresh just this one" action** -- "Refresh now" stays
  all-or-nothing on Monitor Stocks, matching prior behavior. Not asked
  for.
- **A visible "Fetched At" column in the table** -- rejected in favor
  of the "Oldest + warning" caption (shown as an alternative mockup,
  not chosen).

## V4.5.2: Monitor Stocks Cleanup -- Toolbar Polish, Cache Fix, Remove Trendline Tab

Branch `v4.5.2-monitor-stocks-cleanup`, cut from `main` after V4.5.1
merged in. A live-testing tweak round, same shape as V4.4.1's own
tweak-round commit -- three unrelated fixes found and requested while
using the app, bundled into one version rather than each getting its
own number.

### Context

Three separate observations during live use of Auto Trendline and
Monitor Stocks:

1. A solid teal "Latest Price" line was already visible on the Auto
   Trendline chart; user asked whether "Show Latest Price" was the
   same line, and once confirmed, asked to remove the now-redundant
   checkbox and move "Show Cost/Sh" out to its own toggle.
2. After clicking "Regenerate" on Auto Trendline for DVYE, Monitor
   Stocks' Highlight tab still showed the symbol's old Nearest
   Resistance/Support highlighted and "Passed R/S" still dated --
   asked why, since Regenerate is supposed to reset that state.
3. User decided to stop using Monitor Stocks' "Trendline" tab (Pivot
   Points S1-3/Cost-Sh/R1-3) entirely and asked to clear any related
   code, explicitly scoped away from the separate "Auto Trendline"
   page (Reference Lines/chart), which stays in active use.

### Design decisions

**Toolbar**: `show_latest` checkbox removed -- `visibility={"pivot":
show_pivot, "latest": True}` now hardcodes the latest-price line on,
matching the JS component's own default (`{pivot: true, latest:
true}`) when no `visibility` is passed at all, confirmed via a repo-
wide grep that nothing else read `show_latest_{symbol}`'s session-state
key. `show_pivot` ("Cost/Sh") promoted from a checkbox inside the
"Levels" popover to its own `st.toggle`, in the same toolbar row as
Reference Lines/Lock -- the "Levels" popover itself removed since
those two checkboxes were the only things inside it.

**Cache-staleness bug, root-caused against real DVYE data, not
guessed**: confirmed directly against the dev DB that Regenerate
*did* correctly reset `passed_at` to NULL immediately
(`save_reference_lines()` already did this correctly). The actual gap
was Monitor Stocks' own summary cache (`_cached_reference_line_summary`,
a `@st.cache_data(ttl=300)` function living in `app_pages/monitor_stocks.py`)
-- nothing on Auto Trendline's save path could reach it to invalidate it,
since Streamlit page files run their own top-level UI code on import, so
`symbol_analysis.py` couldn't just `import app_pages.monitor_stocks` to
call `.clear()` on it. Fixed by moving the whole function into
`cached_db.py` (this app's existing shared, page-agnostic cache module)
as `reference_line_summary()` / `invalidate_reference_line_summary()`,
matching the same "cache + invalidate on write" shape
`cached_fetch_trades()`/`invalidate_trades()` already use there. Monitor
Stocks now calls `cached_db.reference_line_summary(...)`; Auto
Trendline's save-guard block (the same one that calls
`db.save_reference_lines()` on every Regenerate/drag/delete/add) now
also calls `cached_db.invalidate_reference_line_summary()` right after.

**Trendline tab removal**: scoped precisely to what was asked --
Monitor Stocks' "Trendline" tab and everything ONLY it used
(`compute_pivot_points()`, the `_highlight_pivot_crosses` row
highlighter, the S1-3/Pivot/R1-3 column configs), NOT the separate
"Auto Trendline" *page*, which is a different feature (Reference
Lines) sharing a similar name by coincidence. Also removed the
already-dead `trendline_levels` DB table and
`save_trendline_levels()`/`fetch_trendline_levels()` -- a repo-wide
grep confirmed nothing in the live app called either function anymore
(only their own tests did), a leftover from before Pivot Points became
a live-recomputed column set. The dev DB's `trendline_levels` table
held 17 real rows of old data; flagged to the user before dropping it,
who confirmed full removal. `High90D`/`Low90D` (the columns
`compute_pivot_points` consumed) were deliberately left alone --
they're load-bearing for `market_profile_cache`/`apply_market_profile_fallback`,
unrelated to the tab being removed.

### Implementation

- **`app_pages/symbol_analysis.py`**: `show_latest` checkbox removed;
  `show_pivot` moved from the "Levels" popover to its own `st.toggle`;
  `cached_db.invalidate_reference_line_summary()` added to the save-
  guard block.
- **`app_pages/components/trendline_chart_component.py`**: docstring
  updated to match (no code change -- `visibility["latest"]` was
  already just a plain bool).
- **`cached_db.py`**: `reference_line_summary()` / `invalidate_reference_line_summary()`
  added (moved from `monitor_stocks.py`).
- **`app_pages/monitor_stocks.py`**: `_cached_reference_line_summary`
  removed (now lives in `cached_db.py`); "Trendline" tab entry,
  `compute_pivot_points()` call, `_highlight_pivot_crosses()`, and its
  column configs all removed.
- **`core/calculations.py`**: `compute_pivot_points()` removed;
  `count_touches()`'s docstring updated (it now serves Reference
  Lines' "touches" count, not Pivot Points).
- **`core/db.py`**: `trendline_levels` table dropped from
  `SCHEMA_STATEMENTS`; `save_trendline_levels()`/`fetch_trendline_levels()`
  removed.
- **`core/market_data.py`**: `High90D`/`Low90D` docstring updated to
  point at `market_profile_cache` instead of the now-removed Pivot
  Points feature.
- **`dashboard_app.py`**: nav comment updated (pointed at "Monitor
  Stocks' Trendline tab", now points at Overall/Reference
  Lines/Highlight, which still route to this page).
- Dropped `trendline_levels` from the dev Turso DB directly (17 rows),
  after explicit confirmation.

### Testing and verification

323 tests passing (down from 338 -- 15 removed: 10 for
`compute_pivot_points`, 5 for `trendline_levels`, none replaced since
both were pure removals). `py_compile` clean on every touched file,
full `pytest -q` before/after.

Real-data verification against dev Turso, not just unit tests:
reproduced the exact cache-staleness bug directly against DVYE's real
DB row (forced a stale "passed" cache hit, confirmed it survived a DB
reset with no invalidation, confirmed `invalidate_reference_line_summary()`
cleared it) -- then cleaned up a leftover artifact from the first
(mistargeted) attempt at that same reproduction script. Confirmed the
actual save+invalidate code path runs with zero exceptions via a real
`AppTest` first-capture flow (temporarily cleared DVYE's reference
lines, reloaded, confirmed clean auto-recapture, restored the
originals exactly). Full Monitor Stocks `AppTest` load across all 52
real holdings confirmed the tab list is now exactly `["Highlight",
"Overall", "Position", "Performance", "Dividends", "Classification",
"Reference Lines"]` with zero exceptions; `db.init_db()` confirmed to
run cleanly without recreating the dropped table.

### Considered and explicitly deferred

- **Leaving `trendline_levels` in place, code removed only** -- the
  alternative offered and not chosen; user explicitly opted for full
  removal including the table drop.

## V4.6: Biometric Login (WebAuthn/Passkeys), Additive to Password

Branch `v4.6-biometric-login`, cut from `main` after v4.5.2 merged in.

### Context

Password login (`dashboard_app.py`, one shared password, salted-hash
check via `core/auth.py::verify_password`) works but requires typing a
password every session. User's two real devices are an iPad (primary)
and iPhone (secondary), both iOS/Safari. Confirmed via discussion
(AskUserQuestion, twice) before any code:
1. **Additive, not a replacement.** Password stays the permanent
   fallback and the *only* way to register a new device.
2. **Platform scope**: iPadOS/iOS Safari (Face ID or Touch ID
   depending on device) -- the user's only real devices.

Streamlit has no native biometric API -- the real mechanism is
**WebAuthn**: the browser's platform authenticator holds a private key
that never leaves the device; the server verifies a signed challenge
against a stored public key. Confirmed via web search that no
maintained Streamlit WebAuthn component exists, so this needed a
custom component plus a Python-side verifier, built from scratch.

### Design decisions

**Library**: `webauthn` (PyPI; GitHub `duo-labs/py_webauthn`), pure
Python, no native extension. Its exact API (not guessed from memory)
was confirmed by installing it and inspecting real signatures via
`inspect.signature()` before writing any wrapper code.

**New DB table** `webauthn_credentials` (`core/db.py`'s
`SCHEMA_STATEMENTS`): `id INTEGER PRIMARY KEY AUTOINCREMENT,
credential_id TEXT NOT NULL UNIQUE, public_key TEXT NOT NULL,
sign_count INTEGER NOT NULL DEFAULT 0, device_label TEXT, created_at`.
`credential_id`/`public_key` stored as base64url text, not raw bytes
-- they're already opaque strings by the time `core/webauthn_auth.py`
hands them over, matching how the library represents them for JSON
transport. Three matching functions (`save_webauthn_credential`,
`fetch_webauthn_credentials`, `update_webauthn_sign_count`), same
`conn=None`-injectable convention every other `core/db.py` function
uses.

**New `core/webauthn_auth.py`** (Streamlit-free, matching
`core/auth.py`'s convention): four functions --
`build_registration_options`/`verify_registration`/
`build_authentication_options`/`verify_authentication` -- narrowing
the library's general-purpose API to this app's specific case: one
shared account (no per-user table, matching the existing
single-password model -- a fixed constant stands in for "the app's one
account"), platform authenticators only (`AuthenticatorAttachment.PLATFORM`,
not external USB security keys), user verification always required
(`UserVerificationRequirement.REQUIRED` -- an actual biometric/PIN
check, not just "device present"). Challenge storage is plain
`st.session_state`, safe here since each browser session already owns
its own state and there's no concurrent-session sharing concern.

**The one real architectural surprise, confirmed from source, not
assumed**: registration and login turned out to need different
mechanisms. A background research pass extracted Streamlit's actual
installed frontend bundle (`IFrameUtil.*.js`) and found its
`declare_component` iframe's Permissions Policy `allow` attribute
lists `publickey-credentials-get` but not
`publickey-credentials-create` -- independently re-verified by
grepping the real installed file directly rather than trusting the
research agent's claim. Consequence:
- **Login** (`navigator.credentials.get()`) works fine directly inside
  a normal component iframe -- `webauthn_login_component.py` +
  `webauthn_login/index.html`, same zero-build static-HTML shape
  `trendline_chart` already established, extended with an `async`
  click handler since the WebAuthn call is Promise-based (the existing
  component's bridge never needed that).
- **Registration** (`navigator.credentials.create()`) needed a
  same-origin **popup relay** instead: `webauthn_register_component.py`
  + `webauthn_register/index.html` opens `static/webauthn_register.html`
  (a genuine top-level, non-iframe page, unaffected by the iframe's
  Permissions Policy) via `window.open()`, which runs the actual
  ceremony and `postMessage`s the result back. Requires
  `.streamlit/config.toml`'s `enableStaticServing = true` -- confirmed
  against the installed Streamlit package's own route table
  (`starlette_routes.py`'s `_ROUTE_APP_STATIC`, `file_util.py`'s
  `get_app_static_dir`) that this serves a project-root `static/`
  folder at `/app/static/<filename>`. `.gitignore`'s blanket
  `.streamlit/` exclusion (there for `secrets.toml`) needed a
  `!.streamlit/config.toml` exception so this one non-secret file
  actually deploys.

**`dashboard_app.py` wiring**: `init_db()` moved to run *before* the
login gate entirely (it used to run only after authenticating) --
the login page itself now needs `fetch_webauthn_credentials()` to
decide whether to offer a biometric button, which requires the table
to exist even for a not-yet-authenticated session. Registration is a
sidebar expander, authenticated-only, two-step (a plain button
generates options only on click, avoiding a wasted crypto/challenge
call on every page render across the whole app; the component's own
button then starts the ceremony). Login shows the biometric button
above the password form only when at least one credential is
registered, generated once per unauthenticated session (not
regenerated on every rerun, but with no extra click needed first,
since the login page itself is only shown a handful of times per
session, unlike the registration expander). On any cancel/error/
unrecognized-credential outcome, falls through to the always-rendered
password form -- never a dead end.

### Implementation

- **`core/db.py`**: `webauthn_credentials` schema entry;
  `save_webauthn_credential`/`fetch_webauthn_credentials`/
  `update_webauthn_sign_count`.
- **`core/webauthn_auth.py`** (new): the four wrapper functions above.
- **`app_pages/components/webauthn_login_component.py`** +
  `webauthn_login/index.html` (new): direct in-iframe `.get()`.
- **`app_pages/components/webauthn_register_component.py`** +
  `webauthn_register/index.html` + `static/webauthn_register.html`
  (new): popup-relay `.create()`.
- **`.streamlit/config.toml`** (new): `enableStaticServing = true`.
- **`.gitignore`**: `!.streamlit/config.toml` exception.
- **`dashboard_app.py`**: `init_db()` reordering; registration
  expander; login biometric button; `WEBAUTHN_RP_ID`/
  `WEBAUTHN_RP_NAME`/`WEBAUTHN_ORIGIN` secrets (default to the real
  prod origin so a `secrets.toml` without them still behaves correctly
  there).
- **`requirements.txt`**: `webauthn==3.0.0`.

### Testing and verification

`AppTest` (Streamlit's headless page harness -- used here ad hoc during
development, not as a committed test file; no persisted `AppTest` file
exists anywhere in this project's `tests/` directory, corrected here
after v4.7's plan surfaced this section's own inaccurate "this app's
usual headless harness" phrasing) **cannot** exercise a real WebAuthn
ceremony -- no browser, no platform authenticator -- so this feature's
acceptance test is fundamentally different from every prior feature in
this app. What `AppTest` + unit tests confirmed: 18
new tests including real cryptographic round-trips against genuine
WebAuthn response fixtures pulled from the `webauthn` library's own
test suite (not synthetic data) -- both a full success path and
specific rejection paths (missing user verification, stale sign
count); the login/registration pages render with zero exceptions both
with and without a registered credential present. 343/343 tests
passing throughout.

Everything else needed **real hardware**, tested stepwise at every UI
milestone via an ngrok tunnel to a local dev server (WebAuthn requires
HTTPS or literally `localhost`, and the iPad/iPhone can't reach this
machine's `localhost` directly):

1. Both components tested in isolation via a throwaway debug page
   before any surrounding UI was built -- this is what caught the
   registration popup's `NotAllowedError` (Safari's user-activation
   gesture was lost across the popup's `postMessage` "ready"/"start"
   handshake) before investing further. Fixed by passing options via
   the popup's URL hash fragment instead, so it starts the ceremony
   immediately on load with no intervening message round trip.
2. The debug page was then extended to call the real
   `verify_registration()`/`verify_authentication()` and save/update
   real DB rows, not just display whatever the browser returned --
   this caught a second real bug the browser ceremony itself didn't
   surface: Microsoft Authenticator (this device's configured platform
   credential provider, independent of iCloud Keychain) rejected
   registration with "Microsoft Authenticator doesn't support this
   passkey," twice, for two separate reasons -- offering the library's
   default algorithm list (EdDSA/ES256/RS256; fixed by restricting to
   ES256, the WebAuthn spec's own universal baseline) and leaving
   `resident_key` unset (fixed by explicitly requesting
   `ResidentKeyRequirement.PREFERRED` -- a passkey is a discoverable
   credential by definition, and some providers only implement that
   mode). Both fixes locked in with regression tests using real
   fixture data.
3. Real registration wired into the actual sidebar (not the debug
   page) confirmed on the iPad: real Face ID prompt, real credential
   saved to the database through the real UI.
4. Real login wired into the actual password gate confirmed on the
   iPad: Face ID unlock with no password typed, `sign_count`/DB state
   checked directly afterward.
5. Second-device and edge-case checks on the iPhone: discovered live
   that iOS's iCloud Keychain syncs a registered passkey across every
   device signed into the same Apple ID, so the iPhone worked for
   login automatically once the iPad was registered -- attempting to
   register the iPhone separately correctly failed with
   `InvalidStateError` (the standard WebAuthn "this authenticator
   already has a matching credential" response), not a bug. Canceling
   the Face ID/Touch ID prompt mid-ceremony confirmed to fall back to a
   fully usable password login, never stuck or broken.

**A real production/dev mixup was caught and corrected mid-build**:
partway through Step 1/2 testing, `.streamlit/secrets.toml` was found
to be holding production Turso credentials rather than dev (traced by
comparing `TURSO_DATABASE_URL` against the `secrets.dev.toml.bak`/
`secrets.prod.toml.bak` reference files) -- meaning the new
`webauthn_credentials` table and one test credential row had been
created against the real production database, not a sandbox. No real
trade/dividend/etc. data was ever touched (this is a brand-new,
self-contained table). Switched `secrets.toml` back to dev credentials
immediately, then found and deleted the one leftover test row directly
from production (leaving the table itself, since it needs to exist
there eventually anyway once this feature is live).

### Considered and explicitly deferred

- **Desktop/other-browser support** -- not actively broken, but not
  tested; the user's only real devices are iPad/iPhone.
- **Removing a registered device** -- no "forget this device" UI;
  would need a small settings-page addition later if a device is
  lost/replaced.
- **Passwordless (biometric-only) mode** -- explicitly rejected;
  password remains the permanent fallback and registration gate.
- **Per-device explicit registration on iCloud-synced devices** -- not
  applicable in practice, discovered live: Apple's own passkey sync
  already covers every device on the same Apple ID.

## V4.6.1: Fix Registration Popup on Streamlit Community Cloud

Branch `v4.6.1-fix-registration-popup`, cut directly from `main` after
v4.6 was already merged/tagged -- a hotfix, same shape as
`v4.1.1`/`v4.1.2` (unrelated to whatever feature branch is next in
line, numbered `x.y.1` off `main` itself).

### Context

Real production failure, found immediately after v4.6 shipped:
registering a device on the actual deployed app
(`myinvestment27.streamlit.app`) got stuck on a blank/loading screen
that never resolved, and biometric login still didn't work afterward
even after killing and reopening the app. This had passed every check
in v4.6's own verification, including real iPad/iPhone testing --
because all of that testing happened against a local dev server via an
ngrok tunnel, never against the actual deployed Streamlit Community
Cloud app itself. A Reboot from the Streamlit Cloud dashboard (the
project's usual fix for stale-`__pycache__`-style deploy issues, per
the V4.3 precedent in this same doc) did **not** fix it, ruling that
theory out and pointing at something specific to the production
environment itself.

### Root cause

Confirmed directly via `curl -sI` against the real production URLs,
not guessed: both the root app URL and
`/app/static/webauthn_register.html` returned `303 See Other`,
redirecting to `https://share.streamlit.io/-/auth/app?redirect_uri=...`.
This app is private on Streamlit Community Cloud, which gates *every*
unauthenticated request -- including static files -- behind its own
viewer-authentication layer, separate from and in front of this app's
own password gate. v4.6's registration flow opened
`static/webauthn_register.html` in a same-origin popup via
`window.open()`; that popup's session cookie didn't reliably carry
over on iOS Safari, so the popup landed in Streamlit's own login
redirect instead of the registration page and hung there forever.

Given a choice between making the app public (removes the gate
entirely, simpler) or reworking registration to avoid the popup
(keeps the app private), the user chose to rework registration.

### Two more real bugs found while fixing the first

Getting to a working fix took three attempts, each verified live on
the user's real iPad over the same ngrok-tunnel setup v4.6 used:

1. **Popup relay (v4.6's original design)** -- broken as described
   above; abandoned rather than patched, since the underlying
   popup+cross-context-cookie problem is inherent to how Streamlit
   Community Cloud gates private apps, not fixable from this app's own
   code.
2. **`st.markdown(unsafe_allow_html=True)` + inline `onclick`** -- the
   fallback already written into v4.6's own plan for exactly this
   popup-relay-fails scenario. Rendered correctly but did *nothing* at
   all when tapped, with no visible error. Root-caused by grepping the
   installed Streamlit frontend bundle (`Html.*.js`): `st.markdown`'s
   sanitizer config has no `ADD_ATTR` override, so DOMPurify's default
   behavior -- stripping every `on*` event-handler attribute, including
   `onclick` -- silently applies. The "inline handlers survive
   `innerHTML`" assumption behind this fallback was never actually
   checked against Streamlit's own sanitization layer before v4.6's
   plan was written; a real gap in that research, only surfaced by
   testing on real hardware.
3. **`st.html(..., unsafe_allow_javascript=True)` + a real `<script>`
   block (the fix that shipped)** -- found by reading
   `streamlit/elements/html.py`'s own source directly: its docstring
   confirms the content it renders is not iframed, and setting
   `unsafe_allow_javascript=True` switches to a *different* DOMPurify
   config that explicitly re-allows `<script>` tags, which the
   frontend then extracts and recreates as genuine, executing
   `document.createElement('script')` nodes (the standard workaround
   for the fact that scripts inserted via plain `innerHTML` never
   execute). Rewrote the registration handler from an inline `onclick`
   IIFE to a proper `<script>` block using `addEventListener`.
   Confirmed working on the real iPad: the native "Save a passkey?"
   Touch ID prompt appeared, registration completed, and a follow-up
   log-out/log-back-in with Face ID/Touch ID succeeded with no
   password typed.

### Implementation

- **`dashboard_app.py`**: registration script rewritten as
  `_WEBAUTHN_REG_SCRIPT`, a `<script>` block rendered via
  `st.html(..., unsafe_allow_javascript=True)` instead of a
  `webauthn_register` component + popup. The completed ceremony's
  result now travels back to Python via `st.query_params`
  (`webauthn_reg_result`, base64-encoded JSON set through a real page
  navigation, cleared immediately after being read) instead of the
  component protocol -- deliberately self-contained, carrying the
  challenge and device label inside the payload itself rather than
  relying on `st.session_state` surviving the navigation.
- **`core/webauthn_auth.py`**: added `decode_challenge()`, a thin
  wrapper so `dashboard_app.py` never needs `import webauthn` directly
  just to decode the challenge back out of the query-param payload.
- **Removed entirely**: `app_pages/components/webauthn_register_component.py`,
  `app_pages/components/webauthn_register/index.html`,
  `static/webauthn_register.html`, `.streamlit/config.toml` (its only
  purpose, `enableStaticServing`, is no longer needed). `.gitignore`
  reverted from the temporary `.streamlit/*` + `!.streamlit/config.toml`
  exception back to a plain `.streamlit/` blanket ignore.
- Login (`webauthn_login_component.py`, direct in-iframe `.get()`) is
  untouched -- it was never affected by this bug.

### Testing and verification

Same real-hardware discipline as v4.6 itself, since this class of bug
is specifically invisible to `AppTest`/unit tests: `py_compile` +
Node syntax-check on the extracted `<script>` content + full
`pytest -q` (343/343) + an `AppTest` re-run of the query-param success
pipeline against real `py_webauthn` fixture data confirmed the code
was structurally sound after each attempt, but only real-device
testing over the ngrok tunnel actually caught attempt 2's silent
failure and confirmed attempt 3's fix. All testing done against the
**dev** Turso database throughout, per explicit instruction -- a
leftover test credential row from earlier dev testing was cleared
before the final clean registration run, and both registration and
Face ID/Touch ID login were reconfirmed end-to-end afterward.

### Considered and explicitly deferred

- **Making the app public** -- would have sidestepped this bug
  entirely (no Streamlit Cloud auth gate to fight), but the user chose
  to keep the app private and rework registration instead.

## V4.7: Change Password

Branch `v4.7-change-password`, cut from `main` after v4.6.1 merged in.

### Context

The app's password (`core/auth.py`, one shared salted-SHA-256 hash)
lived only in `.streamlit/secrets.toml`
(`APP_PASSWORD_SALT`/`APP_PASSWORD_HASH`) -- deploy-time config the
running app can't write to, especially on Streamlit Community Cloud.
There was no way to change it without hand-computing a new hash and
pasting it into Streamlit Cloud's Secrets editor. Requested as "a
simple feature change password."

Two designs were possible: keep `secrets.toml` as the source of truth
and have the app just compute a value to paste in manually, or move
the credential into the database so the change is instant and
self-service -- the same shift `webauthn_credentials` (v4.6) already
made for biometric registration. User chose the DB-backed option
(AskUserQuestion).

Version number: initially discussed as `v4.6.2` before shipping, but
checking this project's own established `x.y.z` convention (every
past instance -- v4.1.1/v4.1.2, v4.3.1, v4.4.1, v4.5.1/v4.5.2, v4.6.1
-- is either a hotfix for that exact `x.y` feature or a direct
continuation of its theme) showed Change Password is neither related
to v4.6's biometric-login theme nor a hotfix for v4.6.1, so it took
the next whole minor number instead, matching how v4.1.2's hotfix was
followed by v4.2 (a new feature), not v4.1.3. Confirmed with the user
before cutting the branch.

### Design decisions

**New DB table** `app_password` -- a literal singleton row, fixed
`id=1`, enforced by `CHECK (id = 1)` (a first use in this schema file;
every other table can hold many rows, but this one gates login itself,
so a stray second row fails loudly at the DB level rather than leaving
it ambiguous which row is current):
```sql
CREATE TABLE IF NOT EXISTS app_password (
    id            INTEGER PRIMARY KEY CHECK (id = 1),
    salt          TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    updated_at    TEXT NOT NULL DEFAULT (datetime('now'))
)
```
`fetch_app_password()` returns `(salt, password_hash)` or `None` --
deliberately a plain tuple, not a DataFrame, unlike every other
`fetch_*` in `core/db.py`: this is one scalar fact with no table to
show, and there was no existing single-row precedent in that file to
copy. `save_app_password()` upserts the singleton row, reusing
`set_symbol_type`'s existing `INSERT ... ON CONFLICT DO UPDATE` shape
verbatim, just keyed on the fixed `id=1` instead of a natural key.

**`core/auth.py`**: added `generate_salt()` (`secrets.token_hex(16)`,
32 hex chars matching the original hand-generated salt's format) --
this app had no prior salt-generation code at all; the original salt
was created by hand and pasted into `secrets.toml`.

**`dashboard_app.py`**: a small `_effective_credential()` helper
(DB row if the password's ever been changed from the app, else the
original `st.secrets` values) used by both the login form and the new
"Change Password" sidebar expander, so every existing deployment keeps
working unchanged until the first password change. The new expander
sits *before* "Set up Face ID / Touch ID" -- the more fundamental
credential control (it's what biometric login falls back to, and the
only way to register a new device) reads naturally ahead of the
additive convenience layered on top of it. Current password is
verified before either the empty-new-password or mismatch checks, so
a wrong/blank current password never gets to see whether new/confirm
even matched; an empty new password is explicitly blocked (it would
otherwise hash and save cleanly, silently making the account
log-in-with-blank-password possible).

**No interaction with WebAuthn, confirmed** -- biometric login
verifies a signed challenge against a stored public key in
`webauthn_credentials`, never reads `app_password`/`st.secrets` at
all; changing the password doesn't touch or require re-registering any
biometric credential. **No forced re-login** -- the person submitting
the form already proved they know the password twice in immediate
succession (original login, then this form's own check); this app has
no server-side session tracking to invalidate other open tabs/devices
even if desired.

### Implementation

- **`core/db.py`**: `app_password` schema entry;
  `fetch_app_password()`/`save_app_password()`.
- **`core/auth.py`**: `generate_salt()`.
- **`dashboard_app.py`**: `_effective_credential()` helper; login
  form's `verify_password` call site switched to use it; new "Change
  Password" sidebar expander.
- **`tests/test_auth.py`**: `TestGenerateSalt`.
- **`tests/test_db.py`**: `TestAppPassword`.

### Testing and verification

New unit tests (`TestAppPassword` in `tests/test_db.py`,
`TestGenerateSalt` in `tests/test_auth.py`) using this project's usual
in-memory-sqlite/`conn=`-injection and pure-function conventions.
349/349 tests passing. `dashboard_app.py`'s wiring itself is a thin,
mechanical `if/elif` chain calling already-tested functions -- no new
`AppTest` file was introduced for it (see the correction in V4.6's own
"Testing and verification" section above: this project has never
actually had a persisted `AppTest` file, and `dashboard_app.py` calls
`db.get_connection()` -- real Turso -- at script level with no
injection seam, so standing one up here would be a disproportionate
lift for logic already fully covered by unit tests). Verified manually
against the **dev** Turso database (per `CLAUDE.md`'s data-safety note
and v4.6's own prod/dev mixup precedent): wrong current password
blocked with no row created; empty new password blocked; mismatched
confirmation blocked; a valid change succeeded and persisted; logging
out and back in with the new password succeeded; the old password no
longer worked; a second change confirmed the row upserts in place
rather than accumulating.

### Considered and explicitly deferred

- **Invalidating other active sessions on password change** -- not
  applicable; this app has no server-side session tracking to
  invalidate other open tabs/devices with.
- **Password strength/complexity rules** -- not added; matches this
  app's existing minimal, single-user-trust model (no such rules
  existed for the original password either).

## V4.8: Target Allocation Tracker

Branch `v4.8-asset-allocation`, cut from `main` after v4.7 merged in.

**Documentation note**: this section, V4.9's, and V4.9.3's below were
written after the fact, reconstructed from these branches' own detailed
commit messages (`git log`) -- the original build sessions shipped and
merged all three without folding their design history into this file
at the time, breaking `CLAUDE.md`'s standing "fold the plan into
ROADMAP.md once a feature ships" rule. V4.8/V4.9 also merged without
being tagged; both tags were applied retroactively to their original
merge commits while fixing V4.9.3. Treat the level of detail here as a
faithful summary of what the commit messages recorded, not a first-hand
build narrative the way every earlier section in this file is.

### Context

Requested as "asset allocation" -- scoped down through discussion into
a narrower, concrete feature: a way to set portfolio targets and see
how far actual holdings have drifted from them, rather than either a
purely passive breakdown (which Monitor Stocks' sector pie and
Rebalance & Reallocate's existing-vs-new comparison already provided)
or the full hierarchical Dividend/Growth/Cash-then-sector-then-stock
"money management" tree originally sketched in discussion.

### Design decisions

**Three nested target levels**: Category (Dividend/Growth/Others, the
existing `symbol_types.allocation_type` classification) -> Sector ->
Stock. Each level compares an Actual % (from current holdings) against
a stored Target %, flagged Over/Short/Hit Target with a +/-2 percentage
point tolerance, alongside a Sell/Buy More/Hold action and a Trade
$/Trade Shares suggestion.

**Schema change**: `symbol_types.allocation_type`'s `CHECK` constraint
relaxed from a hard `Dividend`/`Growth`-only enum to open-ended (any
category except the reserved `"Others"` sentinel) -- Category targets
needed to support more than just those two values. SQLite/libsql can't
`ALTER` a `CHECK` constraint in place, so this required a table-recreate
migration (`_migrate_symbol_types_open_category`). The real production
`symbol_types` table was backed up first
(`scripts/backup_symbol_types_before_migration.py`) -- verified all 77
rows preserved unchanged post-migration.

Three new tables: `target_allocation_categories`, `target_allocation_sectors`,
`target_allocations`.

**`core/target_allocation.py`** (new, pure calculation pipeline, no
Streamlit/DB imports): computes Actual % at each level from current
holdings, with no hardcoded category list -- the category universe is
derived at call time as the union of "categories with at least one held
stock" and "categories with a stored target," so a new category
appearing in `symbol_types` needs zero code changes here to be picked
up.

**Three existing pages get reminder touchpoints** reusing the same
pipeline, so the numbers always agree with what the Target Allocation
page itself shows:
- Record Trade: a full Actual/Target/Status/Action/Trade $ line for an
  existing symbol with a target set; a live "suggested $ to hit target"
  hint for a brand-new symbol, using the user's own entered price.
- Rebalance & Reallocate: Target Status/Rebalance Action/Trade $
  columns on the Analyze/Overview tabs, replacing an earlier
  lightweight "Target %" caption.
- Monitor Stocks: the same three columns on the Highlight/Overall tabs.

### Testing and verification

414/414 tests passing. Verified live in the browser at each step
(category/sector/stock target grids, donut charts, all three reminder
touchpoints).

## V4.9: Relative-to-Parent Target Allocation Percentages

Branch `v4.9-relative-target-percentages`, cut from `main` after v4.8
merged in. See the documentation note under V4.8 above.

### Context

V4.8 stored every level's Target % as a share of the whole portfolio
(an "absolute" model). Real usage surfaced a mismatch: the user's own
Growth sector entries summed to 100%, matching a *relative* model
(each sector as a % of Growth's own allocation), not Growth's absolute
whole-portfolio target -- the two models look similar until the numbers
stop adding up.

### Design decisions

**Relative-to-parent targets.** Category stays a % of the whole
portfolio (it has no parent, so its stored value already IS the
effective one). Sector is now a % of its own Category. Stock is now a
% of its own Sector -- the standard "pie of pies" shape nested
allocation tools generally use: changing a parent's own split doesn't
require retyping every child underneath it, since each child is stored
as a ratio of its parent, not of the whole.

Two Target-%-shaped columns exist at the Sector/Stock levels because of
this: "Target % of Parent" is the raw, user-edited, stored value (e.g.
Technology = 30 means "30% of Growth"); "Target %" is the *effective*,
whole-portfolio-comparable value (raw/100 x the parent's own effective
%) -- what Delta %/Status/Trade $ actually use, keeping the same name
and meaning every existing caller already expected.

**`core/target_allocation.py`**: Category-tagging split out into its
own `tag_holdings_category()` function so Category status can be
computed before Sector/Stock -- each level's effective % now depends on
its parent's, so the three levels can't be computed independently or
out of order. `compute_full_target_status()` is the new single entry
point every caller uses, replacing an older two-call pattern
(`compute_actual_weights()` + `compute_stock_target_status()`).

**Two further fixes bundled into this same merge** (informally labeled
"v4.9.1"/"v4.9.2" in the commit message, but never separately tagged --
not to be confused with the real, separately-tagged **V4.9.3** hotfix
below):
- A real "Untargeted" status/Action: once only Category targets are
  set (the common early state), every Sector/Stock used to read an
  implicit 0% target, making anything actually held read "Over Target
  -> Sell" -- technically correct under the "untargeted defaults to
  0%" rule (unchanged since V1), but indistinguishable from genuine
  over-allocation. Added a real Untargeted status, propagated top-down
  (a row is Untargeted if its own value was never saved OR its parent
  is Untargeted), carefully distinct from an explicit, deliberate 0%.
- A real dtype bug: `fillna()` on a merged boolean column leaves it
  object-dtype, and bitwise `~` on an object-dtype "bool" column
  silently performs Python's integer bitwise-NOT instead of logical
  negation -- fixed with an explicit `.astype(bool)` after every such
  `fillna()`.

Also: Target Allocation page's Sections 2 and 3 now share one "Filter
by category" control instead of two independent ones requiring the
same selection twice. All three V4.8 reminder touchpoints (Record
Trade, Rebalance & Reallocate, Monitor Stocks) updated to call
`compute_full_target_status()` instead of the old two-call pattern;
Record Trade's new-symbol hint relabeled "Target % of Sector" with a
sector-scaled suggested-$ formula.

### Testing and verification

429/429 tests passing. Verified against real production data: Actual %
still sums to 100% at every level; Category-level Dividend/Growth (real
stored targets) derive Delta/Status correctly; previously-empty
Sector/Stock targets correctly read Untargeted instead of a false Over
Target.

## V4.9.3: Fix Rebalance & Reallocate's Blank Pie Charts on a Failed Live Fetch

Branch `v4.9.3-fix-rebalance-live-fetch`, hotfix cut directly from
`main` after v4.9 merged in. Numbered `.3` (not `.1`) deliberately, to
avoid colliding with the two informal, never-separately-tagged
"v4.9.1"/"v4.9.2" sub-fixes already described inside V4.9's own commit
message above -- this is a distinct, separately-tagged fix, not a third
one folded into that same merge.

### Context

Reported by the user: Rebalance & Reallocate's Summary section (four
pie charts -- existing/new weight by symbol, existing/new weight by
sector/asset class) rendered completely blank, even after clicking
"Refresh now."

### Root cause

`core/rebalance.py`'s `get_dividend_holdings()` called
`market_data.fetch_stock_profile()` directly, live, on every
invocation, with **no database fallback** -- the one place left in the
app still vulnerable to a transient yfinance/Yahoo failure (the exact
incident class V4.5 fixed everywhere else: Yahoo Finance rate-limiting
Streamlit Community Cloud's shared outbound IP, blanking every
yfinance-derived column app-wide right after v4.4.1 deployed). A failed
fetch meant every row's `Latest Price` went `NaN`, cascading to
`Current Value`/`Current Cat Weight %` also `NaN`, leaving the pie
charts nothing to plot. Clicking "Refresh now" didn't help since it
just retried the same unprotected fetch.

This gap was already flagged, but not fixed, in this file's own V4.5.1
section ("Considered and explicitly deferred" -- "Rebalance &
Reallocate's own redundant yfinance fetch") and in
`docs/VERSION_CONTROL.md`'s deferred notes: `get_dividend_holdings()`
ran its own separate live fetch, completely independent of Monitor
Stocks' `market_profile_cache`, a real overlapping redundant fetch on
top of being unprotected.

Confirmed by reading the code directly (not guessed), then verified
empirically: a local repro against real prod data succeeded (the live
fetch happened to be working at test time), but reading purely from
`market_profile_cache` -- simulating a fully-failed live fetch --
also produced zero `NaN` prices, proving a DB-only path works
correctly once wired in.

### Fix

`get_dividend_holdings()` now takes an already-fetched `profile`
DataFrame as a parameter instead of fetching live itself, matching
`core/target_allocation.py`'s own established convention of taking
already-fetched data as a parameter rather than reaching for
`market_data`/`db.*` internally. `app_pages/rebalance.py` now fetches
profile data once (DB-first, same pattern Monitor Stocks established in
V4.5.1) and reuses it for both the dividend basket and the
whole-portfolio Target Status block -- removing the previously-flagged
redundant second fetch at the same time. "Refresh now" now performs a
real live-fetch-with-fallback
(`calculations.apply_market_profile_fallback`, the same function
Monitor Stocks' own Refresh button uses) instead of an unprotected
fetch, with a stale-count warning matching Monitor Stocks' own
convention -- a failed symbol degrades to its last known-good cached
value instead of going blank.

### Implementation

- **`core/rebalance.py`**: `get_dividend_holdings(profile, *, conn=None)`
  -- `profile` parameter replaces the internal `market_data.fetch_stock_profile()`
  call and the now-removed `yf_module` parameter.
- **`app_pages/rebalance.py`**: added a local `_refresh_stock_profile_live()`
  (mirrors Monitor Stocks' own), reordered so `all_profile` is fetched
  once up front and passed into both `get_dividend_holdings()` and the
  Target Status block; "Refresh now" drives the shared DB-first cache
  for the whole page instead of just the dividend-holdings cache.
- **`scripts/dividend_category_stats.py`**: updated call site to fetch
  a live profile directly (a one-off manual script has no persistent
  DB-fallback cache to reuse, same live-fetch behavior as before this
  change).
- **`tests/test_rebalance.py`**: `TestGetDividendHoldings` rewritten to
  build a `profile` DataFrame directly instead of faking a yfinance
  module -- `FakeTicker`/`FakeYfModule`/`_history`/`_dividends` removed
  as dead code, no longer used anywhere in the file.

### Testing and verification

429/429 tests passing. Verified end-to-end against real prod data:
`get_dividend_holdings()` fed purely from `market_profile_cache`
produces correct, non-`NaN` prices and weights with zero live fetch
attempted -- directly demonstrating the fallback holds even if yfinance
is completely unreachable.

## V4.10: Company Fundamentals

Branch `v4.10-company-fundamentals`, cut from `main` after v4.9.3
merged in.

### Context

Grew out of an in-chat exploration of what fundamentals `yfinance`
actually exposes (income statement, balance sheet, cash flow, analyst
price targets) run against the user's real holdings, followed by an
HTML mockup the user iterated on and approved. This built that mockup
into a real page: a new **Company Fundamentals** entry under the
sidebar's Analysis section, showing one holding's real financial
statements plus an Analyst Target valuation.

Two design choices were confirmed with the user up front (AskUserQuestion)
in favor of consistency with the existing app over an exact visual match
to the mockup: reuse the category-radio + `st.selectbox` symbol picker
already proven on Auto Trendline, rather than building a new custom
searchable/sector-grouped component; and use the app's existing 4-way
All/Others/Dividend/Growth category vocabulary rather than the mockup's
simplified 2-way Dividend/Growth switch.

### Design decisions

**New DB table** `fundamentals_cache`, one row per symbol, mirroring
`market_profile_cache`'s shape and precedent (V4.5): `currency`,
`financial_currency`, `income_json`/`balance_json`/`cashflow_json`
(each the **entire** statement, not a hand-picked subset -- every row
`yfinance` returns, JSON-encoded as `{row_label: {date_str: value}}`),
`current_price`, `target_mean_price`, `number_of_analysts`, `fetched_at`.
Storing the full statement means the page's "View all line items"
expander shows genuinely complete real data; the curated top-of-tab
tables just pick a fixed handful of row labels out of that same dict at
render time.

**`core/market_data.py::fetch_fundamentals()`**, sibling to
`fetch_stock_profile()`, same "never abort, blank row on failure"
convention. Confirmed empirically before writing any of this: `income_stmt`
has 4 fiscal years of columns, `balance_sheet`/`cashflow` have 5 (each
statement keeps its own year range); real row labels this page pulls
by name (`Total Revenue`, `Gross Profit`, `Operating Income`, `Net
Income`, `Diluted EPS`, `Total Assets`, `Total Debt`, `Cash And Cash
Equivalents`, `Stockholders Equity`, `Current Assets`, `Current
Liabilities`, `Operating Cash Flow`, `Capital Expenditure`, `Free Cash
Flow`, `Cash Dividends Paid` -- the last absent for non-payers, read
defensively); an ETF (confirmed on SPY) has `targetMeanPrice`/
`numberOfAnalystOpinions` as `None` (not 0, not missing) and an
entirely **empty** `income_stmt` -- no statements at all, not just no
coverage; `currentPrice` stays populated even then, so it's the
function's own failure signal (`NaN` means the live fetch itself
failed), the same role `Latest Price` plays in `fetch_stock_profile()`.
Raw `yfinance` statement values are absolute dollars (confirmed:
MSFT's latest `Total Revenue` is `~3.3e11`), not pre-scaled -- the page
divides by `1e6` for display and labels the unit, except `Diluted EPS`
which is already a per-share dollar figure.

**`core/calculations.py::apply_fundamentals_fallback()`**, a direct
sibling of `apply_market_profile_fallback()` -- same NaN-`Current
Price`-means-failed / `Stale` flag / never-prefer-stale-over-fresh
logic, over this feature's own column set. "No analyst coverage" and
"no statements" are legitimate zero-value results, never mistaken for
a failed fetch.

**`core/db.py::save_fundamentals_cache()`/`fetch_fundamentals_cache()`**,
following `save_market_profile_cache`/`fetch_market_profile_cache`'s
exact shape (`INSERT OR REPLACE`, batched into one `executescript()`).

**`app_pages/company_fundamentals.py`** (new page): category-radio +
`st.selectbox` picker (identical shape to Auto Trendline's own Zone 1);
DB-first read for just the one selected symbol via a page-local
`_cached_read_fundamentals_from_db`/`_refresh_fundamentals_live` pair
(mirroring Monitor Stocks' own, but scoped to one symbol at a time
since this page never needs the whole portfolio); a generic currency
-mismatch warning (`currency != financial_currency`, confirmed real for
TSM -- USD quote, TWD statements -- fires for any symbol with the same
mismatch, not a TSM special case); a Valuation card (Current Price vs.
Analyst Target mean, the % gap, an Overvalued/Undervalued/Fair value
badge at the ±2% band used throughout the chat exploration that led
here, "No analyst coverage" when there's none); a KPI row (Revenue/Net
Income/Free Cash Flow/Total Debt, each with a YoY delta and a 4-year
sparkline -- ported from the mockup after it was pointed out as
missing from the first pass); an Overview tab (key ratios + a
Plotly Revenue/Net Income combo chart); Income Statement/Balance
Sheet/Cash Flow tabs (a curated table of known-unit rows, plus a "View
all line items" expander showing every other row in its native,
unformatted units -- deliberately not forced into the curated table's
money/EPS formatting, since the raw leftovers mix dollar amounts,
per-share figures, and share counts with no metadata telling them
apart); and an explicit empty state when a symbol (an ETF or fund) has
no statements at all.

Deliberately excludes every other fair-price method explored in the
chat that led here (DCF, Graham Number, PEG-based) -- only Analyst
Target ships, per that discussion's own conclusion that it's the one
method built from real data with no per-symbol data-quality caveats to
work around.

### Bugs found and fixed

Two real bugs surfaced while verifying against the full real portfolio
(55 holdings, not just a few hand-picked symbols) -- both from the same
root cause: a value that is Python `None` for one symbol but sits in a
pandas column alongside a real value for another symbol silently
becomes a float `NaN`, not `None` (confirmed: `pd.DataFrame(list_of_dicts)`
does this, and so does reading back multiple rows from SQL).

1. **`core/db.py::_sql_literal()`** only treated `None` as SQL `NULL` --
   a `NaN` fell through to `str(value)` and got stored as the *literal
   text* `"nan"`. This is a **latent bug in shared infrastructure**:
   `save_market_profile_cache()` uses the same helper for `Description`/
   `Sector`/etc., but never actually triggered it in production since
   Monitor Stocks' fallback fields always resolve to a real value for a
   successful row. `Financial Currency` (routinely `None` for any ETF)
   triggers it on nearly every batched fetch. Fixed by also treating
   `value != value` (true only for `NaN`) as `NULL`; added regression
   tests for both `fundamentals_cache` and `market_profile_cache`; 24
   already-corrupted rows in the dev DB were deleted so they recapture
   cleanly.
2. **The page's own currency-mismatch check** used plain truthiness
   (`if row["Financial Currency"]`) -- but `NaN` is *truthy* in Python,
   so a `NULL` read back from a multi-row query was firing the mismatch
   banner on 24 of the portfolio's 27 ETFs. Fixed to use `pd.notna()`;
   the analyst-count line (`int(row["Number Of Analysts"])`) had the
   same latent crash risk (`int(float("nan"))` raises) and got the same
   fix.

### Testing and verification

456/456 tests passing. Verified against real `yfinance` data and the
real dev Turso database throughout (not just injected fakes): a direct
end-to-end save/round-trip check before building the page's UI, then a
full sweep of all 55 real current holdings after the page was built,
exercising every real code path (picker, valuation, ratios, curated/raw
tables, KPI row) with zero exceptions -- including 29 ETF-shaped
holdings (empty-statement path), a closed-end fund with no analyst
coverage, the real TSM currency mismatch, and one options-contract
position that `yfinance` can't resolve at all (handled the same as any
other unresolvable symbol -- no crash, just absent from the cache until
a live fetch succeeds).

## V4.10.1: Company Fundamentals Readability Polish

Branch `v4.10.1-kpi-sparkline-height`, cut from `main` after v4.10
merged in. Live-testing tweak round, same shape as V4.4.1/V4.5.2's own
tweak-round commits -- four rounds of direct user feedback after
reviewing the shipped V4.10 page, each fixed and re-verified before the
next:

- KPI row sparklines (`st.bar_chart`) were nearly flat at `height=60` --
  bumped to `150`.
- The sparkline x-axis showed meaningless array positions (`0,1,2,3,4`)
  instead of real dates, because a bare Python list was passed instead
  of a labeled `pd.Series` -- fixed to index by the real period-end
  date, then simplified further to year-only per a follow-up request.
- Added `help=` tooltips to every KPI/ratio/valuation metric (Gross
  Margin, Debt/Equity, Analyst Target, etc.) explaining what each one
  means in plain English, plus a "What do these line items mean?"
  glossary expander under each statement table.
- Added a "Trend" sparkline column to each statement tab's curated
  table, right after the line-item label. First attempt used
  `st.column_config.BarChartColumn` with `None` for a missing data
  point, which silently fell back to rendering the raw Python list as
  comma-separated text instead of a chart (confirmed via screenshot,
  not guessed) -- fixed by using `0.0` instead of `None`, and switched
  to `LineChartColumn` to match the line-sparkline style the user
  actually wanted (an earlier bar-style attempt didn't match).

456/456 tests passing (page-level UI change, no new test surface).
Merged into `main`, tagged `v4.10.1`.

## V4.11: Fundamentals on Monitor Stocks

Branch `v4.11-monitor-stocks-fundamentals`, cut from `main` after
v4.10.1 merged in.

### Context

V4.10 built the Analyst Target valuation (Current Price vs. real
sell-side analyst targets, Overvalued/Undervalued/Fair value) into a
new single-symbol Company Fundamentals page. Direct user request: bring
that same assessment into Monitor Stocks, the portfolio-wide table,
across all current holdings at once -- a new **Fundamentals** tab, a
combined column on the existing **Highlight** tab, and the same new
columns folded into **Overall**.

Confirmed with the user (AskUserQuestion): the %-gap number keeps the
exact sign convention Company Fundamentals already ships --
`% = (current - target) / target`, undervalued reads negative -- rather
than a mirror-image "upside" framing that would make the same stock
show a different-signed number on two different pages.

### Design decisions

**Extracted the verdict logic to `core/calculations.py`** as
`valuation_assessment(current_price, target_mean_price) -> dict`
(`{"pct": float | None, "verdict": str}`, verdict one of
Overvalued/Undervalued/Fair value/"No coverage"). This ~10-line
threshold (>+2%/<-2%/between) previously lived inline in
`app_pages/company_fundamentals.py`; duplicating it a second time for
Monitor Stocks would let the two pages drift out of sync. Company
Fundamentals was refactored to call this function too (its own inline
copy deleted), so both pages share one tested source of truth
(`tests/test_calculations.py::TestValuationAssessment`, covering every
verdict plus the exact ±2% boundary).

**Promoted the DB-first fundamentals read to `cached_db.py`** as
`fundamentals_summary()`/`invalidate_fundamentals_summary()`, mirroring
`reference_line_summary()`'s own V4.5.2 precedent exactly -- that move
happened specifically because a second page needed the same
DB-first-with-auto-capture cache, and that's the exact situation here.
Company Fundamentals' own private `_cached_read_fundamentals_from_db`
was deleted in favor of calling this shared version with a one-symbol
list.

**The "Refresh now" live-fetch handler stayed page-local**, deliberately
NOT centralized -- matching the *other* half of this app's own
established precedent: V4.9.3 gave `rebalance.py` its own local
`_refresh_stock_profile_live()` (a mirror of Monitor Stocks' own, not a
shared import) rather than sharing one. Monitor Stocks got a new local
`_refresh_fundamentals_live(symbols)`, wired into the page's existing
"Refresh now" button alongside the profile refresh (with its own,
separate stale-count warning -- mixing the two counts into one message
would misreport which columns are actually affected), and calling
`cached_db.invalidate_fundamentals_summary()` after saving.

**A real design correction made during implementation**: the plan
originally called for assessing against `fundamentals_summary()`'s own
`Current Price` field. Built that way first, then switched to assessing
against Monitor Stocks' own already-merged `Latest Price` column
instead -- `Current Price` (from `fetch_fundamentals()`'s `yfinance`
`.info` call) and `Latest Price` (from `fetch_stock_profile()`'s 90-day
price history) are two independent fetches that could show a slightly
different quote for the same symbol at the same moment. Assessing
against `Latest Price` keeps every price-derived column on this page
(Unrealized %, Weight %, and now Analyst Target %) reading off the
exact same number a user can see right next to it, instead of silently
introducing a second "current price" a sharp-eyed reader could catch
disagreeing.

**New columns merged into `holdings`** (right after the existing Target
Allocation merge): `Analyst Target` (= Target Mean Price), `Analyst
Target %`, `Assessment` -- computed via `valuation_assessment` applied
row-wise over `holdings["Latest Price"]`/`holdings["Analyst Target"]`.
A fourth, presentation-only column, `Fundamental Assessment` (Highlight
tab only, via a new small helper `_fundamental_assessment_text`),
combines all three into one string -- `"Undervalued (-8.0%, $47.63)"`
-- or `"No coverage"` alone when there's no analyst target.

**`TAB_COLUMNS`**: new `"Fundamentals"` entry -- `["Symbol",
"History90D", "Analyst Target", "Assessment", "Analyst Target %"]`
(reuses the page's existing History90D column, no new fetch) --
inserted right after `"Highlight"`. `"Highlight"` gets one new column,
`"Fundamental Assessment"`, appended after `"Dividend Yield %"`.
`"Overall"` gets the three non-duplicate columns (`Analyst Target`,
`Analyst Target %`, `Assessment` -- `Symbol`/`History90D` already
there) inserted right before `"Nearest Resistance (R %)"`, clustering
every assessment-style column together. Four new `column_config`
entries (`NumberColumn`/`TextColumn`, `help=` text explaining what
Analyst Target means and the sign convention).

### Testing and verification

465/465 tests passing (9 new `TestValuationAssessment` cases). Verified
against real `yfinance` data and the real dev Turso database: a direct
end-to-end round trip on `valuation_assessment()` fed from real cached
data before touching the page, matching Company Fundamentals' own
already-shown numbers exactly for the same symbol (BMY: `Fair value
(+0.9%, $66.21)` on both pages) -- confirming the two pages can't
disagree. A full sweep of all 55 real current holdings through the
exact merge/assessment logic (not just a few hand-picked symbols)
completed with zero exceptions -- 31 correctly read "No coverage"
(ETFs plus one thin-coverage closed-end fund).

## V4.12: Free-Text Symbol Search + Company Profile on Company Fundamentals

Branch `v4.12-fundamentals-symbol-search`, cut from `main` after v4.11
merged in.

### Context

Two related, direct user requests bundled onto one branch. First: after
being shown ServiceNow's ("NOW") real fundamentals in a chat-session
preview, the user asked whether Company Fundamentals could look up any
stock, not just a current holding -- confirmed and approved, explicitly
requiring a new branch be cut first. Second, once free-text search was
working: a screenshot of BP's own "Company Profile" panel on a
reference site (business description + Industry/Sector/Employees/
Market, e.g. "London, United Kingdom"), asking for the same section on
Company Fundamentals, positioned before the Valuation card. Both shown
in a chat-session preview against real `yfinance`/dev-DB data (NOW,
then BP) before being built into the app.

### Design decisions

**Free-text search added as a second input, not a replacement for the
holdings picker** (`app_pages/company_fundamentals.py` Zone 1). The
category-radio + `st.selectbox` picker stays exactly as V4.10 built it,
now guarded to only render when `available` (current holdings) isn't
empty; a new `st.text_input("Or look up any other symbol")` sits below
it unconditionally. `symbol = free_symbol or holding_symbol` -- typing
into the free-text box always wins, and `st.stop()` only fires if
neither is set. No data-layer change was needed: `cached_db.
fundamentals_summary()` / `market_data.fetch_fundamentals()` already
resolve any ticker `yfinance` can, not just a held one -- V4.10 already
built this generically, it just wasn't reachable when your holdings
list was the only path in.

**Company Profile pulled from the same `info` dict fundamentals
already fetches** -- zero extra API calls. `core/market_data.py`'s
`fetch_fundamentals()` now also reads `info["longBusinessSummary"]`,
`info["industry"]`, `info["sector"]`, `info["fullTimeEmployees"]`, and
`info["country"]`/`info["city"]`, confirmed field-for-field empirically
against BP's own reference-site panel. Same empty-vs-failure shape as
every other fundamentals field: blank/`None` for a symbol `yfinance`
doesn't carry these for (ETFs confirmed to have `Business Summary` but
not `Industry`/`Sector`/`Employees` -- the same equity-only-concept gap
`fetch_stock_profile()`'s Sector/Industry ETF fallback already has),
not treated as a fetch failure.

**`fundamentals_cache` extended with a real schema migration**
(`core/db.py`), not just new columns on the `CREATE TABLE` statement --
the table already exists in every deployed database from V4.10, and
`CREATE TABLE IF NOT EXISTS` is a no-op against it. New
`_migrate_fundamentals_cache_columns()`, mirroring
`_migrate_reference_lines_columns()`'s exact `PRAGMA table_info()` +
guarded `ALTER TABLE ADD COLUMN` pattern, wired into `init_db()`
alongside the other two migrations. `save_fundamentals_cache()`/
`fetch_fundamentals_cache()` extended with the six new columns
(Business Summary/Industry/Sector/Employees/Country/City).

**Company Profile section is skipped entirely, not shown empty**, when
none of Business Summary/Industry/Sector/Employees/Country are present
-- a real, valid outcome for some ETFs/funds, matching the page's
existing currency-mismatch-banner convention of only rendering when
there's something real to say. Rendered as two columns (`st.columns
([3, 1])`): the business-summary paragraph on the left, four `st.metric`
calls on the right (Industry/Sector/Employees/Market -- Market being
`", ".join(City, Country)`, whichever half is present) -- `st.metric`
for arbitrary text labels rather than numeric KPIs is already this
page's own convention (the Valuation card's verdict). Positioned right
after the symbol header and "Data last refreshed" caption, before the
currency-mismatch banner, per the reference screenshot's own layout
(profile above valuation).

**A schema-migration data gap discovered and backfilled during
verification, not shipped code**: a migration adds `NULL` columns to
*existing* rows -- it doesn't retroactively re-fetch them. Confirmed
live (GOOG, fetched fresh during testing, showed the section; EXEL,
cached back in V4.10, didn't) and explained directly when asked ("why
I see goog but I can't see Exel?"). Root-caused, then generalized:
queried the real dev database for every `fundamentals_cache` row
missing all six profile fields (59 symbols, not just EXEL), and ran a
one-time backfill -- batched `market_data.fetch_fundamentals()` for all
59 followed by `db.save_fundamentals_cache()` -- reusing the existing
fetch/save functions rather than one-off scripts per symbol. 59
succeeded, 0 failed. The dev server was also restarted (kill-by-port,
not command-line matching, per this project's own established
convention) specifically to clear `st.cache_data`'s in-memory,
process-wide cache, which has no TTL and doesn't invalidate on a
write from a separate script process -- confirmed the fix by reloading
and re-checking EXEL. **The same 59-symbol gap exists in the real
production database** until this backfill is also run there, or each
symbol is naturally re-visited/refreshed post-deploy.

### Testing and verification

469/469 tests passing (4 new cases: `TestFetchFundamentals`'s
happy-path/no-coverage/empty-list assertions extended with the profile
fields, plus a new failed-fetch-leaves-profile-blank test;
`TestFundamentalsCache`'s round-trip extended, plus a new
no-profile-stored-as-None test; new `TestFundamentalsCacheColumnMigration`
class mirroring `TestSymbolTypesOpenCategoryMigration`'s pre-migration
old-schema-simulation pattern, covering both "preserves existing rows,
adds new columns as null" and migration idempotency across repeated
`init_db()` calls). Verified against the real dev Turso database and
real `yfinance` data throughout, including the free-text search (NOW)
and Company Profile (BP, then generalized to all 59 previously-cached
symbols) chat-session previews shown before any code was written.

## V4.13: Portfolio Q&A via Hermes/Telegram

Branch `v4.13-hermes-portfolio-mcp`, cut from `main` after v4.12 merged in.
Not an `app_pages/` change -- new `mcp_server/` folder plus a small
extraction in `core/calculations.py`.

### Context

The user runs Hermes Agent (a separate CLI-based AI agent framework) as
four Telegram bots on a personal DigitalOcean VPS, one of them ("Rich")
themed around Stock & Investment. Direct request: let Rich answer real
questions about this app's own portfolio data -- holdings count,
Ex-Date, P/L, support/resistance -- instead of guessing from its own
training knowledge. Discussed at length before any code: whether this
needed MCP at all (Hermes already has generic code-execution tools, so
technically no), landing on MCP anyway specifically so Rich reuses this
repo's already-tested calculation logic rather than re-deriving
P/L/Ex-Date/reference-line math itself and risking numbers that quietly
disagree with what the app shows -- logic with real subtlety already
debugged multiple times across this project's history (FIFO realized
P/L, reference-line "passed" timestamps, dividend blending). Confirmed
via research that Hermes supports MCP servers per-profile (local
subprocess or remote, each bot has its own `config.yaml`) and that
`core/db.py`/`core/calculations.py` have zero Streamlit dependency,
reading Turso credentials from plain `os.environ` -- a standalone
process can import and call them directly, no duplication.

Also checked (read-only SSH) whether the VPS had RAM headroom for this
before building: 657MB available of 1.9GB, no swap configured. A
lighter dependency set than the full Streamlit app (no `streamlit`/
`plotly`) was chosen specifically because of this.

### Design decisions

**Shared-logic extraction first, discovered mid-build to matter more
than planned.** Two pieces of logic the MCP tools needed lived only as
page-local code: the Ex-Date-this-month predicate (inlined in
`monitor_stocks.py`'s cell-highlight styler) and "Total P/L" (page-level
arithmetic in `dashboard.py`/`monitor_stocks.py`, not one function).
Extracted to `core/calculations.py` as `is_ex_date_this_month()`,
`compute_investment_gain()`, and `compute_holdings_pl()` -- both pages
switched to calling these instead of their old inline code, verified
against real dev data to produce byte-identical numbers to the
pre-refactor version before any MCP code was written. Discovered while
extracting: Dashboard's "Investment Gain/Loss" and Monitor Stocks' "Total
P/L" aren't just different *scopes* of the same idea -- Dashboard's
Unrealized component is the xlsx broker statement's own figure for the
latest imported month (frozen, can lag real prices by up to ~1 month),
while Monitor Stocks computes Unrealized live from real-time prices.
Confirmed with the user (AskUserQuestion): `get_lifetime_pl` matches
Dashboard exactly, staleness included, rather than inventing a third,
always-fresh number that could disagree with what Dashboard itself
shows -- its response text always names the statement date.

**`mcp_server/portfolio_mcp.py`** -- a stdio MCP server (official `mcp`
Python SDK) living inside this same repo (not a separate repo, not
copied code), five tools:
- `get_holdings_count` -- `len(calculations.compute_current_positions(...))`.
- `get_upcoming_ex_dates` -- held symbols joined against
  `db.fetch_market_profile_cache()`'s Ex-Date, filtered via the new
  shared `is_ex_date_this_month()`.
- `get_holdings_pl` -- live Unrealized (current cached price - cost
  basis) + actual Dividends Received, via `compute_holdings_pl()`.
  Discovered mid-build: Monitor Stocks' own "Dividends Received" is
  ALSO blended with xlsx history (`blended_dividends()`), not a
  DB-only figure as first assumed -- this tool reads the same xlsx
  file to match exactly.
- `get_lifetime_pl` -- all-time Realized + frozen-statement Unrealized
  + all-time Dividends + Interest, via `compute_investment_gain()`
  called with the full history range (mirrors Dashboard's own
  Duration="All").
- `get_reference_line_status` -- which held symbols have passed their
  nearest support/resistance line, composing
  `db.mark_reference_lines_passed()` + `db.fetch_reference_lines()` +
  `calculations.nearest_reference_cell()` directly (the same pieces
  `cached_db.reference_line_summary()` composes, just called outside
  its `st.cache_data` wrapper) -- including the SAME auto-capture path
  for a symbol never checked before. The only tool that writes
  (reference-line "passed" timestamps, new captured lines) -- confirmed
  with the user (AskUserQuestion) to keep the credential read-write
  rather than strictly read-only, so this stays live instead of
  possibly stale; the server's own code is the enforcement boundary
  (never calls `save_trade`/`save_dividend`/`save_symbol_types`), since
  Turso doesn't appear to support per-table token scoping.

**Deliberately scoped to 5 tools for this first pass**, confirmed with
the user (AskUserQuestion) after surfacing that the app has real Q&A
surface these don't cover yet (dividend income, Dashboard's
growth-vs-principal KPIs, Target Allocation status, Analyst Target
valuation, Rebalance suggestions, detailed financials) -- ship these
five, prove the pattern end-to-end with a real Telegram round-trip,
then extend following the same pattern.

### Testing and verification

483/483 tests passing (`is_ex_date_this_month`/`compute_investment_gain`/
`compute_holdings_pl` new cases in `tests/test_calculations.py`).
Every tool additionally verified with a REAL stdio MCP protocol round
trip (a genuine subprocess spawn + client connection, not just a direct
function call) against the real dev Turso database: `get_holdings_pl`
and `get_lifetime_pl` both cross-checked to the exact dollar against
independent replicas of the pre-refactor page logic; `get_reference_line_status`
verified to correctly reproduce the app's own already-documented SGOV/SHV
edge case (zero swing candidates on a near-flat ETF) and safely skip an
unresolvable options-contract symbol, rather than erroring.

### Considered and explicitly deferred

- **More tools** beyond the 5 shipped -- see "deliberately scoped" above.
- **Per-table Turso token scoping** -- not a capability this session's
  research found; the write-access boundary rests on the MCP server's
  own code, not the database.
- **Moving the whole Streamlit app onto the same VPS** -- discussed and
  set aside separately (RAM headroom too tight without adding swap
  first); unrelated to this MCP work, whose own footprint is much
  lighter than the full app.

## V4.14: Turso Database Backup (Dashboard Button + Script)

Branch `v4.14-turso-backup`, cut from `main` after v4.13 merged in.

### Context

Started as a question -- which sidebar pages can be skipped for now -- and
turned up a real gap. The System Backup page (V2.3) backs up
`data/portfolio.db`, a frozen pre-Turso snapshot the running app stopped
reading in V3, so it never protected the real data; `docs/BACKUP_AND_TESTING.md`
already carried that caveat. The real safety net was Turso's automatic 24-hour
point-in-time recovery plus a manual "Export Database" from the Turso dashboard.
The user asked for a manual backup first (script), then for a button inside the
app so it can be done whenever wanted, and for the System Backup page to be
hidden.

### Design decisions

**`core/backup.py::export_database_to_sqlite(source_conn, dest_path)`** copies a
live database into a standalone local SQLite file: recreates every table from its
own CREATE statement, copies every row, then recreates indexes/views/triggers
*after* the data load (a trigger created first would fire on the copied rows).
SQLite-internal tables are skipped. Sets WAL mode, because Turso's "Upload SQLite
File" restore path requires it. Read-only against the source (SELECT/PRAGMA
only). Verifies per-table row counts, refuses to overwrite an existing file, and
deletes a half-written file on any failure so a broken file can't be mistaken for
a backup. Takes an injected connection, the same convention as `core/db.py`.

**Naming**: `bk-turso-<env>-<version>-<ddmmyy>-<hhmm>.db`, `<env>` from `APP_ENV`
and stripped to alphanumerics, so a dev copy can never be mistaken for real data.
Deliberately a different prefix from the old `bk-portfolio-*`, so
`list_backups()` and the hidden page never pick these up.

**Two entry points, one function.** `scripts/backup_turso.py` (manual, saves to
`data/backups/`, `--secrets <toml>` selects which database -- the saved
`.streamlit/secrets.prod.toml.bak` for prod; prints the host it is backing up so
the label is checkable). And a **Backup DB** button in the Dashboard sidebar's
new "DB Back up" section, via `backup_turso_database_bytes()`, which builds the
file in a temp directory and returns bytes for `st.download_button`. The button
downloads to the user's PC rather than saving on the server, because the
deployed app's disk is ephemeral -- a file saved there would vanish. It is a
deliberate two-step (Backup DB, then Download backup): the file name carries the
time of the backup, and a single deferred download button would stamp the name
when the page rendered instead of when it was clicked; the first step also shows
the table and row counts as feedback.

**System Backup page hidden, not deleted**: one `st.Page` line removed from
`dashboard_app.py`; `app_pages/backup.py` and the old helpers stay, so re-adding
is one line.

### Testing and verification

500/500 tests (17 new in `tests/test_backup.py`: row-for-row copy, indexes/views,
trigger ordering, AUTOINCREMENT continuation, WAL mode, refuse-overwrite,
cleanup on failure, bytes helper, env-label sanitising). Verified against the
real databases, not just fakes: the script's output for both dev and prod passes
`PRAGMA integrity_check`, every table's row count matches the live database, and
`trades`/`dividends` are row-for-row identical to live. The button was exercised
by driving the real Dashboard page with Streamlit's `AppTest`: it renders with no
errors, builds nothing until clicked, and after a click the stored bytes are an
intact database matching live. The browser download step itself was left for the
user to try.

### Considered and explicitly deferred

- **Restore**: not built and not tested end to end. Turso's "Upload SQLite File"
  is the documented path and these files are in the format it requires.
- **Scheduling**: offered (Windows Task Scheduler on the PC, or cron on the VPS,
  which already has the prod credential and a Dropbox mount) but not built --
  manual first, per the user.

## V4.15: Company Fundamentals for Rich

Branch `v4.15-mcp-company-fundamentals`, cut from `main` after v4.14 merged in.

### Context

Rich (the Hermes Telegram bot) had five MCP tools from V4.13, none reaching the
Company Fundamentals page the user likes and wanted to use through the bot ("is KO
overvalued?", "what are AAPL's key ratios?"). Only the verdict logic
(`valuation_assessment`) was shared code; the KPI and ratio maths lived inline in
`app_pages/company_fundamentals.py` -- the same situation P/L was in during V4.13,
so the same fix: move the maths into `core/calculations.py` so the page and the bot
call one implementation.

Confirmed with the user (AskUserQuestion): the tool fetches a never-stored ticker
live and saves it (as the page does), with an optional refresh; and v4.14 was merged
to `main` first, this branch cut from the updated `main`.

A finding that removed a planned step: the V4.12 notes warned that prod's
`fundamentals_cache` would need a profile backfill. Reading the local prod backup
showed prod already has the profile columns and none of its rows lack profile data,
so no backfill was needed. Also about half of the cached rows are ETFs with no
financial statements, so ETFs are a first-class case for this tool.

### Design decisions

**Shared maths extracted, page proven unchanged.** `latest_statement_value`,
`statement_series`, `safe_divide`, `yoy_pct` (moved from the page's private helpers)
and a new `compute_key_ratios(income, balance)` (gross margin, operating margin,
return on equity, debt/equity, current ratio, each `None` when an input is missing)
now live in `core/calculations.py`; the page calls them and its private copies are
gone. Before touching anything, the real page was driven with Streamlit's `AppTest`
for seven symbols covering each path (fully populated, currency mismatch, a bank
with missing ratio inputs, statements without analyst coverage, an ETF) and every
metric, table, warning and chart fingerprint recorded; recorded twice to prove the
snapshot is deterministic. After the refactor the same snapshot showed 0 differences
across 77 fields, and the comparison was shown to catch a deliberately altered
metric and sparkline. (The first snapshot missed the KPI sparklines because they are
`vega_lite_chart` elements; caught by counting chart elements against the page,
fixed and re-recorded before the baseline was used.)

**Text building and the write path live in tested `core/` modules, not the MCP
file.** `core/fundamentals_summary.py` (`summarize_fundamentals`, `normalize_symbol`)
turns a stored row into the chat answer using only the shared functions, so it can't
disagree with the page; `core/fundamentals_capture.py` (`capture_fundamentals`)
fetches one symbol and saves it. Both are pure enough to unit test with an injected
connection and a fake yfinance module, which the MCP virtualenv (not part of the
normal test run) could not offer.

**`get_company_fundamentals(symbol, refresh=False)`** in `mcp_server/portfolio_mcp.py`,
a thin wrapper: validate the ticker, read the stored row, capture live when absent or
when `refresh` is set, summarise. The answer states the date of the data. ETFs/funds
(all statements empty) get profile, price and a plain "no financial statements" line.
Statement figures are labelled in the statement's own currency when it isn't USD --
deliberately unlike the page, which prints "$" and relies on a warning banner a chat
answer doesn't have (`$3,809,054M` for TSM would really be TWD).

**Safety of the new write.** Only a fetch that returned a real Current Price is
saved -- the same success signal `fetch_fundamentals` already uses -- so an unknown
symbol, a typo or a Yahoo outage saves nothing and can't blank a good stored row; a
failed refresh leaves the existing row untouched (unit tested). The ticker is
validated (`^[A-Z0-9.^=\-]{1,20}$`) before it can become a database key. The write
boundary is still code, not the database (Turso has no per-table tokens), now
covering two tables: `reference_lines` and `fundamentals_cache`.

### Testing and verification

577/577 tests (77 new: 27 for the extracted maths, 42 for the summary text, 8 for
capture). Through a real stdio MCP client against the dev database: every answer for
the seven symbols was cross-checked value by value (profile, valuation price/target/
verdict/gap/analyst count, four KPIs with YoY, five ratios, currency and ETF notes)
against what the real page rendered; input handling checked (case/space trimming,
SQL-looking and plain-English input rejected without a database call, unknown ticker
reported). Capture and refresh were checked against real Yahoo Finance: a first lookup
of a never-stored ticker (CRM) was saved with a price matching a direct Yahoo fetch and
the next lookup served from storage; `refresh=true` on KO updated the stored row and
matched Yahoo; an unknown symbol and the options-contract symbol already in the
portfolio saved nothing. The page was then rendered for both symbols and matched the
tool. Finally a full dev backup before and after (using the V4.14 script) was diffed
table by table: 12 of 13 tables identical, and in `fundamentals_cache` only the new
ticker added and KO updated.

Not yet done at time of writing: deployment to the VPS and a Telegram round trip on
prod. Yahoo Finance has blocked shared cloud IPs before, so a live lookup from the
VPS may fail; the tool then says so and saves nothing.

Later note (19 Sep 2026): it was deployed to the VPS, but Rich's log shows no call to
`get_company_fundamentals` since, so the Telegram check on prod is still open -- see the
"Rich answered without the tool" finding under V4.16.

### Considered and explicitly deferred

- **"Which of my holdings look under/overvalued"** -- Monitor Stocks' Fundamentals tab
  (V4.11) already computes it per holding; the natural next tool.
- **ETF-specific facts** (expense ratio, holdings) -- ETFs get profile and price only,
  and about half of the cached symbols are ETFs, so this is the likeliest follow-up.
- Statement tables and multi-year history, and comparing two tickers.

## V4.16: Company Health Summary

Branch `v4.16-fundamentals-health`, cut from `main` after v4.15 merged in.
**Status: built and verified on dev (Steps 0-6, 794/794 tests passing); merge, VPS
deployment and the Telegram check on prod (Step 7) are pending the user's go-ahead.**
This section holds the plan, the evidence and each step's outcome.

### Context

The user wants a plain "is this company healthy?" read built from the statements the
app already stores, in three places:

1. A **Summary of Health** section on Company Fundamentals, above
   "Valuation -- Analyst Target".
2. A **Health** column on Monitor Stocks' Highlight tab, right after
   Fundamental Assessment, with Target Status, Rebalance Action and Trade $ hidden.
3. Rich (the Hermes Telegram bot) able to use it through MCP.

The user wrote "Healthy"; the app wording is **Health** (a noun, like the neighbouring
column names), with the verdict labels Healthy / Mixed / Weak.

The rules were designed and stress-tested in chat first, using scratch scripts outside
the repo (nothing written to any database). Result on 50 companies (held stocks,
companies from sectors not held, and hand-picked stress cases): 28 Healthy, 12 Mixed,
10 Weak; all six stress cases expected to look weak were rated Weak; making every
threshold 15% stricter changed the verdict of 7 of the 50, and 15% more lenient only 2.
Self-assessed at 7.5/10: the shape is sound, but the thresholds are judgment calls,
which is why a cross-check against published scores is a build step (Step 2).

### Decisions confirmed with the user

1. **Rich's scope**: per-stock health inside the existing `get_company_fundamentals`,
   plus a new portfolio-wide `get_holdings_health` ("which of my stocks look weak?").
2. **Hidden columns**: Target Status, Rebalance Action and Trade $ are hidden
   **everywhere on Monitor Stocks** (Highlight and Overall tabs). The Target Allocation
   page keeps them.
3. **Validation**: cross-check the rules against the Piotroski F-score and Altman
   Z-score as a build step (scratch analysis, not shipped).

### The rules

Three groups, each a set of measures. A measure is green, yellow or red against a
threshold pair (green at / yellow at; otherwise red). Every input comes from the shared
maths already in `core/calculations.py` (`compute_key_ratios`, `statement_series`,
`latest_statement_value`, `safe_divide`, `yoy_pct`), so the page and the bot can't
disagree.

| Group | Measure | default | low_margin | cyclical | leveraged |
|---|---|---|---|---|---|
| Profit & cash flow | Gross margin | 40% / 20% | 30% / 15% | 25% / 10% | 40% / 20% |
| | Operating margin | 15% / 5% | 10% / 4% | 10% / 3% | 15% / 5% |
| | Return on equity | 15% / 8% | 15% / 8% | 12% / 6% | 6% / 2.5% |
| | Free cash flow margin | 10% / 0% | 5% / 0% | 8% / 0% | not rated |
| Debt & risk | Debt / equity (lower is better) | 1.0 / 2.0 | 1.0 / 2.0 | 1.0 / 2.0 | 2.0 / 4.0 |
| | Current ratio | 1.2 / 0.7 | 1.0 / 0.6 | 1.2 / 0.7 | not rated |
| | Debt / operating cash flow, years (lower is better) | 2.5 / 5.0 | 2.5 / 5.0 | 2.5 / 5.0 | 5.0 / 8.0 |
| Growth | Revenue, 3-year annual growth | +5% / -2% | same | same | same |
| | Net income, year over year | +5% / -2% | same | same | same |
| | Earnings consistency (stored years, normally 4) | see below | same | same | same |

- **Which profile**: an industry containing Hardware, Distribution, Grocery, Discount
  Stores or Auto Manufacturers is always `low_margin`. Otherwise by sector: Technology,
  Healthcare, Communication Services, Financial Services -> `default`; Consumer
  Defensive, Consumer Cyclical -> `low_margin`; Industrials, Energy, Basic Materials ->
  `cyclical`; Utilities, Real Estate -> `leveraged`. A missing or new sector name falls
  back to `default`, so every one of Yahoo Finance's 11 sectors is covered, including
  ones the user doesn't hold yet.
- **Special cases**: net income going from a loss to a profit is yellow ("turned
  profitable" -- can't tell a one-off from a recovery); still negative is red. Revenue
  growth is skipped when the first or last year isn't positive. Earnings consistency
  needs at least 3 years: no loss year is green, exactly one loss year with the latest
  year profitable is yellow, otherwise red. Debt of zero is green ("no debt"); debt with
  no positive operating cash flow is red. Negative equity is a red debt flag and ROE is
  skipped (it would be meaningless).
- **Bank, lender and fund-shaped statements** (no Gross Profit and no Current Assets)
  don't fit margin and liquidity ratios, so they are rated on ROE and growth only and
  labelled "partial".
- **Combining**: a group's light is the mean of its measures (green 2, yellow 1, red 0;
  at least 1.5 is green, at least 0.75 yellow, else red). The overall light is the mean
  of the group means with the same cut-offs, then two caps: any red group holds the
  overall at Mixed, and the hard flags **losing money** (latest net income below zero)
  and **burning cash** (latest free cash flow below zero) cap at Mixed on their own and
  force Weak together. Fewer than 3 measures in total means **Not rated**.

### Design

**`core/health.py`** (new, pure: no Streamlit, no database, unit tested), a cleaned port
of the scratch reference. `assess_health(income, balance, cashflow, sector, industry)`
returns the overall light (or `None` for Not rated), each group's light with its
measures (name, shown value, light), the flags, the red measures, whether it is partial,
the measure count and the profile used. `format_health_cell(result)` gives the table
text (`🟢 Healthy` / `🟡 Mixed` / `🔴 Weak` / `—`, plus ` (partial)`), and
`describe_health(result)` the multi-line text Rich reads. All thresholds live in one
constants block.

**Company Fundamentals**: the section sits above the Valuation subheader: one verdict
line, three group columns each with its light and its measures (value plus light), one
"why" line naming the red measures and flags, a caption saying it is a rule of thumb and
not advice, and a help tooltip listing the rules. Hidden for ETFs/funds (no statements).
`cashflow = row["Cash Flow"]` currently is read after the Valuation block, so it moves
up. No new fetch: it uses the row the page already loads.

**Monitor Stocks**: `holdings["Health"]` is built from the `fundamentals` rows the page
already loads (`cached_db.fundamentals_summary`), so there is no extra fetch. It gets a
`column_config` entry with help text and sits in `TAB_COLUMNS["Highlight"]` right after
"Fundamental Assessment". The three hidden columns are removed from `TAB_COLUMNS` for
Highlight and Overall only; the target-status merge and their `column_config` entries
stay, so showing them again is a one-line change (the same reversible pattern as the
hidden System Backup page). Cost of leaving them computed is negligible.

**MCP** (`mcp_server/portfolio_mcp.py`, `core/fundamentals_summary.py`):
- `summarize_fundamentals` appends the health block, so `get_company_fundamentals`
  answers "is KO healthy?" with the same verdict the page shows.
- New read-only `get_holdings_health()`: current holdings joined to the stored
  `fundamentals_cache`; the answer groups Weak / Mixed / Healthy, gives the reason for
  each Weak and Mixed, counts ETFs (no statements), and names held symbols not yet
  stored. No writes, no live fetch, so no new failure mode from Yahoo blocking the VPS.
- Rich's `SOUL.md` tool list gets the new tool at deploy time.

### Implementation steps

Built one step at a time; each is verified (`py_compile` and the full `pytest -q`) and
checked in on before the next starts. "You" is the user.

| Step | What | UI-testable? | Your part |
|---|---|---|---|
| 0 | Cut `v4.16-fundamentals-health` from `main` | No | -- |
| 1 | `core/health.py` + `tests/test_health.py`: every band boundary, every sector and the unknown fallback, industry overrides, bank-shaped, negative equity, flags and caps, group averaging, fewer than 3 measures, cell formatting. Parity check: same verdicts as the scratch reference over the same 50 companies | No | Read the summary |
| 2 | **Validation** (scratch, not shipped): compute Piotroski F-score and Altman Z'' from the same statements; report rank agreement with the health score and the biggest disagreements with reasons. Adjust a threshold only for a systematic, explained disagreement; re-run Step 1's tests and parity | No | Decide on any proposed threshold change |
| 3 | Company Fundamentals section. First record the `AppTest` snapshot baseline (same tooling as V4.15), add the section, re-snapshot: only the new section may differ | Yes | Open the page for KO, BMY, VLY and an ETF: section present on the first three, absent on the ETF, Valuation below it unchanged |
| 4 | Monitor Stocks: snapshot the Highlight and Overall tables, add Health, hide the three columns, diff: every remaining column identical; Health equals the Company Fundamentals verdict for every held symbol | Yes | Open Highlight: Health beside Fundamental Assessment, the three columns gone; same on Overall |
| 5 | MCP: extend the summary, add `get_holdings_health`; verify through a real stdio MCP client against dev (values cross-checked against the page and the health module), and a before/after diff of every table showing the new tool writes nothing | No | Read the summary |
| 6 | Docs: finalise this section; VERSION_CONTROL, CHANGELOG, ARCHITECTURE tool table, `mcp_server/README.md`; also correct the V4.15 note that says the Telegram check is pending, once the user reports it | No | Review |
| 7 | On the user's go-ahead: merge to `main`, tag `v4.16`, push; then on the VPS `git pull`, back up and update Rich's `SOUL.md`, restart Rich, confirm; then a Telegram test on prod | Telegram | Ask Rich "is KO healthy?" and "which of my stocks look weak?" |

Nothing is committed, merged, pushed or deployed without the user asking for it.
Steps 0-6 are done (outcomes below); Step 7 is pending.

### Step outcomes

**Step 1 -- `core/health.py` (done).** 197 new tests (774 passing in total). The port was
checked against the chat-approved reference over the same 50 companies (30 held, 12 from
sectors not held, 8 stress cases): 0 mismatches on verdict, profile, partial flag,
measure count, flags, every group light and every measure's shown value and light
(28 Healthy / 12 Mixed / 10 Weak); the comparison was shown to catch a deliberate
threshold change (2 companies flagged). Three small refinements beyond the design:
`assess_health` returns `None` for "no statements" (ETF/fund, cell "—") but a dict with
`overall = None` for "too few measures" (cell "⚪ Not rated"), so an unrated stock doesn't
look like an ETF; a `health_reasons()` helper feeds the page's "why" line and Rich's
Weak/Mixed list; earnings consistency counts the stored years (normally 4).

**Step 2 -- cross-check against published scores (done; no threshold changed).** Scratch
analysis outside the repo on the same 50 companies' stored statements: the Piotroski
F-score (9 signals; year-end total assets stand in for the textbook's beginning-of-year
assets because only 4-5 years are stored; bank-shaped statements score on the 7 signals
they have) and the Altman Z'' score (non-manufacturing variant, no constant; safe above
2.6, distress below 1.1; not applied to the 5 bank/fund-shaped statements, per Altman's
own exclusion of financials).

| Rank agreement (Spearman) | health score | health verdict |
|---|---|---|
| vs Piotroski (n=50) | +0.33 | +0.36 |
| vs Altman Z'' (n=43) | +0.51 | +0.42 |
| Piotroski vs Altman (baseline) | +0.23 | |

The two published scores agree with each other less (+0.23) than either agrees with the
health score, so they can't adjudicate individual thresholds; they are a sanity check on
direction, and on that the health score passes. Against Piotroski's *level* signals
(ROA > 0, operating cash flow > 0, cash flow > net income) the health score correlates at
+0.45, against its *change* signals (margin up, liquidity up, leverage down, no dilution,
turnover up) at +0.08 -- Piotroski rewards improvement, health rates the current level.

Eight of the 50 verdicts sit at opposite ends from a published score. All fall into
explained families rather than a rule error:

- **Altman rewards cash and punishes structural leverage.** Cash-rich loss-makers (a
  biotech, a launch-stage rocket company) are Weak on health (losing money) but "safe"
  on Z'', whose working-capital term is inflated by cash raised. Regulated utilities
  (NEE, DUK) and REITs are "distress/grey" on Z'' because thin working capital and heavy
  debt are structural there, which is what the `leveraged` profile exists for.
- **Piotroski rewards improvement.** Stable large caps (an asset manager, a pharma
  giant, a bank) score low because margins, liquidity or share count didn't improve;
  net income running above operating cash flow in the latest year, after wide swings
  between years, made the pharma giant fail "cash flow > net income"; a bank's operating
  cash flow includes loan flows, so "cash flow > 0" means little.
- **A loss-maker with a strong balance sheet (INTC)** is Weak on health (losing money
  and burning cash) but mid on Piotroski and safe on Z''.

Mean rank gap (health minus published, in percentiles) by profile: default +0.02,
cyclical -0.07, low_margin -0.06, leveraged +0.35 (3 companies, the Altman blind spot
above). By sector only Energy stands out at -0.26 (3 companies): their 3-year growth
window starts at the 2022 oil-price peak, so revenue and profit growth read red while
profit, debt and cash flow are fine, and the red group holds them at Mixed.

What-if variants (each re-run through both scores; verdict flips versus today):

| Variant | Agreement with published scores | Verdict flips |
|---|---|---|
| Net-income growth red only below -10% / -5% (today -2%) | no gain | 1 / 0 |
| Bank-shaped ROE bands 12% / 6% (today 15% / 8%) | slightly worse | 1 |
| Drop debt / operating cash flow | slightly worse | 0 |
| Looser growth bands for `cyclical` only | no gain | 1 (an oil producer, Mixed to Healthy) |
| All margin / return / debt thresholds 15% more lenient | mixed | 1 |
| All margin / return / debt thresholds 15% stricter | higher | 6 (NEE, DUK, a REIT, JPM, COST, an oil major) |

The stricter variant is the only one that raises agreement, but three of its six flips
(NEE, DUK, the REIT) are the leveraged names Z'' is known to misjudge, and NEE and DUK sit
at 1.75x debt/equity against a green edge that moves from 2.0x to 1.74x -- borderline
names being borderline, not evidence that the thresholds are wrong. **Outcome: no
threshold changed.** Recorded watch items rather than changes: cyclicals' growth measured
from a cycle peak (Energy), cash-rich loss-makers rated on a loss without a cash-runway
measure (cash / annual burn -- deferred), and structurally thin-margin names such as COST
(already a known limit).

**Step 3 -- Summary of Health on Company Fundamentals (done).** The real page was driven
with Streamlit's `AppTest` (dev database) for 12 symbols covering every rule profile, a
bank-shaped and a fund-shaped statement, loss-making companies and an ETF, and everything
it rendered was recorded before the edit (recorded twice: identical across 132 fields).
After the edit: 99 fields identical, 0 unexpected differences, and the only additions are
the new subheader, markdown and caption; metrics, tables, charts, tabs and warnings are
untouched for every symbol, and an ETF shows no section. The rendered text (verdict,
group headings, every measure line, the Watch line, the caption) matched the health module
for the same stored row in 244 checks, the section sits directly above the Valuation
subheader, and the "not rated" branch was exercised with a forced result. One change came
out of reviewing the output: percent measures show one decimal, like Key ratios on the
same page (a return on equity of 7.7% had displayed as a red "8%" beside a yellow-at-8%
threshold, which read as a contradiction); verdicts are unaffected and parity with the
reference still holds.

**Step 4 -- Health column on Monitor Stocks (done).** Every tab of the real page (8 tabs,
two "Filter by type" settings) was recorded before the edit and after: Highlight went from
15 to 13 columns (Health inserted after Fundamental Assessment; Target Status, Rebalance
Action and Trade $ removed), Overall from 37 to 34 (the three removed), and every column
present both times has identical values and identical column config; the six other tabs
and all page metrics are identical (521 checks, 0 problems). The Health column equals an
independent recomputation from the stored rows for every symbol, and equals what the real
Company Fundamentals page rendered for every held symbol with statements (plus a sample
of funds, shown as a dash on both). The hidden columns are still computed and still
configured, so showing them again is a one-line change.

**Step 5 -- MCP (done).** `summarize_fundamentals` now appends the health block (verdict,
each group with its measures, what to watch, the rule profile used) after the key ratios;
an ETF/fund still stops at "no financial statements". New `summarize_holdings_health()` in
`core/fundamentals_summary.py` (tested, pure, like the rest of the text building) and a thin
read-only `get_holdings_health` tool over it: holdings grouped Weak / Mixed / Healthy with
the reasons for each Weak and Mixed one (the same text the pages show), a line for healthy
holdings that still carry a red measure, the date range of the stored data, and separate
lines for ETFs/funds, too-little-data and held symbols not stored yet. It reads stored
rows only -- no live fetch, so no new failure mode when Yahoo blocks the server -- and
writes nothing. 20 new tests (794 passing). Verified through a real stdio MCP client
against the dev database: the tool list shows the new tool with no arguments and the six
older ones intact; the `get_holdings_health` answer matched what the real Monitor Stocks
page rendered in its Health column (same members in every group, same ETF and not-stored
lists) and an independent recomputation (reasons, stored-date range, counts); the health
block in `get_company_fundamentals` matched the real Company Fundamentals page measure by
measure (verdict, group lights, every value and light, the Watch line) for 13 symbols and
is absent for an ETF; input validation and the other tools are unchanged. A full dev
backup before and after, diffed table by table: all 13 tables identical, i.e. the new
tool and block write nothing.

### Rich answered without the tool (finding after Step 5)

While Step 6 was being written the user asked Rich, on Telegram, to check the "health"
of a held stock. Rich's `state.db` shows what it did: `write_file` (a small yfinance
script into its workspace), then `terminal` running that script with the MCP server's
Python, then its own written analysis -- no `mcp__portfolio__...` call at all. Its
figures were Yahoo's trailing-period ones and differed from the app's annual-statement
figures (an operating margin flagged as a watch item at 7.6% where the app's tool reads
18.5%, green); the overall conclusion happened to agree. The file was written without
the confirmation Rich's `SOUL.md` requires.

Why it is expected and what it changes: the VPS was still on V4.15 (the repo at the v4.15
merge, no health code) and Rich's routing text names valuation, key ratios, revenue,
profit, debt and business profile but not "health", so it improvised. Two consequences
for Step 7: (1) Rich's `SOUL.md` must name health explicitly, say which question goes to
which tool, forbid ad-hoc scripts for these questions and repeat the ask-before-creating-
files rule (suggested wording in `mcp_server/README.md`); (2) the Telegram check is
verified from Rich's log -- a `mcp__portfolio__get_company_fundamentals` /
`get_holdings_health` call must appear -- and by the reply containing the tool's own
"Health: ..." and "Rules used: ..." lines, not by the reply merely sounding right. The
same log also showed the V4.15 tool has not been called yet, and that Rich's model is now
`deepseek-v4-pro` rather than the Gemini model it started on, which affects how reliably
it routes to tools.

### Deployment plan (Step 7, on the user's go-ahead)

1. Commit on the branch, merge to `main` with `--no-ff`, tag `v4.16`, push.
2. On the VPS: `git pull` in the repo; no new dependency (`core/health.py` needs only
   pandas, already in the MCP virtualenv); no database change or backfill (health reads
   the `fundamentals_cache` rows prod already holds).
3. Back up Rich's `SOUL.md` and `config.yaml`, update `SOUL.md` per the finding above,
   restart Rich (`hermes -p rich gateway restart`), confirm the MCP child process is up
   and lists the new tool.
4. Telegram test: "is KO healthy?", "which of my stocks look weak?", and an ETF question;
   then read Rich's log to confirm the tool calls and compare the answers with the app.

### Verification plan

- After every code step: `py_compile` and the full `pytest -q` (577 passing on `main`).
- Regression: the `AppTest` before/after snapshots in Steps 3 and 4 -- the existing
  content must be identical, only the new section or column may differ.
- Logic: parity with the scratch reference (Step 1) and the Piotroski/Altman
  cross-check (Step 2).
- MCP: real stdio round trips, cross-check against the page, and a table-by-table diff
  of a dev backup before and after to prove the new tool is read-only.
- Final: the user's Telegram questions on prod, verified from Rich's log.

Results: everything above except the final item is done -- see the step outcomes. The
final item is Step 7.

### Known limits and considered but deferred

- Thresholds are rules of thumb on annual data; sector and industry are coarse
  (hardware makers, funds, financing arms inside industrial groups; share buybacks
  distort debt/equity, partly offset by the debt / operating cash flow measure). The
  page caption says so. The validation step narrows this but doesn't remove it.
- A Health column on Monitor Stocks' Fundamentals tab (cheap follow-up), a
  per-industry threshold table, ETF-specific health (expense ratio, holdings), and a
  trend of health over time.
- The v4.15 and v4.16 Telegram round trips on prod are still to be done; Rich improvised
  the one health question it has been asked (see the finding above).
- Health is not yet a column on Monitor Stocks' Fundamentals tab, and Rich has no
  "health of a category" question.

## V4.17: Record Trade before/after preview, and V4.17.1: Rebalance save refresh

Branches `v4.17-trade-preview` and `v4.17.1-rebalance-save-refresh`, both cut from
`main` and merged with `--no-ff`. Not tagged yet.

### V4.17 -- position preview on Record Trade

**Context.** Before saving a trade the user wanted to see what the position becomes
(shares, average cost, cost basis, P/L) for a buy or sell, to weigh the decision.

**Design.** `preview_trade_position(trades, symbol, side, quantity, price, market_price)`
in `core/calculations.py` is pure and writes nothing. It reuses the FIFO lot book the
current position already uses: a buy adds a lot at the entered price; a sell removes
the oldest lots first, so the remaining average cost can move. It raises `ValueError`
for a sell larger than the holding. Commission is ignored, since it is only known on
save. The market price is the cached Latest Price that Monitor Stocks already shows.
The page shows the two columns only once quantity and price are both filled in, and
falls back to the old one-line position when a sell would be an oversell.

**Verification.** 13 unit tests (`tests/test_trade_preview.py`) for the math, including
the fixture matching the screenshot's cost basis (4.36127 shares, 567.53), a sell that
stops partway into a lot, selling everything, and bad inputs. The real page was driven
on dev for a buy, a sell and an oversell. A second change on the same branch collapsed
the order and fee fields by default (opening them when a parsed slip filled a fee) and
moved Save Trade out of the bordered box, with `st.form(border=False)`.

**Known limit.** A symbol not already held has no cached price, so its P/L shows as
unavailable. Planned follow-up if wanted: a price lookup for new symbols.

### V4.17.1 -- Rebalance & Reallocate summary refresh, buy progress

**Problem.** After Save changes, the saved row appeared in the table, but % allocated,
% remaining and Invest $ kept the pre-save numbers. Cause: the summary and the Invest $
column were drawn from the snapshot before the save ran in the same run, and the
follow-up rerun was fragment-only and did not redraw them. Reproduced on dev with the
real page (the database and the snapshot were already correct; only the display lagged).

**Fix.** Save, Amount change and Reset now call a full `st.rerun()` after refreshing the
snapshot. The "Saved N row(s)" confirmation is kept in session state and shown after the
rerun, since a rerun would otherwise drop it. Trade-off: a full rerun can reset the
page's scroll position after a save.

**Buy progress.** A line under Div Contrib % / New Contrib %: "bought X of Y symbols ·
$A of $B planned". Y counts rows with % Reinvest above 0; X counts those ticked
Bought?. $A is their Invest $, and $B is the Invest $ of every planned row. Bought? only
records a reminder, not a trade. Read from the same snapshot as the summary.

**Verification.** Dev only, with the real page: a saved % appeared in the summary in the
same run, the confirmation showed, and the progress counts matched the saved plan. The
dev plan rows used for testing were cleared afterwards. Browser check on prod is still
the user's to do.

**Test-harness lesson.** A test that writes plan rows for symbols that have no row yet
silently does nothing (the page only creates a row when a symbol is edited). Check the
saved rows before reading any page result.

## V4.18: Q3 2026 statement import

Branch `v4.18-statement-2026-q3`, cut from `main` after v4.17.1 merged in.
Data-only release: no page looks or behaves differently.

### What this is

The user's broker publishes a new monthly statement PDF; three had accumulated
(July, August, September 2026). The same pipeline V2's original statement work built
(`scripts/extract_statement.py`, grid-based `pdfplumber` extraction; `scripts/
merge_into_workbook.py`, append + reconciliation checks) was reused unchanged, following
the same process the May/June 2026 import used.

### What was done

1. Extracted all three PDFs and ran the same 5 reconciliation checks the workbook
   already carries for every prior month (cash identity, transaction sum vs summary,
   dividend sum vs summary, holdings sum vs summary, prior-month-ending vs this-month-
   beginning) *before* writing anything -- all five landed at or near zero, same small
   per-row rounding the existing months already show, and the monthly cash chain was
   unbroken.
2. Merged into a new workbook, `data/Offshore_Statements_2023-01_to_2026-09.xlsx`.
   Updated every reference to the old filename: 4 app pages, the MCP server, 4
   one-off/`scripts/` tools, and one test file (two real-data self-consistency counts
   re-verified at 100% match on the larger history).
3. Removed the superseded June workbook -- only one workbook has ever been tracked in
   git (the April predecessor never was), and the source PDFs for every month stay in
   `reports/`, so nothing is lost.
4. Independent verification beyond the per-statement checks: `scripts/
   full_history_check.py` over all 45 statements the app has ever ingested (0
   extraction errors, 0 reconciliation issues, no missing/duplicate months) and
   `scripts/check_holdings_continuity.py` (1,669 symbol-months, 0 quantity mismatches,
   0 "ghost" holdings). The real Dashboard page, driven on dev, showed a Portfolio
   Value matching the September statement's total exactly.

### Dev vs prod: the live trades/dividends tables

Moving the workbook's cutoff from June to September doesn't, by itself, change how
current positions are computed (`compute_current_positions` sums the whole live trades
table regardless of any cutoff) -- so nothing breaks by shipping the code alone. But
the live table's accuracy for anything since July depends on whether that activity was
ever logged into the app, which turned out to be very different between dev and prod:

- **Dev** had no real July-September activity logged at all (only 4 obviously synthetic
  test rows -- round share counts, round prices). Those were cleared and the seed
  script re-run with `--force`, bringing dev's live trades (1,022 rows) and dividends
  (1,005 rows) current through September. Verified against the September Holdings
  sheet: every one of 58 held symbols matched exactly.
- **Prod** had the opposite situation: 101 real manual trades and 106 real manual
  dividends logged live via Record Trade from July through the day of this import,
  reflecting genuine day-to-day use. The exact matcher the Reconciliation page itself
  uses found almost no byte-identical matches against the statement (rounded/dollar-
  based manual entries vs. the broker's exact fractional-share fills), which at first
  looked like a real discrepancy. Tracing one month in detail explained it: some
  statement trades are split into multiple same-day execution rows that a single manual
  entry combines, one real options-contract trade was never logged manually at all, and
  one likely duplicate manual entry was found -- none of it a sign of missing or wrong
  real-world activity, and all of it resolves cleanly by replacing the covered period
  with the audited statement, the same pattern already used for every prior quarter
  (the live table's seed portion has always stopped exactly where the last import left
  off, with manual entries picking up from there).
- **Decision**: ship the code and the new workbook now; leave prod's trades/dividends
  tables untouched as a deliberate, separate step, specifically because a bulk delete
  against the production database deserves its own care and its own explicit go-ahead,
  not because anything is broken by deferring it. A full prod backup was taken before
  shipping regardless. See "Deferred" below for the follow-up.

### Verification

`py_compile` and the full `pytest -q` (807 passing, 2 real-data counts in
`tests/test_reconciliation.py` re-verified against the larger history). Full-history
and holdings-continuity audits above. Real Dashboard/Reconciliation/Monitor Stocks
pages driven on dev before and after the dev-side trades/dividends fix.

### Prod catch-up (V4.18.1)

Done as a separate, explicit step, exactly as planned above: `scripts/
prod_q3_catchup.py`, run by the user directly (not Claude -- a bulk delete against the
production database is blocked by this environment's own safety controls, by design;
Claude verified and completed everything else around it).

- Refuses to run against anything but prod; takes its own fresh backup first; prints
  exactly which rows it will delete and keep and requires a typed `YES`; deletes only
  the manual trades/dividends dated on or before Sept 30 (October activity untouched);
  re-seeds from the workbook; verifies positions against the statement itself.
- **Found and fixed during testing**: the first version reused one database connection
  across the whole run, including across the confirmation prompt; the connection went
  stale partway through re-seeding dividends on a dry run against dev, leaving dev's
  dividends table briefly empty. Fixed by giving each step (backup, delete, each bulk
  insert, final read) its own fresh connection, then re-tested end to end until it ran
  clean with no errors before being handed over.
- **Run on prod**: completed successfully. Verified independently afterward (not just
  by trusting the script's own printed summary): trades 1,032 (1,022 re-seeded +
  the 10 real October trades, untouched), dividends 1,012 (1,005 + 7 October,
  untouched); every one of 58 symbols held as of Sept 30 matches the statement's
  Holdings sheet exactly; the real Reconciliation page shows nothing needing review
  and no gaps; Dashboard's Portfolio Value matches the statement total exactly; a
  table-by-table diff of a backup taken immediately before the run against one taken
  immediately after showed only `trades` and `dividends` changed -- all 12 other
  tables byte-for-byte identical.

## V4.19: Rich records trades/dividends from Dime! Activity screenshots

Branch `v4.19-rich-trade-entry`, cut from `main` after v4.18.1 was tagged.

### What this is

The user asked to record real buy/sell trades and dividends through the "Rich"
Telegram bot, not only through the web app's Record Trade / Record Dividend pages.
The real workflow, confirmed from actual screenshots of Dime!'s own **Activity**
list: not typing one trade at a time, but periodically uploading a photo of that
screen (which shows many trades/dividends at once, going back weeks or months) and
having Rich catch up whatever is missing, in one pass.

This is a deliberate, narrow reversal of `mcp_server/portfolio_mcp.py`'s own standing
rule against `save_trade`/`save_dividend`. `save_symbol_types` stays categorically
forbidden; `save_trade`/`save_dividend` become allowed only through two new,
confirm-gated tools.

Confirmed with the user up front: a write never happens on the first call (preview,
then an explicit confirm); both trades and dividends ship together; usage is batch
catch-up, not one screenshot per trade; one confirmation covers the whole batch, not
per-row; no confirmation-code/token round trip -- kept stateless like every other
tool in this file, with the real safeguard being that Rich always restates the full
batch before asking to confirm, and deployment verification checks Rich's actual
tool-call log, never just the reply's wording (the same lesson V4.16 already
documents).

What the real screenshots showed, and why the design isn't "type one trade in chat":
Dime!'s Activity list carries no fee/commission/VAT/order-ID data at all (just side,
symbol, quantity, executed price, timestamp); a dividend appears as **two adjacent
list entries** sharing one timestamp -- `Dividend <SYM>` (gross, positive) and
`Dividend Withholding Tax <SYM>` (negative) -- which Rich must pair into one record
before calling the tool; and the screenshots cover months of history that
substantially overlaps what's already recorded (from the original statement seed, or
prior manual entry), so a batch tool that blindly recorded everything visible would
create serious duplication.

### What was built

- **`core/reconciliation.py::pair_1to1`** -- promoted from `_pair_1to1` (pure rename,
  no behavior change). It was already a fully generic, duplicate-safe 1:1 pairing
  primitive (per-key-group rank folded into the merge key); this is its second
  caller group, matching to candidates read off a screenshot instead of an xlsx.
- **`core/trade_entry.py`** (new) -- `validate_trade_rows` (per-row validation
  mirroring Record Trade's own rules; this is also where a real gap in
  `db.py::insert_trade` gets closed -- that function does `side.lower()` with no
  check the result is actually `"buy"`/`"sell"`, so a typo there would have silently
  fallen into the sell branch; this is the first place that's ever actually checked
  it), `match_against_existing_trades` (de-dupes within the batch itself, then
  matches survivors against the live `trades` table via `pair_1to1`, same key
  `reconciliation.match_trades` already uses: Trade Date/Symbol/rounded signed
  Quantity/rounded Price), `apply_sequential_position_check` (flags a sell exceeding
  the position *at that point in the batch*, walking candidates in trade-date order
  and recomputing `calculations.compute_current_positions` incrementally so existing
  stock splits/ReOrg CA are accounted for correctly -- a batch's own buy can cover a
  later sell in the same batch), `preview_trade_batch`/`describe_trade_batch_preview`
  (never write), and `record_trade_batch` (re-runs the full preview against current
  state, never trusts anything carried from an earlier call, then writes only what's
  still new, best-effort per row).
- **`core/dividend_entry.py`** (new) -- same three-stage shape: `validate_dividend_rows`
  (entry_type enum, symbol required unless Interest, net = round(gross -
  withholding, 2)), `match_against_existing_dividends` (same `pair_1to1` reuse, key =
  Trade Date/Symbol/rounded Net Amt), `preview_dividend_batch`/
  `describe_dividend_batch_preview`/`record_dividend_batch`. No oversell concept.
- **Two new MCP tools** in `mcp_server/portfolio_mcp.py`: `record_trades_batch(trades,
  confirm=false)` and `record_dividends_batch(dividends, confirm=false)`. Both are
  thin wrappers -- `confirm=false` returns the preview text and writes nothing;
  `confirm=true` (same list) writes and reports exactly what was recorded, what was
  skipped as already-recorded, and any row that failed at write time. Neither raises
  to the caller, matching every other tool in the file.
- Docs: this section, `docs/ARCHITECTURE.md`'s write-boundary paragraph, and
  `mcp_server/README.md`'s tools table.

### Found during the first live test, and fixed the same day

Two issues surfaced testing on prod with real screenshots (both from a real user, not
a planted test case):

- **Rich read the wrong date off a Dime! Activity dividend row.** The screenshot shows
  a large, bold deposit date at the top of each entry and a smaller "record: DD Mon
  YYYY" sub-line underneath; Rich used the record date instead of the deposit date
  (the convention the user actually enters by hand). Not a server-side bug -- this is
  exactly the image-reading risk the "Known limits" section below already called out
  up front. The two affected rows were corrected by the user themselves through
  Record Dividend's existing delete-and-re-enter path (direct database edits against
  prod are blocked by this environment's own safety controls, by design, same as
  V4.18.1's bulk-delete precedent).
- **The web app didn't show what Rich had just recorded.** `cached_db.py`'s
  `cached_fetch_trades`/`cached_fetch_dividends` cache with no ttl, invalidated only by
  this app's OWN write paths calling `invalidate_trades()`/`invalidate_dividends()`
  after a save -- a write from Rich's MCP tools happens in a separate process on the
  VPS with no way to reach into a running Streamlit session and clear its cache, so a
  trade/dividend Rich recorded stayed invisible until the app happened to restart.
  Fixed by giving both a 5-minute ttl (`@st.cache_data(ttl=300)`), the same precedent
  `cached_db.py::reference_line_summary` already set for a value that can change
  outside an explicit invalidate call. In-app saves still show up immediately (the
  explicit invalidate still fires); an external write now surfaces within 5 minutes
  instead of only on a manual Reboot.

### Known limits (stated up front, not discovered later)

- Batch writes are best-effort per row, not one atomic transaction.
- Duplicate detection is exact-match (same tolerance already proven for
  official-statement reconciliation) -- a trade Rich reads with a slightly
  different date or quantity than what's already recorded (e.g. a timezone-shifted
  timestamp) would show as "new" rather than being recognized as a duplicate.
- The real risk in this feature is Rich's own image-reading accuracy, not the
  server-side logic -- there's no way to verify extraction correctness from the code
  side alone, which is why the first live test used a small, ground-truth-known
  screenshot rather than a large unfamiliar catch-up batch.

### Verification

`core/trade_entry.py`/`core/dividend_entry.py` each have a full test file (valid
batches, already-recorded rows skipped, a duplicate row within the same batch,
invalid side rejected rather than silently treated as a sell, non-positive
quantity/price rejected, multi-row oversell sequencing, `confirm=false` proven to
write nothing via a before/after row-count diff, `confirm=true` writing exactly the
new rows with the same field values `insert_trade`/`insert_dividend` would produce
for the same page-style input) -- full suite 839 passing. `core/reconciliation.py`'s
existing 45 tests pass unchanged after the rename. A real stdio-style run against
**dev** (never prod): a dev backup taken first, a mix of real already-recorded rows
(an actual PFFA sell and SCHD buy already in dev's seeded September history, and a
real UTF dividend) plus throwaway new rows confirmed the preview correctly separated
"already recorded" from "new" and wrote nothing on preview; `confirm=true` wrote
exactly the new/throwaway rows (including a correctly-flagged oversell), verified via
`db.fetch_trades()`/`fetch_dividends()`; throwaway rows cleaned up afterward, row
counts back to exactly their pre-test values.

## V4.20: Rich connects to Rebalance & Reallocate

Branch `v4.20-rich-rebalance`, cut from `main` after v4.19.1 was tagged.

### What this is

Following V4.19 (Rich records trades/dividends), the user asked whether Rich could
also connect to the Rebalance & Reallocate page (`app_pages/rebalance.py`). That page
lets the user split a $ amount across their Dividend-classified holdings (persisted
as a "plan": amount + per-symbol % Reinvest + Bought? ticks), with live projections
(New Cat Weight %, New Div Contrib %, New Expected Div/Mo) via
`core/rebalance.py::apply_allocation`. It records no real trade itself -- Bought? is
a reminder only; the actual purchase still goes through Record Trade /
`record_trades_batch`.

This gives Rich both kinds of access V4.19 established for trades/dividends: reading
the plan and its projected effect in chat, and editing it (amount, per-symbol %,
Bought? ticks) or resetting it -- reusing that precedent's shape (confirm-gated
writes, stateless re-validation, `core/` logic with no Streamlit import, MCP tools
that never raise).

### What was built

- **`core/rebalance_entry.py`** (new) -- `get_plan_with_holdings` (the current plan +
  Dividend-classified holdings, auto-starting a blank plan if none is active, same as
  opening the page for the first time; adds a placeholder `"Dividends Received"` =
  0.0 column so `apply_allocation` has every column it expects -- this surface
  reports Cat Weight/Div Contrib/Expected Div/Mo, not the xlsx-blended actual-P/L
  figures the web page shows), `describe_plan` (pure text formatter -- $ amount, %
  allocated/remaining, each symbol's % Reinvest/Invest $/Bought status, blended Div
  Contrib %/Expected Div/Mo current vs. after), `validate_rebalance_edits` (symbol
  must already be a current Dividend-classified holding, `pct` in [0, 100], `bought`
  a real bool -- a malformed item is reported back, never silently dropped),
  `preview_rebalance_edit`/`apply_rebalance_edit` (same preview-vs-confirm shape as
  `trade_entry.py`: preview builds an in-memory-only merged plan and never writes;
  apply re-fetches fresh state, re-validates, writes, and restarts a fresh blank plan
  if the edit ticks the last remaining row Bought -- mirroring the page's own
  auto-complete path), and `preview_rebalance_reset`/`apply_rebalance_reset` (same
  shape for the page's "Reset plan" button).
- **Three new MCP tools** in `mcp_server/portfolio_mcp.py`: `get_rebalance_plan()`
  (read-only), `update_rebalance_plan(amount, items, confirm=false)` and
  `reset_rebalance_plan(confirm=false)` (both confirm-gated, same two-call contract
  as `record_trades_batch`). None of the three records a real trade or dividend --
  only the plan itself, which is inert data (a reminder of what to buy).
- Docs: this section, `docs/ARCHITECTURE.md`'s write-boundary paragraph, and
  `mcp_server/README.md`'s tools table.

### Known limits (stated up front)

- `get_rebalance_plan`'s Expected Div/Mo and Div Contrib % match the web page
  exactly; anything derived from "Dividends Received" (Total P/L, Total P/L %) isn't
  surfaced here, since computing the real xlsx-blended figure would mean loading the
  offshore-statement workbook in a process that otherwise never touches it.
- `update_rebalance_plan`/`reset_rebalance_plan` touch only the plan tables
  (`rebalance_plans`/`rebalance_plan_items`) -- the same "Bought? is a reminder only"
  caveat the web page already states applies identically here.

### Verification

`core/rebalance_entry.py` has a full test file (21 tests: plan auto-start, `describe_plan`
rendering, edit validation rejecting an unknown symbol/out-of-range %/non-bool `bought`,
`preview_rebalance_edit` proven to write nothing with its `"after"` text reflecting the
hypothetical change, `apply_rebalance_edit` writing exactly the requested changes and
re-validating against fresh state rather than anything carried from an earlier call,
auto-starting a fresh plan when the last row is ticked Bought, and reset mirroring the
page's own button) -- full suite 860 passing. A real stdio-style run against **dev**
(never prod): `get_rebalance_plan` matched the real dev plan already active (CLOZ 30%,
AMZP 20% bought, $1,000 amount); `update_rebalance_plan` previewed a DVYE 5% edit with
nothing written, then `confirm=true` wrote exactly that change (verified via
`db.get_active_rebalance_plan()`), reverted afterward back to the plan's original state;
`reset_rebalance_plan`'s preview matched that same restored state, confirming nothing had
drifted.

## V4.21: Rich ticks "Bought?" from plain chat + daily automatic data refresh

Branch `v4.21-auto-refresh`, cut from `main` after v4.20 was tagged.

### What this is

Two follow-ups after V4.20: (1) the user wants to tell Rich something as simple as
"ICLO bought" (or the Thai equivalent -- "ซื้อแล้ว", any phrasing) and have it tick
that symbol's Bought? status on the Rebalance & Reallocate plan, with the same
confirm-before-write behavior everything else already has; (2) the user wants Monitor
Stocks' "Refresh now" button (both its stock-profile and fundamentals halves) to run
automatically once a day instead of requiring a manual click, at staggered times to
spread out the yfinance load.

### Part 1 -- no new code

`update_rebalance_plan` (V4.20) already accepts `items: [{"symbol": "ICLO", "bought":
true}]` and already enforces confirm-before-write via its own `confirm=false`/
`confirm=true` contract. This needed zero repo changes -- only a wording addition to
Rich's `SOUL.md` on the VPS, describing the *intent* to recognize (the user indicating,
in any phrasing or language, that they bought a plan symbol) rather than a fixed
phrase list, since Rich is an LLM and not a keyword matcher. Keeps the V4.20 rule
intact: ticking Bought? is still not the same as recording a real trade.

### Part 2 -- daily cron, reusing existing refresh logic

The caching gap found first: `_cached_read_stock_profile_from_db` is duplicated with
no ttl across `monitor_stocks.py`/`rebalance.py`/`record_trade.py`/
`target_allocation.py`, and `cached_db.py::fundamentals_summary` also had none -- the
exact same gap V4.19.1 fixed for trades/dividends. Fixed by giving all 5 a 5-minute
ttl, same precedent/magic number.

Two new standalone scripts in `mcp_server/` (not `scripts/`, since they need to run
unattended on the VPS in `mcp_server/.venv` using `mcp_server/.env`'s prod
credentials, the same pattern `portfolio_mcp.py` already established):
`refresh_market_profile.py` (mirrors `_refresh_stock_profile_live`'s exact
fetch-with-fallback logic for every currently-held symbol) and
`refresh_fundamentals.py` (mirrors `_refresh_fundamentals_live`). Neither duplicates
any logic -- both just call `core/market_data.py`/`core/calculations.py`/`core/db.py`
directly, same functions the button already calls. Scheduled via VPS cron, 12 hours
apart: stock profile at 11:00 AM Thailand time, fundamentals at 11:00 PM (fundamentals
barely change day to day, so timing isn't urgent for them -- staggering just spreads
out the yfinance load rather than bursting both at once). "Refresh now" is unchanged
and stays available as a manual override.

### Verification

Full suite 860/860 passing after the ttl change (no logic change, just a kwarg). Both
new scripts run against **dev** (never prod): `refresh_market_profile.py` refreshed
58/58 currently-held symbols with 0 stale/fallback, confirmed via `Fetched At`
advancing to the run's timestamp for exactly those 58 rows (the other rows, for
symbols no longer held, were correctly left untouched); `refresh_fundamentals.py` same
result, 58/58 refreshed, 13 untouched rows for no-longer-held symbols. Live-prod
verification (Rich ticking Bought? from a natural statement, and the first scheduled
cron runs actually surfacing in the web app) happens after deployment -- see the next
update to this section once the user has tried it.

## V4.22: Option trading tracker

Branch `v4.22-option-tracker`, cut from `main` after v4.21 was tagged.

### What this is

The user found 6 historical option trades hiding in the `trades` table
(OCC-style symbols like `ONDS260130P00012000`, from the original
broker-statement seed import) and wanted to start deliberately tracking option
trades going forward: record them (manual entry + screenshot upload), see win
ratio and realized P/L, and view them on their own page.

**Investigated first, before designing anything**: `core/calculations.py::
compute_current_positions`/`compute_realized_pl` assume a symbol's first trade
is always a buy establishing cost basis before a sell realizes against it. For
a short options strategy -- selling to open (e.g. a covered call or
cash-secured put, collecting premium up front) before buying to close -- this
breaks silently and WRONG: the opening sell books its entire proceeds as
instant 100% profit, the position vanishes from `compute_current_positions`
while open, the later buy-to-close opens a phantom long lot instead of closing
anything, and `apply_sequential_position_check` flags the opening sell as a
false-positive oversell. The user's 6 existing trades happen to all be
buy-first (long option purchases), so they compute correctly today by
accident -- but this must never be the path for a short options trade. Hence a
separate table and its own direction-agnostic P/L matching, not an extension
of the stock pipeline.

Confirmed with the user up front: the 6 historical trades stay exactly where
they are in `trades` (Dashboard's Realized P/L unchanged) AND get copied into
the new option table too; V1 is web-app only (no Rich/Telegram tool yet);
screenshot upload lives on the new page itself, not inside Record Trade's
Upload Slip tab; no changes needed to Allocation Type (option trades never
appear on that page's classification list, since they live in their own
table); every entry page's per-row delete convention applies here too,
restricted to manual/slip rows, never the migrated-seed ones; and Dashboard's
"Investment Gain/Loss" gains option P/L as a 5th term rather than leaving
Option Monitor fully siloed.

### What was built

- **`core/db.py`** -- new `option_trades` table (full schema in
  `docs/DATA_MODEL.md`) + `insert_option_trade`/`fetch_option_trades`/
  `delete_option_trade`, same shape as the `trades` equivalents.
- **`core/options.py`** (new) -- OCC-style symbol parsing/building
  (`parse_option_symbol`/`build_option_symbol`), verified against all 6 real
  historical symbols.
- **`core/option_pl.py`** (new) -- `validate_option_rows` (mirrors
  `trade_entry.validate_trade_rows`'s shape); `match_round_trips` -- a FIFO
  lot-matcher keyed on `position_effect` ('open'/'close') instead of `side`,
  the fix for the short-strategy bug above, with real **partial-fill**
  support: an open lot can be closed across several separate partial sells
  over time, each producing its own correctly-matched round trip with its own
  `contracts`/`pl`/`pl_pct` (`pl_pct` = P/L ÷ the premium that changed hands
  at open, computed the same way for a long or a short); an unmatched open lot
  past its expiration auto-resolves as expired-worthless (full premium lost
  for a long, kept for a short) -- the stated v1 simplification that
  American-style exercise/assignment isn't modeled (the user's own
  screenshots confirm Dime!'s contracts are "Auto-exercise/close if ITM" at
  expiration, which this app can't predict in advance). `compute_option_summary`
  (win rate/total realized P/L) and `resolved_events` (feeds Dashboard's KPI,
  below) build on the same matcher.
- **`core/option_slip_parser.py`** (new) -- mirrors `core/slip_parser.py`'s
  Claude-vision structure exactly, new schema/prompt for the Dime! "Order
  Information" screen layout (all 6 fee fields, confirmed against two real,
  uncropped screenshots -- the math checked out exactly both ways: buy 180.00
  + 0.55 + 0.04 + 0.03 + 0.02 = 180.64 Total Cost; sell 235.00 − 0.55 − 0.04 −
  0.03 − 0.02 − 0.00 − 0.01 = 234.35 Estimated Total Credit). Deliberately does
  NOT extract `position_effect` -- never shown on the slip, so the user always
  picks Open/Close themselves.
- **`app_pages/option_monitor.py`** (new page, registered under Overview next
  to Monitor Stocks) -- Record trade tab (manual entry + screenshot upload,
  sharing outer widgets the same way `record_trade.py` does so the Parse
  button's callback can pre-fill them); Open Positions tab (unclosed/expired
  contracts, "X of Y contracts" when partially closed, a Cost/Credit column
  separate from Est. P/L/% P/L which stay blank until a position actually
  resolves); Closed Trades tab (one row per matched round trip); a contract
  search filtering both tables to one specific contract at a time; a Duration
  control (preset pills + explicit From/To dates) placed inline above the
  KPIs, not in the sidebar, since this filter is page-local; per-row Delete
  (manual/slip rows only, migrated-seed rows show a locked "History" label
  instead).
- **Dashboard's "Investment Gain/Loss" gains an Options term** --
  `compute_investment_gain` takes a new optional `option_realized` parameter
  (defaults to 0, so every untouched caller keeps the exact same total as
  before); `app_pages/dashboard.py` and `mcp_server/portfolio_mcp.py::
  get_lifetime_pl` both pass `option_pl.resolved_events()`'s output, so the
  two can never quietly disagree about whether option P/L counts.
- **`scripts/migrate_option_trades_from_seed.py`** (new, one-off, idempotent)
  -- copies the 6 historical option trades from `trades` into `option_trades`
  without touching `trades` itself.

### Found during the first live test, and fixed the same day

Saving a manually-entered option trade through the real page crashed with
`ValueError: Unsupported parameter type <Timestamp>` -- the exact same class
of bug V4.19's `record_trade_batch`/`record_dividend_batch` hit before: the DB
driver can't bind a `pd.Timestamp` directly as a SQL parameter.
`validate_option_rows` correctly returns `trade_date`/`expiration_date` as
`pd.Timestamp` (useful for other callers, e.g. tests), but
`app_pages/option_monitor.py`'s save handler wasn't converting them to plain
`YYYY-MM-DD` strings before calling `db.insert_option_trade` -- fixed at that
exact point, same as the V4.19 precedent, and verified against a real
throwaway insert/delete round trip on dev before confirming the page itself.

### Verification

Full suite 904/904 passing (860 going in, +44 new: `core/options.py`,
`core/option_pl.py` including the partial-fill/short-strategy/source-tracking
cases, `core/option_slip_parser.py`, `compute_investment_gain`'s new term).
`core/option_slip_parser.py` confirmed against the user's own two real,
uncropped MNST screenshots (buy and sell) via the real Claude API (after an
expired local `ANTHROPIC_API_KEY` was replaced) -- every field matched
exactly, and the computed net `amount` matched the real screen's own Total
Cost ($180.64) / Estimated Total Credit ($234.35) precisely on both. Migration
run against **dev** first (6 symbols, 12 rows, P/L matching the known
historical figures exactly -- e.g. ONDS +$27.00/+34.2%, GDX
−$395.00/−91.9%; `trades` confirmed unchanged; idempotent re-run confirmed
safe), then against **prod** the same way (same 6 symbols/12 rows/-$716.00
total, `trades` confirmed unchanged at 1,049 rows, backed up first via
`scripts/backup_turso.py`). Rich's `get_lifetime_pl` confirmed against both
dev and prod to include the new Options term in its reply. The page itself
was exercised live by the user on the dev app -- manual entry, Open/Closed
tables, the Duration/search filters, and the win-rate KPI label -- surfacing
and fixing the Timestamp bug above along the way. Deployed: merged, tagged
`v4.22`, pushed; VPS pulled and gateway restarted, `get_lifetime_pl` confirmed
live on prod with the Options term.

### Known limits (stated up front)

- American-style exercise/assignment is not modeled -- see "What this is"
  above; an ITM contract Dime! auto-exercises/closes needs its resulting event
  logged by the user (a real stock trade on Record Trade, or a correcting
  option entry here), not something this app predicts.
- No Rich/Telegram entry path yet (confirmed scope decision) -- can mirror
  `record_trades_batch`'s confirm-gated shape as a fast-follow.
- Screenshot parsing depends on the same Claude-vision slip-parser approach
  already used for stock trades -- same failure mode and mitigation (human
  review before Save).

## V4.23: Option trading via Rich + Dashboard UI tweaks

Branch `v4.23-rich-options-ui`, cut from `main` after v4.22 was tagged.

### What this is

V4.22 shipped Option Monitor web-app-only, with Rich/Telegram support
explicitly deferred as a fast-follow. This release builds that fast-follow,
plus a handful of small UI polish items noticed while using the app
day-to-day: recording an option trade via Rich (screenshot or plain chat,
same as stock trades already work), asking Rich for the overall
option-trading status or one specific contract's status, the "Since Last
Statement" tables defaulting to newest-first, renaming "Monitor Stocks" to
"Stock Monitor", and restyling + relocating Dashboard's Duration filter to
match Option Monitor's own look.

**Investigated first, before designing anything**: Rich never receives raw
image bytes at the MCP layer -- `core/slip_parser.py`/`core/
option_slip_parser.py`'s Claude-vision parsing is called only from the
Streamlit pages. Rich's own model already looks at the Telegram photo and
must extract structured fields itself before calling any MCP tool -- this is
already how stock trades work (`record_trades_batch` takes `list[dict]`,
never an image), so the new option tool follows the exact same contract.
There was no `core/option_entry.py` yet -- `core/option_pl.py::
validate_option_rows` already existed (field-level validation), but the
confirm-gated preview/dup-detection/record layer `core/trade_entry.py`
provides for stocks had no option equivalent.

### What was built

- **`core/option_pl.py::compute_option_summary`** gains `total_pl_pct` -- the
  portfolio-wide version of each round trip's own `pl_pct`: total realized
  P/L ÷ total premium opened across every resolved trip (not a plain average
  of each trip's own `pl_pct`, which would weight a 1-contract trip the same
  as a 100-contract one).
- **`core/option_entry.py`** (new) -- mirrors `core/trade_entry.py`'s shape:
  `match_against_existing_option_trades` (dup-detection keyed on trade_date/
  symbol/side/position_effect/contracts/price -- `position_effect` plays the
  role trade_entry.py's signed quantity plays for stocks, telling an open and
  a close for the same symbol/date/price apart), `apply_overclose_check`
  (this module's equivalent of the stock-side oversell check -- walks
  candidates in trade-date order against a running book built from existing
  DB rows plus what's been accepted so far in the same batch, reusing
  `option_pl.match_round_trips`'s own built-in overclose detection rather
  than a hand-rolled tally), `preview_option_batch`/
  `describe_option_batch_preview`/`record_option_batch`.
- **3 new MCP tools in `mcp_server/portfolio_mcp.py`**:
  - `record_option_trades_batch(trades, confirm)` -- same two-call
    confirm=False (preview, writes nothing) / confirm=True (writes) pattern
    as `record_trades_batch`.
  - `get_option_portfolio_status()` -- options-only win rate, total realized
    $ and % P/L, and every open position sorted by nearest expiration date.
    Deliberately NOT blended with stock/dividend P/L (that's what
    `get_lifetime_pl` already does via its Options term).
  - `get_option_status(underlying, strike=None, option_type=None,
    expiration_date=None)` -- status of one or more specific contracts
    (open/closed/expired, $ and % P/L), narrowed by whichever optional fields
    Rich's own model can fill in from the conversation -- same
    structured-arguments convention as the existing
    `get_company_fundamentals(symbol)` tool, not a free-text query string.
    Lists every matching contract rather than guessing one when under-specified.
- **`app_pages/dashboard.py`** -- `live_trades`/`live_dividends` (the "Since
  Last Statement" tables) now `.sort_values("Trade Date", ascending=False)`,
  newest first; Duration filter moved from the sidebar into the main content
  area, directly under the page title, and restyled from a dropdown + range
  date picker to a segmented-control pill row + separate From/To fields,
  matching Option Monitor's own control -- same `PRESET_MONTHS_BACK` dict,
  same clamp-to-available-data / snap-to-month-boundary logic, same `start`/
  `end` outputs as before, purely a different widget presentation and
  location (confirmed via an interactive mockup before building).
- **Nav rename** -- `dashboard_app.py`'s `st.Page(..., title=...)` and
  `app_pages/monitor_stocks.py`'s own `st.title(...)` both changed from
  "Monitor Stocks" to "Stock Monitor".

### Verification

Full suite 917/917 passing (904 going in, +13 new: `core/option_pl.py`'s
`total_pl_pct` aggregate, `core/option_entry.py`'s dup-detection/overclose/
preview/record cases). All 3 new MCP tools manually verified against **dev**
Turso (pre-setting `TURSO_*` env vars before importing `portfolio_mcp` so its
own `load_dotenv(mcp_server/.env)`, which points at prod, doesn't override
them): `get_option_portfolio_status` and `get_option_status` read back the 6
migrated historical trades correctly (win rate 33.3%, total P/L -$716.00/
-31.9%, matching V4.22's own verified figures); `record_option_trades_batch`
previewed cleanly with confirm=False (wrote nothing), then a real confirm=True
write/read-back/delete round trip against dev confirmed the actual DB path
works end to end, not just the sqlite-backed unit tests. Dashboard's sort fix,
nav rename, and Duration restyle/relocation are UI-only changes with no
browser automation available in this environment -- left for the user's own
click-through on the dev app before merging.

### Known limits

- Rich still can't see the screenshot itself through any tool call -- its own
  model does the extraction (same as stocks today). If Rich's vision misreads
  a field, the `confirm=False` preview is the only safety net before it's saved.
- `get_option_status` with only `underlying` given and several contracts on
  file for that ticker returns all of them -- Rich's model is expected to
  narrow further (ask the user, or pass more arguments) rather than this tool
  guessing one.

## V4.24: Quarterly view for Company Fundamentals

Branch `v4.24-quarterly-fundamentals`, cut from `main` after v4.23.1 was tagged.

### What this is

Company Fundamentals only ever showed ANNUAL financial statements. The user
wanted a quarterly view added alongside it, with the view picker as a
segmented-control pill row (matching Option Monitor's own style) between the
Allocation Type radios and the Symbol pickers -- confirmed via an interactive
mockup before any code was written.

**Researched before designing anything:** `core/calculations.py`'s
`latest_statement_value`/`statement_series`/`compute_key_ratios` are already
period-agnostic -- they just read a generic `{row_label: {date: value}}` dict,
so Key ratios, the Overview chart, and both statement tabs' Trend sparklines
needed ZERO changes to work with quarterly data. The KPI row's "YoY" delta and
its year-only sparkline x-axis label DID need adjusting (confirmed via the
mockup, which demonstrated both a QoQ option and a true "same quarter last
year" option side by side -- the user chose to keep both as a live toggle, not
pick one permanently).

**The one real finding that changed the design:** `core/health.py` cannot
safely take raw quarterly statements. Its hard loss/burn flags read only the
single latest period, so a normal seasonal or one-off-charge quarter would
trigger the same flag a genuine annual loss would; `debt_to_cash_flow` divides
a balance-sheet stock (Total Debt) by a flow (Operating Cash Flow) and would
read ~4x too high fed one quarter's OCF instead of a year's; the growth/
consistency measures explicitly assume one period = one year. Fix: reconstruct
a trailing-twelve-month (TTM) income + cash flow statement by summing the last
4 quarters, paired with the latest single quarter's balance sheet (already a
point-in-time snapshot -- and fresher than today's annual-only Health, which
uses the last fiscal year-end balance sheet). Fed into `assess_health()`
completely UNCHANGED -- confirmed against real MSFT data: TTM revenue ($346B,
ending Sep 2026) correctly came in higher than the latest annual figure ($332B,
ending Jun 2026, an older period), and the TTM Health verdict ("Healthy")
matched the annual one on Profit & cash flow and Debt & risk, with Growth
correctly reporting "no measures available" (needs multiple TTM points, rarely
available with yfinance's typical ~4-5 trailing quarters).

### What was built

- **`core/market_data.py::fetch_fundamentals`** -- also fetches
  `ticker.quarterly_income_stmt`/`quarterly_balance_sheet`/`quarterly_cashflow`
  via the existing `_statement_to_dict` helper, as 3 new row keys ("Quarterly
  Income Statement" etc.). Confirmed empirically: quarterly statements use the
  EXACT SAME row labels as annual ones (e.g. "Total Revenue", "Net Income"),
  so every shared calculation function just works.
- **`core/db.py`** -- `fundamentals_cache` gains 3 nullable quarterly JSON
  columns, migrated the same way V4.12's profile-fields migration did;
  `save_fundamentals_cache`/`fetch_fundamentals_cache` round-trip them.
- **`core/calculations.py`** -- `trailing_twelve_month_statement()` (new, the
  TTM reconstruction above -- a label missing a value for one of the 4
  quarters contributes 0 rather than blanking the whole label, and a NaN
  bug caught during development: `value or 0` treats a real `float('nan')` as
  truthy and lets it poison the sum, fixed with an explicit `pd.isna` check);
  `yoy_pct()` gains an optional `lookback` parameter (default `1`, every
  existing caller unaffected) so quarterly view can compare 4 periods back for
  a true year-over-year figure instead of quarter-over-quarter.
- **`core/health.py`** -- `describe_health()` gains an optional `period_label`
  keyword (default preserves today's exact "stored annual statements" wording)
  so a TTM caller can honestly describe what it actually read. No threshold or
  flag logic touched.
- **`app_pages/company_fundamentals.py`** -- the View (Annual/Quarterly) pill
  row and, only in Quarterly view, a second "Change shown as" (YoY/QoQ) pill
  controlling the KPI row's delta; one switch point feeds the selected pair of
  statement dicts to everything below. Summary of Health reconstructs TTM
  figures in quarterly view, showing "Not enough quarterly history yet" when
  fewer than 4 quarters are on file rather than guessing.
- **Rich**: `get_company_fundamentals` gains an optional `period="annual"|
  "quarterly"` parameter, threaded into `core/fundamentals_summary.py::
  summarize_fundamentals`'s same statement-selection and TTM-reconstruction
  logic -- verified end to end against dev with a real `refresh=true` call.
  `get_holdings_health`/Monitor Stocks' Health column stay annual-only
  (confirmed scope decision -- both are bulk, all-holdings views, not where
  the quarterly request originated).
- **Found and fixed during verification**: `calculations.
  apply_fundamentals_fallback()`'s hardcoded `fallback_cols` list didn't
  include the 3 new quarterly fields -- a failed live fetch would have
  silently replaced real cached quarterly data with the failed attempt's own
  blank `{}` (every other yfinance-derived field already fell back correctly
  from cache; these were simply missed when the function was written before
  quarterly data existed). Fixed with a regression test before it ever shipped.

### Verification

Full suite 935/935 passing (904 going into V4.23, +13 V4.23, +1 V4.23.1-class
hotfix logic, +~17 new for V4.24: `trailing_twelve_month_statement`, `yoy_pct`'s
`lookback`, `describe_health`'s `period_label`, the quarterly fetch/cache
round-trip and migration, `summarize_fundamentals`'s quarterly branch, and the
`apply_fundamentals_fallback` regression). Verified against REAL `yfinance`
data for MSFT (not just mocks) before asking for a UI click-through: quarterly
and annual statements share identical row labels; TTM reconstruction produced
a more current revenue figure than the annual statement; quarterly Key ratios'
Return on Equity read smaller than the annual one (7.8% vs 30.2%) exactly as
the new caption warns, since it's one quarter's raw Net Income over the same
full-year-sized equity base. Rich's `get_company_fundamentals` verified against
**dev** Turso with `period="annual"`, `period="quarterly"` (after a live
`refresh=true` populated the quarterly columns for the first time -- the
migration adds the columns as NULL, it doesn't backfill old rows, same as
V4.12's own finding), and an invalid `period` value returning a clean error
instead of a crash.

### Known limits (stated up front)

- yfinance typically provides only ~4-5 trailing quarters. TTM needs exactly
  4, so there's little margin -- a symbol with fewer than 4 quarters on file
  shows "not enough quarterly history yet," not a guess.
- Health's growth/consistency trend measures need MULTIPLE TTM points to say
  anything (each TTM point consumes 4 quarters); with ~4-5 quarters typically
  available, there's rarely more than one independent TTM window, so those
  specific measures will often show "not enough data" in quarterly/TTM mode
  even when the TTM reconstruction itself works fine for every other measure
  -- confirmed real against MSFT above, not a hypothetical edge case.
- Monitor Stocks' Health column and `get_holdings_health` stay annual-only --
  confirmed scope decision, not an oversight.
- A symbol already cached before this release shows no quarterly data until
  its next live refresh (manual "Refresh now", Rich's `refresh=true`, or the
  existing daily `mcp_server/refresh_fundamentals.py` cron, which needed zero
  code changes to start also fetching/saving quarterly data for free).

## V4.26: Rich lists currently-held Dividend/Growth holdings

Branch `v4.26-rich-holdings-by-category`, cut from `main` after v4.25 was
tagged.

### What this is

The user asked Rich "what's in my Dividend portfolio right now" over
Telegram, and got back a 44-symbol list with several stocks the user had
already fully sold -- Rich only caught one of them (ORCL) by name, from its
own conversation memory, not from an actual check. Investigation found no
MCP tool gives Rich a live, category-grouped holdings list at all: the
closest, `get_rebalance_plan`, is scoped to the Rebalance & Reallocate page's
own $ amount / % Reinvest / Bought fields, not a plain symbol list. Rich had
been answering this kind of question from memory/general knowledge, which
drifts out of sync with reality as positions get sold.

### What was built

- **`mcp_server/portfolio_mcp.py::get_holdings_by_category(category=None)`**
  -- new read-only tool. Merges `calculations.compute_current_positions(db.
  fetch_trades())` (live positions only) with `db.fetch_symbol_types()`
  (Dividend/Growth/Others, already "Others"-defaulted for any unclassified
  symbol), so a fully-sold symbol can never appear regardless of what it's
  still tagged as. `category="Dividend"` or `"Growth"` (case-insensitive)
  filters to one group; omitted, returns all three.

### Verification

936/936 existing tests still passing (no `core/` logic changed -- this is a
thin merge of two already-tested functions, same shape as every other
read-only MCP tool in this file). Verified directly against an in-memory
SQLite fixture (matching `tests/test_db.py`'s own `conn` fixture pattern):
a symbol bought and fully sold is confirmed absent from every grouping, a
currently-held unclassified symbol correctly falls back to Others, category
normalization (`"dividend"` -> `"Dividend"`) and an invalid category both
behave correctly.

## V4.25: Regenerate All on Auto Trendline

Branch `v4.25-regenerate-all-trendlines`, cut from `main` after v4.24.1 was
tagged.

### What this is

Auto Trendline's "Regenerate" button only ever worked on whichever one symbol
was currently open. The user asked for a single button that regenerates
every held symbol's Reference Lines in one pass -- discussed first, no code
written until the risk and blast radius were talked through: the real
yfinance rate-limit incident class (V4.5's Yahoo outage on Streamlit
Community Cloud's shared IP) and the fact that a bulk regenerate discards
every symbol's manual drags/deletes/adds at once, with no bulk undo. A
Design-canvas mockup (idle button with count -> confirm modal -> paced
progress -> done banner naming any rate-limited symbols) was approved before
any implementation began.

### What was built

- **`app_pages/symbol_analysis.py`** -- a new standalone
  `_regenerate_reference_lines_for_symbol(symbol)` helper (the existing
  per-symbol `_regenerate_reference_lines()` is a closure nested inside the
  page's `@st.fragment`, bound to whichever symbol is currently open, so it
  can't be called for other symbols). The helper repeats what the fragment
  already does for the open symbol -- `market_data.fetch_price_history`,
  `calculations.resample_ohlc`/`compute_reference_lines` over a fixed YTD/Day
  basis (there's no per-symbol UI in a batch context) -- and writes straight
  through `db.save_reference_lines`, skipping the single-symbol session-state
  round trip entirely. A failed fetch (e.g. rate-limited) returns `False` and
  that symbol's previously saved lines are left alone, not cleared.
- A small state machine (`regen_all_phase`: idle/confirm/running/done) placed
  in Zone 1, above the existing category filter, since it operates on every
  held symbol (`positions["Symbol"]`, already computed once at the top of the
  page) regardless of which category is selected. Confirm step uses
  `st.dialog`; the running step loops synchronously with `st.progress` and a
  status caption, `time.sleep(1)` between symbols for the ~1/sec pacing.
- Calls `cached_db.invalidate_reference_line_summary()` once after the whole
  batch finishes, the same real fix V4.5.2 already established for the
  single-symbol save path (without it, Monitor Stocks' Reference Lines tab
  can show stale Passed R/S cells for up to 5 minutes after a regenerate).

Nothing else on the page changed -- the per-symbol closure, the fragment, the
category filter, and the single-symbol Regenerate button are untouched.

### Verification

936/936 existing tests still passing (no new tests -- this is a UI-only
addition with no new `core/` logic, same precedent as v4.23's UI tweaks,
which also had no browser-automation tool available to drive a multi-step
Streamlit interaction). Verified live on dev by the user: confirm modal
shows the right symbol count, Cancel leaves everything unchanged, a real run
pages through the full portfolio with the progress bar advancing roughly
once a second, and the done banner's count matched.

## V5.0: Tax Management & Monitoring

**Status: shipped** (branch `v5.0-tax-management`, merged into `main`, tagged `v5.0`).

Thai foreign-stock tax support per `docs/Foreign_Stock_Tax_Master_Handbook_2026.docx`:
income arising from 1 Jan 2024 (2567) is taxable in the year it is brought into
Thailand; principal is untaxed but must be proven; gains are per transaction with
no loss offset; dividend WHT is a DTA credit.

- **Scope:** V5.0 = Source Ledger (money lots with origin + remaining balance),
  Money Out (remittances / Dime Nern card spend, allocated to lots, never
  double-counted), Tax Dashboard. V5.1 = Tax Year workspace (checklist, estimate,
  pre-transfer simulation, ภ.ง.ด.90 export, missing-document tracker).
- **Remittance rule (interim, user-chosen):** money counts as brought into
  Thailand when it leaves Alpaca to the FCD or Save account. Nern THB spend
  (debited from Save) is not a new tax event; Dime! USD card spend while in
  Thailand goes to "needs review". Revisit if the Revenue Department answers
  differently.
- **Evidence:** every record stores a Dropbox path under `Dime (Tax)/`.
- Thai-stock and mutual-fund records are excluded.
- Step plan (B1–B15 back end, Tax pages front end, 11 steps with checkpoints)
  agreed with the user on 2026-12-13.

### Implementation

- **New tables** (`core/db.py`, created by `init_db()`): `cash_movements`
  (Alpaca deposits/withdrawals from the xlsx "Deposits & Withdrawals" sheet),
  `bank_movements` (KKP Save/FCD statement lines), `fx_rates` (USD/THB per day),
  `review_resolutions`, `money_out` + `money_out_allocations`,
  `card_transactions`. `dividends` gained `gross_amount` / `withholding_tax`.
- **Pure modules:** `core/bank_statement.py` (two KKP PDF formats, opening + in
  − out = closing check), `core/principal_match.py` (Save → FCD → Alpaca:
  exact USD ±2 days, then implied FX 29–39, greedy 1:1), `core/fx_rates.py`
  (Frankfurter's BOT dataset — interim, keyless; the official BOT gateway
  needs a registered key), `core/tax_ledger.py` (source lots: principal,
  per-sell FIFO gain/loss, dividends, interest, options), `core/money_out.py`
  (suggest + validate allocations, never double-cut, never uses unproven
  principal), `core/card_spend.py`, `core/tax_view.py` (page read models,
  Dropbox web links).
- **Pages** (sidebar section "Tax"): Tax Dashboard, Money Out, Source Ledger
  (lot trace + "needs review" tab).
- **Scripts:** `import_cash_movements.py`, `import_bank_statements.py`,
  `fetch_fx_rates.py`, `backfill_dividend_gross.py`, `unlock_pdfs.py`,
  `sync_prod_to_dev.py` (dev-only copy of prod data).
- Option rows the seed import left in `trades` are dropped for tax
  (`stock_trades_for_tax`); stock trades are priced from cash, not the
  per-share price column.

### Verification

- 999 unit tests + 5 Playwright e2e tests (`pytest e2e`, login-free dev
  harness `e2e/tax_harness.py`).
- Lot total = cash + open cost, exact at Dec 2024 and Jan 2026.
- Real data on dev: 368 bank lines from 19 PDFs (all balanced), FCD → Alpaca
  201/201 linked; 117 items left for review, mostly missing statements.

### Known gaps / next

- 80 Oct–Dec 2026 dividends have no gross/WHT until those statements are in
  the xlsx; same for later Alpaca deposits.
- Filed-year locking, Tax Year workspace → V5.1.
- The $415.79 WHT refund should reduce the DTA credit.
- Dashboard probably double-counts ~6 option trades (in both `trades` and
  `option_trades`) — pre-existing, not fixed here.

## V5.1: Tax Year workspace

**Status: shipped** (branch `v5.1-tax-year`, merged into `main`, tagged `v5.1`).

One page per tax year that turns V5.0's money-out allocations into a ภ.ง.ด.90
filing pack (features F7–F12 from the V5 plan), built to the mockup
`TaxYear.dc.html` the user approved.

- **Decisions taken while building (tell the user if questioned):** a US WHT
  refund ("Income Reallocation") is not income; it reduces the DTA credit of
  the previous year's dividends pro rata. Option gains and credits map to
  40(8), marked "to confirm". The PDF document list became an Excel sheet.
  Statute of limitations = filed date + 5 years; deadline = 31 Mar of the
  following year.
- Once a year is marked filed, Money Out refuses to change allocations in it.

### Implementation

- **New tables** (`core/db.py`, created by `init_db()`): `tax_years` (top
  rate, filed date), `tax_year_exclusions` (lots the user unticks),
  `tax_checklist` (document status + Dropbox path overrides), `doc_requests`
  (missing-document tracker).
- **Pure module** `core/tax_year.py`: per-year items with BOT rate and
  dividend gross-up, year summary, tax estimate per bracket with the DTA
  credit capped, pre-transfer simulation (principal-first vs profit-first),
  checklist builder, alerts, ภ.ง.ด.90 lines, Excel export (5 sheets).
- **Page** `app_pages/tax_year.py` ("Tax Year", 6 tabs): pick items (tick to
  include, select/deselect all, live selected total, one save), document
  checklist, estimate, simulation, export + mark filed, missing documents.
  The selection table is an `st.fragment` so a tick reruns only the table.
- `cached_db.cached_tax_year_state()` has `ttl=60`: a second process (e2e
  run) changing the DB must not leave the app showing stale "filed" state.
- Status colours on the Tax pages became solid hues (readable on dark theme).

### Verification

- 1013 unit tests + 6 Playwright e2e tests.
- On dev with real data: partial-transfer simulation, a full filing
  walkthrough for 2568 (checklist, estimate, Excel, mark filed locks Money
  Out, unfile), select-all/batch-save timing (~3 s per save, no reload per
  tick).

## V5.2: Setup menu + baht beside dollars

**Status: shipped** (branch `v5.2-setup`, merged into `main`, tagged `v5.2`).

- **Setup > Initial** (new menu group "Setup", page "Initial", url `initial`): one page
  with four boxes -- Security (change password, Face ID / Touch ID with the list of
  registered devices), USD -> THB rate, Display (language, disabled until V5.3), System
  (version, Dev/Prod, Backup DB). The password / Face ID expanders and the rate and
  Backup DB controls were removed from the sidebar.
- **Two rates, kept apart:** the Dashboard's "today" display rate (live yfinance quote or
  a fixed rate the user types, saved in the new `app_settings` table) and the Tax pages'
  BOT daily rates (`fx_rates`; a button downloads the days after the latest stored one).
- **Baht in brackets** (`$1,234.56 (฿41,383)`) on Dashboard, Stock Monitor, Option
  Monitor, Rebalance, Target Allocation, Record Trade, Record Dividend; tables get a
  "(฿)" twin column next to each main $ column. Shared in
  `app_pages/components/thb_ui.py`. `st.metric` cuts long values to "...", so money
  cards are small HTML blocks that wrap. Left out on purpose: Tax pages (BOT rate of the
  transaction's own date), Company Fundamentals, Auto Trendline, Allocation Type,
  Reconciliation (counts only).
- **Code moved, not changed:** `app_pages/components/auth_ui.py` holds the login-gate
  helpers and the password / Face ID forms that lived in `dashboard_app.py`.
- New pure module `core/thb.py` (rate resolution + formatting); `fx_rates.download_frankfurter`
  is shared by the script and the Setup button.

### Verification

- 1,025 tests (1019 unit incl. `tests/test_thb.py` + 6 e2e); every changed page opened
  in the harness with no exceptions; fixed-rate save changes the Dashboard at once.
- Not tested: registering a Face ID device from the new page (needs the real prod
  address and hardware).

### Next

- V5.3: Thai/English switch (default English; Thai shows B.E. years; menu names and
  table headers stay English).

## V5.3: Thai / English switch

**Status: shipped** (branch `v5.3-language`, merged into `main`, tagged `v5.3`).

- **Setup > Initial > Display**: pick English (default) or Thai; saved in `app_settings`
  (key `language`), no new table. All 16 pages are translated: sentences, buttons,
  captions, help, errors, chart titles. Thai shows years as B.E. (ม.ค. 2566); English
  as A.D.
- **Stays English on purpose:** menu names, tab names, table headers, metric labels,
  finance words (Dividend, Rebalance, P/L ...). Date pickers and Excel exports keep
  A.D. / Thai headers.
- **How it works:** `core/i18n.py` (pure) + `core/i18n_th.py` (English -> Thai) +
  `core/i18n_en.py` (Thai -> English, for the Tax pages written in Thai first).
  `app_pages/components/i18n_ui.py` gives `t()`, `te()`, `tt()` and two `st` stand-ins
  (`est` for English-source pages, `tst` for Tax pages) so f-string sentences are
  matched by `{placeholder}` templates without rewriting every call.
- **Not translated:** the Money Out allocation error messages (`core/money_out.py`),
  stay English in both languages.

### Verification

- 1,775 tests (placeholder parity enforced for every translation); all 16 pages opened
  in the harness in both languages with no exceptions; no Thai left on English pages
  except the language name and the ภ.ง.ด.90 form name.

## Deferred / future

- **A "view" link from Monitor Stocks straight into Company
  Fundamentals** (the way Auto Trendline is reachable via a query
  param) -- natural follow-up, not built in V4.10 to keep its first
  version scoped to what was actually designed in the mockup.
- **Quarterly statements / a period toggle on Company Fundamentals** --
  annual-only in V4.10, matching the mockup.
- **Restore from a backup** -- see V2.3's "Considered and explicitly
  deferred" note above.
- Specific-lot *selection* on sell (FIFO-only today). (Live market-price
  feed for mark-to-market -- the other half of this deferred item -- is
  now done, see V2.2 above; it's scoped to Monitor Stocks only, not yet
  wired into Dashboard's own Portfolio Value/Unrealized P/L KPIs, which
  still stay pinned to the last official statement by design.)
- **Unified Portfolio Category** -- see V2.2's "Considered and explicitly
  deferred" note above.
- **Record Dividend's Recent list is capped at `.head(20)`** -- an old
  flagged row from Reconciliation's "Needs review" section might not be
  reachable to delete there. Noted during V2 Step 6 testing, not fixed.
- **Seed rows (`source='seed'`) have no delete path** -- both Record
  Trade's and Record Dividend's Recent lists only show `source='manual'`
  rows, by design (protects seeded historical data from accidental
  deletion) -- but this means a wrong seed row can't currently be corrected
  through either page's UI. Noted during V2 testing, not fixed.
