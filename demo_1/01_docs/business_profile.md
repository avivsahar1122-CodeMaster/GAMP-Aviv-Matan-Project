# Fictional Supermarket – Business Profile

> Demo 1 of the GAMP workshop project. All figures describe the simulated month **November 2026**.
> Items marked *(assumption)* are listed in [`ASSUMPTIONS.md`](ASSUMPTIONS.md) and still need team confirmation.

## 1. Identity
- **Name:** FreshCorner *(assumption – placeholder name)*
- **Type:** Independent, single-branch neighborhood supermarket (not part of a chain).
- **Owner/manager:** George.
- **Legal/tax:** Registered for VAT; all sales and purchases carry 18% VAT *(assumption – simplification)*.
- **Systems:** One POS cash register (software subscription "KupaSoft"), a simple stock ledger, an external bookkeeper.

## 2. Size and Location
- **Address:** Rabenu Yeruham St 2, Tel Aviv-Yafo 6818211.
- **Sales floor:** ~300 m². **Back warehouse:** ~60 m².
- **Checkouts:** 1 cash register.
- **Customers:** ~200 per day Sun–Wed, ~250 on Thursday, ~270 on Friday (5,669 receipts in November).

## 3. Opening Hours
| Day | Hours |
|---|---|
| Sunday – Thursday | 07:00 – 23:00 |
| Friday | 07:00 – 15:00 |
| Saturday | Closed |

November 2026 has 26 open days (Saturdays Nov 7, 14, 21, 28 closed).

## 4. Products and Categories
Exactly **40 SKUs**, all from one supplier. Full list in `01_master_data/products.csv`.
Names and prices are intentionally simple and round (e.g. Milk 1L = 6 ILS, Cucumbers 1 kg = 10 ILS, Grapes 1 kg = 220 ILS).

| Category | SKUs | Notes |
|---|---:|---|
| Dairy (DAI) | 6 | Milk, cottage, yellow cheese, yogurt, butter, eggs – chilled, 7–60 days shelf life |
| Bakery (BAK) | 4 | Bread, challah, pita, rolls – 3–4 days shelf life; challah sells mostly on Friday |
| Produce (PRD) | 8 | Sold **by weight (kg)**; 4–21 days shelf life |
| Meat (MEA) | 2 | Chicken breast, ground beef – chilled, 3–5 days |
| Dry goods (DRY) | 7 | Rice, pasta, sugar, flour, olive oil, tuna, coffee |
| Beverages (BEV) | 5 | Water, cola, orange juice, beer, red wine; beer/wine peak Thu–Fri |
| Snacks (SNK) | 3 | Chips, chocolate, Bamba |
| Frozen (FRZ) | 2 | Frozen pizza, ice cream |
| Household (HOU) | 3 | Toilet paper, dish soap, laundry detergent |

Shelf prices include VAT; supplier costs exclude VAT. Prices and costs did not change during the month.

## 5. Employees and Shifts
| Person | Role | Schedule | Pay |
|---|---|---|---|
| George | Manager | Sun–Thu 08:00–17:00 *(assumption)*; Nov 30 stayed until 24:00 for the stock count | 14,000 ILS/month gross *(assumption)* |
| Matan | Permanent employee | All opening hours: Sun–Thu 07:00–23:00, Fri 07:00–15:00 (Nov 30 until 24:00 for the count) | 40 ILS/hour *(assumption)* |
| Aviv | Employee (part-time) | 2 shifts/week, 8 h each: Thu 15:00–23:00 and Fri 07:00–15:00 *(assumption on which days)* | 50 ILS/hour |
| Nili | External bookkeeper (not an employee) | Monthly | 2,000 ILS + VAT per month *(assumption)* |

Who does what:
- **Matan:** opens and closes the store, receives deliveries (Mon & Thu 07:00), refills shelves (07:10 daily, 15:00 on
  Thursday, 11:00 on Friday), is the cashier when Aviv is not on shift, checks for expired goods at closing, prints the Z report
  (Sun–Wed).
- **George:** orders from Sapaki (Sun & Wed 08:30), deposits cash (Sun & Wed 09:00), refills shelves at 15:00 Sun–Wed,
  receives and pays bills, does the month-end stock count with Matan.
- **Aviv:** cashier during his shifts; prints the Z report at the end of Thursday and Friday.
- **Nili:** keeps the journal, prepares payroll, the VAT report, the trial balance and the monthly summary.

November payroll (gross only): George 14,000 + Matan 385 h × 40 = 15,400 + Aviv 64 h × 50 = 3,200 = **32,600 ILS**.

