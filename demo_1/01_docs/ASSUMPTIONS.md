# Assumptions – to confirm with the team

Everything below was decided while building Demo 1 and is **not** a fact given by the team.
Each item is "to confirm with the team". Items in section A were requested explicitly; the rest were introduced during the build.

## A. Assumptions requested in the build brief

| # | Assumption | Where it shows |
|---|---|---|
| A1 | Store name **"FreshCorner"** (placeholder; one constant `STORE_NAME` in the generator) | README, summary |
| A2 | Month simulated: **November 2026** (Nov 1 = Sunday; Saturdays 7/14/21/28 closed; 26 open days; Nov 30 = Monday) | all files |
| A3 | George: monthly salary **14,000 ILS gross**, works **Sun–Thu 08:00–17:00**; on Nov 30 he stays for the stock count until 24:00 | employees, timesheets, payroll |
| A4 | Matan: **40 ILS/hour**. Payroll = gross only (hours × rate). **Overtime premiums, employer social contributions (Bituach Leumi, pension), income tax and net pay are NOT modeled.** No breaks are deducted. | payroll |
| A5 | Aviv's two shifts are **Thursday 15:00–23:00** and **Friday 07:00–15:00**; Aviv is the cashier on his shifts, Matan otherwise | timesheets, receipts.cashier |
| A6 | **VAT 18% on everything** (simplification), including arnona, water and insurance, which in reality are not charged VAT. Only the card-processing fee has no VAT. Shelf prices include VAT; supplier costs exclude VAT. | all money files |

## B. Assumptions introduced during the build

### Calendar and people
| # | Assumption |
|---|---|
| B1 | No public holidays in November 2026 are modeled; every Sun–Fri is a normal day. |
| B2 | Matan also takes part in the month-end count, so his Nov 30 shift is 07:00–24:00 (17 h) and the extra hour is paid at the normal rate (no overtime premium). |
| B3 | Restocking is done by Matan at 07:10 every day, at 15:00 on Thursday and at 11:00 on Friday; by George at 15:00 Sun–Wed (Matan is at the register). |
| B4 | The Z report is printed 5 minutes before closing by the cashier on duty (Matan Sun–Wed, Aviv Thu/Fri). Last customers check out by 15 minutes before closing; the expiry check is 10 minutes before closing. |
| B5 | Nili prepares payroll on Dec 1 and the VAT report, trial balance and monthly summary on Dec 3 (these log entries are dated December). |

### Sales
| # | Assumption |
|---|---|
| B6 | Customers per day: Sun–Wed 200, Thu 250, Fri 270, each ±8% (uniform). Arrivals follow a fixed hourly profile (evening peak Sun–Thu, morning peak Friday). |
| B7 | A basket has 1–8 different products (uniform), picked by popularity weight without repeats. Day-specific multipliers: challah ×15 on Friday; bread ×1.5, chicken ×2, ground beef ×2, Bamba ×1.5, wine ×3 on Friday; beer ×2 Thu / ×2.5 Fri; cola ×1.3 Thu / ×1.5 Fri. |
| B8 | Quantity per line: whole units between a per-product min and max; weighed produce between a per-product gram range (e.g. cucumbers 0.5–2.0 kg). |
| B9 | If the shelf has less than the customer wants, the customer takes what is there. This can produce small leftover weights (the smallest kg sale is 0.027 kg). A customer who finds nothing at all leaves without a receipt. |
| B10 | Payment method per receipt: card 60%, cash 30%, Bit 10%. Cash rounding to 10 agorot is not modeled. |
| B11 | Receipt VAT = total × 18/118, rounded half-up to the agora, per receipt; Z VAT = sum of receipt VAT. Weighed lines are priced as kg × price per kg, rounded half-up to the agora. |

