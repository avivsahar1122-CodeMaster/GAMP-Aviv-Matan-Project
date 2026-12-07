# FreshCorner – Demo Business Overview

**GAMP – Aviv & Matan Project · Demo 1 · Prepared for the mentor meeting on December 21, 2026**

## Why this business exists
To demonstrate the GAMP idea, a super-agent that learns a business and then creates specialized agents, we need a business to learn. We built a **fictional neighborhood supermarket** and generated a full month of its everyday paperwork (**November 2026**). The super-agent will get these documents, as if they came from a real owner, and will have to work out how the business runs and where it can be improved.

The business is deliberately **ordinary**. It runs on simple rules of thumb with no smart processes. Problems such as empty shelves, expired goods or short deliveries are not scripted; they come out of those simple rules, the way they would in a real shop. Product names and prices are intentionally simple (e.g. cucumbers 10 ILS/kg, grapes 220 ILS/kg), because the goal is to prove the concept and check results exactly, not to be realistic.

## The business at a glance
| | |
|---|---|
| **Name** | FreshCorner (placeholder) |
| **Type** | Independent, single-branch neighborhood supermarket |
| **Address** | Rabenu Yeruham St 2, Tel Aviv-Yafo |
| **Size** | ~300 m² sales floor, ~60 m² back warehouse, 1 cash register |
| **Hours** | Sun–Thu 07:00–23:00 · Fri 07:00–15:00 · Sat closed |
| **Products** | 40 SKUs in 9 categories (dairy, bakery, produce by weight, meat, dry goods, beverages, snacks, frozen, household) |
| **Supplier** | One supplier for everything: **Sapaki** |
| **Customers** | ~200/day Sun–Wed, ~250 Thu, ~270 Fri |

## The people
| Person | Role | Schedule |
|---|---|---|
| **George** | Manager | Sun–Thu 08:00–17:00. Orders stock, deposits cash, pays bills |
| **Matan** | Permanent employee | Every opening hour. Opens, closes, cashier, receives deliveries, refills shelves |
| **Aviv** | Part-time employee | 2 shifts/week (Thu evening, Fri). Cashier |
| **Nili** | External bookkeeper | Monthly. Journal, payroll, VAT, monthly summary |

## How the business runs (routine)
- **Ordering:** every Sunday and Wednesday, George orders "up to a fixed level" per product (about 4 days of normal sales), in whole cases.
- **Deliveries:** Sapaki delivers the next morning (Mon & Thu) into the back warehouse, with a delivery note and an invoice.
- **Shelves:** customers can only buy what is on the shelf. Shelves are refilled from the warehouse twice a day.
- **Closing:** expired goods are thrown away and logged; the register prints a daily Z report.
- **Money:** cash is deposited twice a week; card and Bit payments reach the bank the next banking day.
- **Month end:** a physical stock count, payroll, VAT report and a monthly summary by the bookkeeper.

## November 2026 in numbers
| Figure | Value |
|---|---:|
| Open days / receipts | 26 / 5,669 |
| Sales incl. VAT | 400,409 ILS |
| Sales excl. VAT | 339,329 ILS |
| Gross profit | 110,565 ILS (32.6%) |
| Payroll (gross) | 32,600 ILS |
| Other operating expenses | 32,439 ILS |
| **Net result** | **45,526 ILS** |
| Expired goods thrown away | 1,776 ILS at cost |
| Deliveries / lines short-shipped | 9 deliveries / 14 of 360 lines |

**Load pattern:** the evening (17:00–21:00) is the busiest time on weekdays; Friday packs the most customers into 8 hours, with a 09:00–12:00 peak.

## What we built (the documents)
Everything is organized so that any number can be traced back to its source document:

| Folder | Contents |
|---|---|
| `01_master_data` | Products, employees, suppliers, chart of accounts, opening balances and stock |
| `02_sales` | 5,669 receipts with their item lines, daily Z reports |
| `03_purchasing` | Purchase orders, delivery notes, supplier invoices |
| `04_inventory` | Stock movements (warehouse and shelf, by batch), waste log, month-end count |
| `05_workforce` | Timesheets and payroll |
| `06_finance` | Bookkeeping journal, bank statement, trial balance, VAT report, monthly summary |
| `07_activity_log` | Who did what, when, and which document it produced |

**Reliability:** an automated check confirms that all the documents agree with each other. Receipts match Z reports, the stock count matches all stock movements, orders match deliveries and invoices, and the books balance (24/24 checks pass). The whole month can be regenerated exactly from a script.

**A hidden "ground truth"** is kept separately and is **not** given to the super-agent. It records what the documents cannot show, such as sales lost to empty shelves and goods that went missing. It lets us measure later how much the super-agent actually discovered.

## Next steps in the demo
1. **Characterization run:** the super-agent reads the documents, interviews the owner, and documents its reasoning, questions, findings and proposed specialized agents.
2. **Work meeting simulation:** a meeting between the store manager and the super-agent, ending with documented open gaps.
3. **Solving a gap:** one small open gap is solved end to end through the system (e.g. a landing page for the store).