## 6. Suppliers
- **Sapaki (ספקי)** – the single supplier for all 40 products.
  - Ordering: George sends an order every **Sunday and Wednesday at 08:30**.
  - Delivery: the next morning (**Monday and Thursday at 07:00**), into the back warehouse. One delivery note + one invoice per delivery.
  - Goods are ordered in whole cases (case sizes in `products.csv`).
  - Payment terms: end of month + 30 days (October invoices paid Nov 30; November invoices due Dec 30).
  - In November Sapaki short-shipped 14 of 360 order lines (2 lines not delivered at all).
- **Other vendors:** landlord, municipality (arnona), electricity, water, insurance, POS software, card processor, Nili
  (`01_master_data/suppliers_and_vendors.csv`).

## 7. Warehouse and Shelf Stock
- Stock is held in two locations: **WAREHOUSE** (back room) and **SHELF** (sales floor), tracked by lot (delivery batch) with expiry dates.
- Customers can only buy what is on the shelf. The shelf is refilled from the warehouse **twice a day** up to a fixed
  shelf capacity per product (oldest expiry first).
- **Ordering rule (manager's rule of thumb):** order = par level − what is on hand, rounded up to whole cases. The par level is
  roughly 4 days of an average weekday's sales. It is not adjusted for Fridays, holidays or shelf life.
- **Expired goods:** at closing, lots that will be out of date by the next opening day are thrown away and logged
  (`04_inventory/waste_log.csv`). November: 24 lines, 1,776 ILS at cost (mostly bakery, ground beef, grapes).
- **Month-end count:** Nov 30 after closing, George and Matan count every product in both locations. Differences between
  the count and the books are posted as stock adjustments (November: −8 units, −99 ILS at cost).
- Stock at cost: 17,170 ILS on Nov 1; 22,941.73 ILS on Nov 30 (count, the day of a delivery).

## 8. Delivery Website
Not in scope for Demo 1 yet.

## 9. Bookkeeping
- Done by **Nili** (external) with a double-entry journal (`06_finance/journal.csv`, chart of accounts in `01_master_data/`).
  Every journal line points to a source document.
- Daily: each Z report is booked as sales (cash / card+Bit / VAT). Card and Bit money reaches the bank on the next bank day (Sun–Thu).
- Cash: 500 ILS float stays in the register; George deposits the rest on Sunday and Wednesday.
- Purchases are booked from Sapaki invoices. Stock is valued once a month from the physical count (cost of goods sold =
  opening stock + purchases − closing stock).
- Fixed monthly costs: rent 20,000, arnona 4,000, electricity 3,000, water 300, insurance 1,000, POS software 200,
  bookkeeping 2,000 (all + VAT), plus a 0.7% card/Bit processing fee (1,939.05 ILS, no VAT).
- Monthly outputs: payroll, VAT report (November VAT due Dec 15: 13,373.26 ILS), trial balance, monthly summary.
- November result: sales 339,328.88 ILS net of VAT (400,408.62 incl. VAT), gross profit 110,564.61, operating expenses
  65,039.05, **net result 45,525.56 ILS** (before employer social costs and income tax, which are not modeled).

## 10. Load Patterns
Taken from the November receipts and Z reports:

| Day | Avg receipts/day | Avg gross sales/day (ILS incl. VAT) |
|---|---:|---:|
| Sunday | 194 | 11,432 |
| Monday | 197 | 14,525 |
| Tuesday | 200 | 15,308 |
| Wednesday | 199 | 14,145 |
| Thursday | 255 | 18,484 |
| Friday (8 h only) | 275 | 19,718 |

- **Within the day (Sun–Thu):** a small morning bump at 08:00, a lunchtime bump at 12:00–14:00 and the main peak
  **17:00–21:00** (busiest hour 19:00–20:00, ~23 receipts/hour on average). Quiet after 21:00.
- **Friday:** busiest day for receipts, packed into 8 hours, with a morning peak at **09:00–12:00**. Challah, beer, wine,
  meat and cola sell much more on Fridays (and beer/cola on Thursdays).
- **Sunday:** about as many customers as Monday–Wednesday, but sales are noticeably lower (average receipt ~59 ILS vs ~74 ILS
  on Monday–Wednesday).
- **Payment mix (by value):** card 59%, cash 31%, Bit 10%. Average receipt 70.63 ILS, about 4.2 different products per receipt.
- **Staff load:** one person (Matan) runs the till and the floor for most of the day; George is in the store 08:00–17:00 on
  Sun–Thu; Aviv adds a second person only on Thursday evening and Friday.

## 11. Manager's Pain Points
To be discovered by the super-agent.
