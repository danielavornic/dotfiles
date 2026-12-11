---
name: actual-import
description: Import bank statements (MAIB, BT, Victoriabank, Revolut) into Actual Budget on the Pi.
disable-model-invocation: true
---

# Actual import

Statements in, reconciled Actual accounts out. Scripts in `scripts/` do the mechanics; you drive the judgement calls with the user. Account mapping, base currency, and Keychain entry live in `config.json`.

Work dir: a fresh folder in the session scratchpad (statements are personal finance data; keep them out of the repo and delete the work dir at the end). Every script takes it as first argument.

## Steps

1. **Preflight.** Confirm the statement files in `statements_dir` follow the naming below and cover the period since the last import (see memory `actual-budget-import`). Check auth with `actual accounts list` run from `~` (the CLI config `~/.actualrc.json` is found only under `~`). On `invalid-password`/auth errors, have the user refresh the session token in a real terminal (Herdr), never via `!`: `security add-generic-password -U -a "$USER" -s actual-budget-token -w`. Stop after one failed login: the server rate-limits.
2. **Backup.** `ssh rp@100.107.195.89 'tar czf ~/actual-backup-$(date +%F-%H%M).tgz -C /srv/appdata actual'`. Done when the file exists.
3. **Parse.** `python3 scripts/parse.py <work>`. Done when every line reads `OK` (or `count only` for Revolut) and none says `NO ACCOUNT MAPPING`. A `MISMATCH` means the parser misread the layout: fix the parser, never import a mismatched file.
4. **Convert.** `python3 scripts/convert.py <work>`.
5. **Dedupe.** `python3 scripts/dedupe.py <work>`. Resolve every line of `<work>/review.txt` with the user:
   - `NEW, OVERLAPS MANUAL PERIOD` rows usually duplicate entries the user made by hand (they combine same-day Metrorex taps, enter estimates). Drop them from `<work>/new/<key>.json` when they are covered.
   - `IN ACTUAL ONLY` rows: schedule-posted estimates (fix the schedule entry's amount/account to the real charge and drop the real row from `new/`), `FX spread` rows (expected), or real gaps to ask about.
6. **Import.** `python3 scripts/import.py <work>` (dry run). Show the user the counts and `<work>/preview.tsv`. Run with `--apply` only after the user says go. Done when `added` equals the rows in `new/` and errors are empty.
7. **Categorize.** List uncategorized, non-transfer rows in the imported period. Propose a category per payee from the user's existing categories; ask about unclear ones (people, generic POS). Apply with `actual transactions update <id> --data '{"category": "<id>"}'`. For recurring merchants add two rules: pre-stage `imported_payee contains <keyword>` → set payee, and `payee is` → set category (only if the payee has no category rule yet).
8. **Link transfers.** Find own-account pairs (A2A/P2P between own cards, exchanges, savings moves, "Transfer to myself"): opposite sign, close dates, base amounts equal or within an exchange spread. Write `<work>/pairs.json`, run `python3 scripts/link.py <work> <start> <end>` (dry run), then `--apply`. Investment deposits with no statement on the other side are one-sided (`recv_account`, category `Investment`).
9. **Reconcile.** For each base-currency account, Actual balance must equal the statement closing balance (MAIB: `Sold final` minus pending rows imported uncleared). Explain every difference: one-sided fees, missing counterpart transfers, or drift that predates the import (that one is the user's reconciliation call). Foreign-currency accounts match only approximately. MAIB PDFs can omit refunds/reversed holds from both the lines and the summary (the parser check still passes): if the user's app balance differs, walk the `sold după tranzacție` column for jumps and ask what each gap was.
10. **Close.** Delete the work dir. Update memory `actual-budget-import` with the new last-import date and anything learned.

## Conventions

- **Dates**: transaction date, never booking date (BT: `POS dd/mm/yyyy` in details; Revolut: Started Date). Parsers already do this.
- **Amounts**: base currency (`config.json`) at the BNM rate of the transaction date. MAIB foreign card charges keep the bank's MDL amount. Notes stay short: `<amount> <CCY> @ <rate>`, plus an original-currency or interest label only.
- **Transfers** between own accounts carry no category, except on-budget → off-budget (category `Savings`, or `Investment` for T212). The user prefers transfers linked, cross-currency ones with an `FX spread` row (Bank fees).
- **Pending payments** (MAIB "Tranzacții în procesare", BT "sume blocate") import as uncleared; the next import matches them once booked. Payments after the statement's print time are absent: they come with the next statement.
- **Revolut savings interest**: one row per month.
- **Deletes and edits to existing entries**: confirm with the user first; a backup from step 2 must exist.

## Statement files

File stem picks the parser and account key (`config.json` → `accounts`):

| File | Source | Notes |
|---|---|---|
| `maib <account>.pdf` e.g. `maib gama.pdf` | MAIB app → Extras de cont → PDF | key `maib-gama`; has opening/closing check |
| `bt ron.pdf`, `bt eur.pdf` | BT Pay → Extras de cont → PDF | daily totals check |
| `VB MDL.xls`, `VB RON.xls` | Victoriabank web → statement → Excel | HTML table; key suffix is the currency |
| `revolut.csv` | Revolut → Statement → Excel/CSV, all accounts | split into `revolut-<product>-<ccy>` |

A new account or file layout: add it to `config.json`, extend `parse.py`, and require the same kind of totals self-check before importing it.