### Stock and purchasing
| # | Assumption |
|---|---|
| B12 | Shelf life (days) and case sizes as in `products.csv`; non-perishables have long shelf lives that never expire within the month. A delivered lot expires on delivery date + shelf life. |
| B13 | Shelf capacity ≈ one average weekday's demand, rounded up to 5 units / 5 kg. Par level = 4 × average weekday demand, rounded up to whole cases. Both are derived once from the demand model and then fixed. |
| B14 | The order quantity uses what George sees on hand (shelf + warehouse) at 08:30; there is never stock in transit at order time. |
| B15 | Opening stock (Nov 1) = about 2 weekday-days of demand per product, all from an assumed last October delivery on Thu Oct 29; shelf filled up to capacity, the rest in the warehouse. |
| B16 | Sapaki short-ships a line with 4% probability; the shortfall is 1 to all ordered cases (so sometimes 0 delivered). Short quantities are not back-ordered; the next order simply follows the par-level rule again. |
| B17 | Expiry rule at closing: a lot is thrown away if its expiry date is before the next opening day (so on Friday, lots expiring Saturday are removed). All waste is "Expired"; no damage/breakage is modeled. |
| B18 | Shrinkage (theft): on each open day there is a 35% chance that one unit of a theft-prone product (chocolate, beer, wine, coffee, olive oil, chips, yellow cheese) disappears from the shelf. Not documented; it appears only as a count difference. |
| B19 | The physical count is exact (no counting errors). Stock is valued at the fixed unit cost (costs did not change in the month). |
| B20 | Supplier invoice date = delivery date; invoice VAT = 18% of the invoice net, rounded half-up. |

### Money
| # | Assumption |
|---|---|
| B21 | Opening balances (Nov 1): bank 80,000 (about five open days of gross sales; was 400,000 in an earlier build, which made the month-end bank balance implausibly high); register float 500; undeposited October cash 16,500; card & Bit clearing for Oct 29 13,500 and Oct 30 14,000; Sapaki October payable 275,000; October salaries payable 33,040 (same pay rules applied to October: 376 h Matan, 10 Aviv shifts, George 14,000); October VAT payable 14,000; inventory 17,170 (= opening stock at cost); owner's equity = balancing figure (**−180,370, i.e. a debit balance**). The negative equity comes from the opening balance sheet having no fixed assets (shelving, fridges, register – excluded by B28) while carrying a full month of Sapaki payables (EOM+30). **Open question for the team:** accept negative opening equity, or add an opening fixed-assets balance (no depreciation) so equity is positive. |
| B22 | Card and Bit sales are settled together, one bank credit per Z report, on the next bank day (banks work Sun–Thu). Nov 30 card & Bit money arrives Dec 1 and stays in clearing. |
| B23 | Cash deposited on Sun & Wed 09:00 = all cash of the days since the last deposit (counted at those days' closings); the 500 ILS float stays in the register. Deposits are credited to the bank the same day. |
| B24 | Fixed expenses and dates: rent 20,000 (invoice and payment Nov 1); POS software 200 and insurance 1,000 (invoice Nov 1, direct debit Nov 2); arnona 4,000 (invoice Nov 1, paid Nov 10); water 300 (invoice Nov 12, paid Nov 19); electricity 3,000 (invoice Nov 18, paid Nov 25); Nili 2,000 (invoice Nov 30, unpaid, due Dec 10). All + 18% VAT. Vendor names other than the municipality are fictional. |
| B25 | Card-processing fee 0.7% of all November card + Bit sales (incl. Nov 30), no VAT, charged by direct debit on Nov 30 (recorded as expense invoice `EXP-2611-08`). |
| B26 | October salaries paid Nov 9, October VAT paid Nov 15, Sapaki October balance paid Nov 30. November salaries accrued Nov 30, paid Dec 9. November VAT due Dec 15 (not transferred to a settlement account; the VAT report reads accounts 2200 and 1400 directly). |
| B27 | Inventory uses the periodic method: purchases go to account 5000; a single month-end entry moves account 1300 from the opening value to the counted value against account 5100 "Change in inventory". Waste and count differences are therefore inside cost of goods sold (they are also shown as memo lines in the monthly summary). |
| B28 | No other income or costs (no bank interest, depreciation, equipment, owner drawings, income tax, packaging, cleaning, etc.). |

### Data format
| # | Assumption |
|---|---|
| B29 | All money is computed in whole agorot and written with 2 decimals; quantities of weighed goods are written in kg with 3 decimals (computed in grams). |
| B30 | Barcodes are fictional EAN-13 codes with the Israeli 729 prefix and a valid check digit. |
| B31 | Random draws use a fixed seed (`random.Random(2026)` for the month, `random.Random(7)` for the demand-model estimate), so re-running the generator gives byte-identical files. |
