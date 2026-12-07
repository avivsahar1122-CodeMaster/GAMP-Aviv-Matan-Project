# Demo 1 – Fictional Supermarket ("FreshCorner")

Goal: build a fictional business on which the GAMP agent system will be demonstrated.
A **super-agent** characterizes the business, then "creates" specialized agents per profession.
The goal of the whole agent network: make the business more efficient, make the manager's work easier, and solve problems.

This folder holds **one month (November 2026) of ordinary, routine business documents** of a small independent
supermarket. The business runs on simple, non-optimized rules of thumb. Nothing here is "smart": stockouts, expired
goods, short deliveries and count differences simply emerge from those rules, the way they would in a real shop.
The super-agent's job (later) is to read these documents, characterize the business and find what to improve.

## General Characterization (reusable for other businesses)

| Domain | Coffee shop | Supermarket |
|---|---|---|
| Home website | ✔ | |
| Coffee deliveries | ✔ | |
| Shelf stock (display) | | ✔ |
| Delivery website | | ✔ |
| Bookkeeping | ✔ | ✔ |
| Employees | ✔ | ✔ |
| Warehouse stock | ✔ | ✔ |
| Load monitoring (shift peaks, weekend demand spikes) | ✔ | ✔ |

**Chosen business for Demo 1:** Supermarket.
Demo 1 covers shelf stock, warehouse stock, bookkeeping, employees and load monitoring.
The delivery website is **not in scope for Demo 1 yet**.

## The business in one paragraph

FreshCorner (placeholder name) is a single-branch neighborhood supermarket at Rabenu Yeruham St 2, Tel Aviv-Yafo,
~300 m² sales floor, ~60 m² back warehouse, one cash register, 40 products, one supplier (Sapaki / ספקי).
Open Sun–Thu 07:00–23:00 and Fri 07:00–15:00, closed Saturday. George manages, Matan works all opening hours,
Aviv works two 8-hour shifts a week, and Nili is the external bookkeeper. Product names and prices are deliberately
simple and round (even silly, e.g. grapes 220 ILS/kg) – the point is verifiability, not realism.

## Folder map

| Path | Contents |
|---|---|
| **`00_presentation/`** | **For the mentor meeting** |
| [`00_presentation/demo_presentation.html`](00_presentation/demo_presentation.html) | **Start here:** the whole demo as one presentation page (open in a browser) |
| [`00_presentation/business_overview.md`](00_presentation/business_overview.md) | 1–2 page overview of the fictional business |
| [`00_presentation/super_agent_run_overview.md`](00_presentation/super_agent_run_overview.md) | Overview for the mentor of the super-agent run: process, conclusions, automations, helper agents, open tasks |
| **`01_docs/`** | **Reference documents about the demo business** |
| [`01_docs/business_profile.md`](01_docs/business_profile.md) | The business profile (identity, size, hours, products, people, supplier, stock, bookkeeping, load patterns) |
| [`01_docs/DATA_DICTIONARY.md`](01_docs/DATA_DICTIONARY.md) | Every file and every column, with units |
| [`01_docs/ASSUMPTIONS.md`](01_docs/ASSUMPTIONS.md) | Every assumption made while building the demo – to confirm with the team |
| **`FreshCorner-Demo/`** | **All of the business's own documents (what the super-agent reads), folders `01_` – `07_` below** |
| `FreshCorner-Demo/01_master_data/` | Products, employees, suppliers & vendors, chart of accounts, opening balances, opening stock |
| `FreshCorner-Demo/02_sales/` | Receipts, receipt lines, daily Z reports |
| `FreshCorner-Demo/03_purchasing/` | Purchase orders (+ lines), delivery notes, supplier invoices (+ lines) |
| `FreshCorner-Demo/04_inventory/` | Stock movements ledger, waste log, month-end stock count |
| `FreshCorner-Demo/05_workforce/` | Timesheets, November payroll |
| `FreshCorner-Demo/06_finance/` | Expense invoices, cash deposits, journal, bank statement, trial balance, VAT report, monthly summary |
| `FreshCorner-Demo/07_activity_log/` | Chronological log of every routine action: who, when, which document |
| **`02_super_agent/`** | **The super-agent's work on this business** |
| [`02_super_agent/characterization.md`](02_super_agent/characterization.md) | Super-agent characterization log (questions, answers, findings, agent specs) |
| [`02_super_agent/run_outputs/`](02_super_agent/run_outputs/README.md) | Characterization run outputs: analysis script, KPI tables, owner persona, interview and work meeting transcripts |
| `_simulation_ground_truth/` | **NOT business documents.** Hidden truth for evaluating agents later (lost sales, shrinkage, demand model). **Kept locally, not in the public repository** |
| `scripts/` | `generate_demo_data.py` (re-creates all CSVs, deterministic) and `verify_demo_data.py` (consistency checks) |

All CSV files are UTF-8 **with BOM** (so Hebrew opens correctly in Excel), comma-separated, one header row.
Money is in ILS with 2 decimals (computed internally in whole agorot, so there is no rounding drift).
Quantities of weighed products are in kg with 3 decimals; all other quantities are whole units.

## Document ID conventions

The month tag `2611` = year 2026, month 11. `yymmdd` = date, e.g. `261101` = 2026-11-01.

| Document | ID pattern | Example |
|---|---|---|
| Receipt | `R-2611-nnnnnn` (contiguous for the month) | `R-2611-000001` |
| Z report (daily register close) | `Z-2611-nn` (one per open day) | `Z-2611-01` |
| Purchase order | `PO-2611-nn` | `PO-2611-01` |
| Delivery note (from Sapaki) | `DN-SPK-2611-nn` | `DN-SPK-2611-01` |
| Supplier invoice (from Sapaki) | `INV-SPK-2611-nn` | `INV-SPK-2611-01` |
| Stock lot (batch) | `L-yymmdd-SKU` (delivery date + SKU) | `L-261102-DAI-001` |
| Restock round | `RST-yymmdd-n` | `RST-261101-1` |
| Waste record (daily) | `WST-yymmdd` | `WST-261101` |
| Stock count | `CNT-2611` | `CNT-2611` |
| Stock movement | `MV-2611-nnnnn` | `MV-2611-00001` |
| Cash deposit slip | `DEP-2611-nn` | `DEP-2611-01` |
| Expense invoice (registered) | `EXP-2611-nn` | `EXP-2611-01` |
| Opening balance item | `OB-nn` | `OB-07` |
| Journal entry | `JE-2611-nnnn` | `JE-2611-0001` |
| Bank statement line | `BNK-2611-nnn` | `BNK-2611-001` |
| Timesheet row | `TS-2611-nnn` | `TS-2611-001` |
| Payroll / VAT report / trial balance / summary | `PAY-2611`, `VAT-2611`, `TB-2611`, `SUM-2611` | |
| Activity log line | `LOG-2611-nnnnn` | `LOG-2611-00001` |

SKU codes: `DAI` dairy, `BAK` bakery, `PRD` produce (sold by kg), `MEA` meat, `DRY` dry goods, `BEV` beverages,
`SNK` snacks, `FRZ` frozen, `HOU` household.

## How to trace

All paths below are relative to `FreshCorner-Demo/`.

**A sale, from the till to the bank**
1. `02_sales/receipts.csv` → `R-2611-000001` (Nov 1, 07:08, card, 34.09 ILS). Its items are in `receipt_lines.csv`.
2. `02_sales/z_reports.csv` → the receipt falls between `first_receipt` and `last_receipt` of `Z-2611-01` (Nov 1).
   The Z totals equal the sum of that day's receipts (gross, VAT, cash/card/Bit).
3. `06_finance/journal.csv` → entry with `source_doc = Z-2611-01`: Dr cash + Dr card clearing, Cr sales + Cr VAT output.
4. `06_finance/bank_statement_2026-11.csv` → `Z-2611-01` card & Bit money arrives on the next bank day (Nov 2).
   Cash of Nov 1–3 is deposited by George on Wed Nov 4 (`DEP-2611-02`, see `cash_deposits.csv`).
5. `04_inventory/stock_movements.csv` → `SALE` rows with `doc_ref = Z-2611-01` take the day's sold quantities off the SHELF.

**A purchase, from order to payment**
1. `03_purchasing/purchase_orders.csv` / `purchase_order_lines.csv` → `PO-2611-01`, Sun Nov 1 08:30 by George
   (each line: par level, on hand at order time, cases ordered).
2. `03_purchasing/delivery_notes.csv` → `DN-SPK-2611-01`, Mon Nov 2 07:00, received by Matan: ordered vs delivered per line
   (e.g. Pita: 60 ordered, 0 delivered).
3. `03_purchasing/supplier_invoices.csv` / `supplier_invoice_lines.csv` → `INV-SPK-2611-01` = delivered qty × cost + 18% VAT.
4. `04_inventory/stock_movements.csv` → `DELIVERY` rows with `doc_ref = DN-SPK-2611-01` put each lot into the WAREHOUSE.
5. `06_finance/journal.csv` → `source_doc = INV-SPK-2611-01`: Dr purchases + Dr VAT input, Cr Sapaki payable.
6. Payment: Sapaki terms are end of month + 30, so November invoices are still open on Nov 30 (due Dec 30).
   The October balance (`OB-07`) is paid on Nov 30 – see the bank statement line with reference `OB-07`.

**A product (SKU), from opening stock to the count**
1. `01_master_data/opening_stock.csv` → opening lots per location (e.g. `BAK-002` Challah).
2. `04_inventory/stock_movements.csv` filtered on the SKU → deliveries (WAREHOUSE +), restocks (WAREHOUSE −, SHELF +),
   daily sales (SHELF −), waste (−), count adjustment (±).
3. `04_inventory/waste_log.csv` → expired lots removed at closing.
4. `04_inventory/stock_count_2026-11-30.csv` → book qty vs counted qty per location. Opening + all movements = counted.

**A shift, from schedule to pay**
`05_workforce/timesheets.csv` (one row per person per day) → `05_workforce/payroll_2026-11.csv` (hours × rate) →
journal entry `source_doc = PAY-2611` (salaries accrued Nov 30, paid Dec 9).

**Everything that happened on a given day**
Filter `07_activity_log/activity_log.csv` by date: store open, shift starts, delivery, restocks, order, deposit,
invoices, payments, waste check, Z report, shift ends, store close – each with the document it produced.

## Re-generating and verifying

```bash
python3 scripts/generate_demo_data.py <output_dir>   # same seed (2026) -> byte-identical CSVs
python3 scripts/verify_demo_data.py <demo_dir>        # reads only the CSVs; prints PASS/FAIL per check
```

The generator writes the CSV files and `06_finance/monthly_summary_2026-11.md`; the Markdown documents in `01_docs/`, `02_super_agent/`
and `_simulation_ground_truth/README.md` are written by hand.
