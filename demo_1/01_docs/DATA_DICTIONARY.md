# Data Dictionary

> Paths of business documents (`01_` – `07_`) are relative to `FreshCorner-Demo/`; `_simulation_ground_truth/` sits next to it.

General rules for all CSV files:
- Encoding UTF-8 **with BOM**, comma separator, CRLF line ends, one header row.
- **Money** (`*_ils`): ILS with exactly 2 decimals (computed in whole agorot). Empty = not applicable.
- **Quantities** (`qty*`, `*_qty`, `par_level`, `shelf_capacity`): in the product's sale unit – whole numbers for `unit`
  products, kg with exactly 3 decimals for `kg` products. Signed where it is a change (`qty_change`, `difference_qty`).
- **Dates** `YYYY-MM-DD`; **times** `HH:MM` or `HH:MM:SS`; **datetimes** `YYYY-MM-DD HH:MM[:SS]`, local Israel time.
- **Multiple references** in one cell are separated by `;`.
- Locations: `WAREHOUSE` (back room) and `SHELF` (sales floor).

---

## 01_master_data/

### products.csv – the 40 products (one row per SKU)
| Column | Meaning | Unit |
|---|---|---|
| sku | Product code, `CAT-nnn` (DAI, BAK, PRD, MEA, DRY, BEV, SNK, FRZ, HOU) | – |
| barcode | Fictional EAN-13 (729 prefix, valid check digit) | – |
| name_en / name_he | Product name in English / Hebrew | – |
| category | Dairy, Bakery, Produce, Meat, Dry goods, Beverages, Snacks, Frozen, Household | – |
| sale_unit | `unit` (sold per item) or `kg` (sold by weight) | – |
| sale_price_ils_incl_vat | Shelf price per unit or per kg, incl. 18% VAT | ILS |
| unit_cost_ils_excl_vat | Supplier cost per unit or per kg, excl. VAT | ILS |
| case_size | Supplier case: units per case, or kg per case | units / kg |
| shelf_capacity | Maximum the shelf holds; restocking fills up to this | sale unit |
| par_level | Manager's target on-hand quantity used for ordering | sale unit |
| shelf_life_days | Days from delivery to expiry | days |
| storage | Ambient, Chilled or Frozen | – |
| supplier_id | Always `SPK` (Sapaki) | – |

### employees.csv
| Column | Meaning |
|---|---|
| employee_id | `E01`–`E03` |
| name_en / name_he | Name |
| role | Manager / Permanent employee / Employee (part-time) |
| pay_type | `Monthly salary` or `Hourly` |
| monthly_salary_ils | Gross monthly salary (monthly staff only), ILS |
| hourly_rate_ils | Gross hourly rate (hourly staff only), ILS |
| regular_schedule | Regular working hours |
| main_duties | Routine tasks |

### suppliers_and_vendors.csv
| Column | Meaning |
|---|---|
| vendor_id | `SPK` (goods supplier) or `V-...` (other vendors) |
| name_en / name_he | Vendor name (all except the municipality are fictional) |
| role | What the vendor provides |
| payment_terms | Agreed terms |
| notes | Free text |

### chart_of_accounts.csv
| Column | Meaning |
|---|---|
| account | 4-digit account code (1xxx assets, 2xxx liabilities, 3xxx equity, 4xxx revenue, 5xxx cost of sales, 6xxx expenses) |
| account_name | Name |
| account_type | Asset, Liability, Equity, Revenue, Cost of sales, Expense |

### opening_balances.csv – balances on 2026-11-01 (start of the month)
| Column | Meaning |
|---|---|
| ob_id | `OB-01`…`OB-10`; used as `source_doc` in the opening journal entry and as bank reference when settled |
| date | 2026-11-01 |
| account / account_name | Account |
| description | What the balance is |
| debit_ils / credit_ils | Opening amount on the debit or credit side, ILS |
| settled_by | How/when the item is cleared in November (free text or document ID) |

### opening_stock.csv – stock lots on hand at the start of Nov 1
| Column | Meaning | Unit |
|---|---|---|
| date | 2026-11-01 | – |
| sku / name_en | Product | – |
| location | WAREHOUSE or SHELF | – |
| lot_id | Lot (`L-261029-SKU` = delivered Thu Oct 29) | – |
| expiry_date | Lot expiry date | date |
| qty / unit | Quantity on hand | sale unit |
| unit_cost_ils | Cost per unit/kg | ILS |
| value_ils | qty × cost (kg rows rounded half-up to the agora) | ILS |

---

## 02_sales/

### receipts.csv – one row per customer receipt
| Column | Meaning | Unit |
|---|---|---|
| receipt_id | `R-2611-nnnnnn`, contiguous and chronological for the month | – |
| date / time | Checkout date and time | – |
| cashier | Matan or Aviv | – |
| payment_method | `CASH`, `CARD` or `BIT` | – |
| line_count | Number of lines (different products) | count |
| total_ils_incl_vat | Amount paid | ILS |
| vat_ils | VAT included in the total = total × 18/118, rounded half-up | ILS |
| net_ils | total − VAT | ILS |

### receipt_lines.csv – one row per product on a receipt
| Column | Meaning | Unit |
|---|---|---|
| receipt_id | Receipt | – |
| line_no | 1..n within the receipt | – |
| sku / name_en | Product (a product appears at most once per receipt) | – |
| qty / unit | Quantity sold | sale unit |
| unit_price_ils | Shelf price per unit or per kg (incl. VAT) | ILS |
| line_total_ils | qty × price (kg lines rounded half-up to the agora) | ILS |

### z_reports.csv – daily register close (one per open day)
| Column | Meaning | Unit |
|---|---|---|
| z_id | `Z-2611-nn` | – |
| date | Business day | – |
| open_time / z_time | Store opening time / time the Z report was printed | – |
| first_receipt / last_receipt | Receipt range of the day | – |
| receipt_count / line_count | Receipts and receipt lines of the day | count |
| gross_sales_ils | Sum of receipt totals (incl. VAT) | ILS |
| vat_ils | Sum of receipt VAT | ILS |
| net_sales_ils | gross − VAT | ILS |
| cash_ils / card_ils / bit_ils | Gross sales by payment method | ILS |
| closed_by | Cashier who closed the register | – |

---

## 03_purchasing/

### purchase_orders.csv – one row per order to Sapaki
| Column | Meaning | Unit |
|---|---|---|
| po_id | `PO-2611-nn` | – |
| order_date / order_time | Sunday or Wednesday, 08:30 | – |
| ordered_by | George | – |
| supplier_id | SPK | – |
| expected_delivery | Next day (Monday / Thursday) | date |
| line_count | Number of order lines | count |
| est_total_ils_excl_vat | Sum of line totals at cost, excl. VAT | ILS |

### purchase_order_lines.csv
| Column | Meaning | Unit |
|---|---|---|
| po_id / line_no | Order and line | – |
| sku / name_en / unit | Product | – |
| par_level | Par level used | sale unit |
| on_hand_at_order | Shelf + warehouse quantity George saw at 08:30 | sale unit |
| cases / case_size | Cases ordered / case size (units or kg) | count / unit |
| qty_ordered | cases × case size = (par − on hand) rounded up to whole cases | sale unit |
| unit_cost_ils | Cost per unit/kg, excl. VAT | ILS |
| line_total_ils_excl_vat | qty × cost | ILS |

### delivery_notes.csv – one row per delivery-note line (header fields repeated)
| Column | Meaning | Unit |
|---|---|---|
| dn_id | `DN-SPK-2611-nn` (same number as the PO) | – |
| delivery_date / delivery_time | Monday or Thursday, 07:00 | – |
| supplier_id / po_id | Supplier and the order delivered | – |
| line_no | Same as the PO line number | – |
| sku / name_en / unit | Product | – |
| qty_ordered / qty_delivered / qty_short | Ordered, actually delivered, and ordered − delivered | sale unit |
| lot_id | Lot created in the warehouse (`L-yymmdd-SKU`); empty when nothing was delivered | – |
| expiry_date | Delivery date + shelf life; empty when nothing was delivered | date |
| received_by | Matan | – |

### supplier_invoices.csv – one invoice per delivery
| Column | Meaning | Unit |
|---|---|---|
| invoice_id | `INV-SPK-2611-nn` | – |
| invoice_date | = delivery date | date |
| supplier_id / dn_id / po_id | Links | – |
| net_ils | Sum of invoice lines (delivered qty × cost) | ILS |
| vat_ils | 18% of net, rounded half-up | ILS |
| total_ils | net + VAT | ILS |
| due_date | End of month + 30 days (2026-12-30) | date |
| status_at_month_end | Unpaid / Paid on 2026-11-30 | – |

### supplier_invoice_lines.csv – only delivered (non-zero) lines
| Column | Meaning | Unit |
|---|---|---|
| invoice_id / line_no | Invoice and line | – |
| sku / name_en | Product | – |
| qty / unit | Delivered quantity | sale unit |
| unit_cost_ils | Cost excl. VAT | ILS |
| line_net_ils | qty × cost | ILS |

---

## 04_inventory/

### stock_movements.csv – the stock ledger (every documented change to stock)
| Column | Meaning | Unit |
|---|---|---|
| movement_id | `MV-2611-nnnnn`, chronological | – |
| datetime | When the movement happened | – |
| sku / name_en | Product | – |
| location | WAREHOUSE or SHELF | – |
| lot_id | Lot; empty for `SALE` (POS sells by product, not by lot) and `COUNT_ADJ` | – |
| movement_type | `DELIVERY` (+, WAREHOUSE), `TRANSFER_OUT` (−, WAREHOUSE) / `TRANSFER_IN` (+, SHELF) = restock, `SALE` (−, SHELF; one row per SKU per day at Z time), `WASTE` (−, expired lot), `COUNT_ADJ` (±, month-end count difference) | – |
| qty_change | Signed quantity | sale unit |
| unit | unit / kg | – |
| doc_ref | Source document: DN, RST, Z, WST or CNT ID | – |
| note | Free text | – |

Book stock of a SKU at a location at any time = opening stock (`opening_stock.csv`) + sum of `qty_change` up to that time.

### waste_log.csv – expired goods removed at closing
| Column | Meaning | Unit |
|---|---|---|
| waste_id | `WST-yymmdd` (one per day with waste) | – |
| date / time | Day and time of the expiry check | – |
| sku / name_en | Product | – |
| lot_id / location | Lot and where it was | – |
| qty / unit | Quantity thrown away (the whole remaining lot at that location) | sale unit |
| expiry_date | Lot expiry date | date |
| unit_cost_ils / value_ils | Cost and qty × cost | ILS |
| reason | Expired | – |
| recorded_by | Matan | – |

### stock_count_2026-11-30.csv – month-end physical count (40 SKUs × 2 locations)
| Column | Meaning | Unit |
|---|---|---|
| count_id / count_date | CNT-2611, 2026-11-30 (after closing) | – |
| sku / name_en / location / unit | Product and location | – |
| book_qty | Opening + all documented movements before the count | sale unit |
| counted_qty | Physically counted | sale unit |
| difference_qty | counted − book (posted as `COUNT_ADJ`) | sale unit |
| unit_cost_ils | Cost | ILS |
| counted_value_ils | counted × cost (closing inventory valuation) | ILS |
| difference_value_ils | difference × cost | ILS |
| counted_by | George;Matan | – |

---

## 05_workforce/

### timesheets.csv – one row per person per working day
| Column | Meaning | Unit |
|---|---|---|
| ts_id | `TS-2611-nnn` | – |
| date | Working day | – |
| employee | George, Matan or Aviv | – |
| start / end | Shift start and end (`2026-12-01 00:00` = midnight at the end of Nov 30) | datetime |
| hours | end − start | hours (2 decimals) |
| role | Role on that shift | – |
| note | E.g. month-end stock count | – |

### payroll_2026-11.csv
| Column | Meaning | Unit |
|---|---|---|
| payroll_id | PAY-2611 | – |
| period | 2026-11 | – |
| employee_id / employee | Employee | – |
| pay_type | Monthly salary / Hourly | – |
| hours | Sum of timesheet hours | hours |
| hourly_rate_ils | Rate (hourly staff) | ILS/hour |
| gross_pay_ils | Monthly salary, or hours × rate | ILS |
| pay_date | 2026-12-09 | date |
| note | Gross only – no overtime premium, social contributions or tax | – |

---

## 06_finance/

### expense_invoices.csv – non-goods invoices (and the card-fee statement)
| Column | Meaning | Unit |
|---|---|---|
| expense_id | `EXP-2611-nn` (internal registration number) | – |
| vendor_id | Vendor (see suppliers_and_vendors.csv) | – |
| vendor_invoice_no | Vendor's own invoice number | – |
| description | What was billed | – |
| account | Expense account it is booked to | – |
| invoice_date / due_date | Dates | date |
| net_ils / vat_ils / total_ils | Net, VAT (18%; 0 for the card fee), total | ILS |
| paid_date | Bank payment date; empty if unpaid | date |
| status_at_month_end | Paid / Unpaid | – |

### cash_deposits.csv – George's bank deposits
| Column | Meaning | Unit |
|---|---|---|
| deposit_id | `DEP-2611-nn` | – |
| date / time | Sunday or Wednesday, 09:00 | – |
| deposited_by | George | – |
| amount_ils | Cash deposited | ILS |
| covers | Z reports (or `OB-03` = October cash) whose cash is in this deposit | – |

### journal.csv – Nili's double-entry journal (one row per journal line)
| Column | Meaning | Unit |
|---|---|---|
| je_id | `JE-2611-nnnn`, in date order; `JE-2611-0001` = opening balances | – |
| date | Accounting date | date |
| line_no | Line within the entry | – |
| account / account_name | Account | – |
| debit_ils / credit_ils | Exactly one side is non-zero | ILS |
| description | Entry description | – |
| source_doc | Source document (OB, Z, DEP, INV-SPK, EXP, PAY or CNT ID) | – |

### bank_statement_2026-11.csv
| Column | Meaning | Unit |
|---|---|---|
| line_id | `BNK-2611-nnn`; `BNK-2611-000` = opening balance row | – |
| date | Bank value date (Sun–Thu only) | date |
| description | Bank text | – |
| reference | Matching document (Z for card & Bit settlements, DEP, EXP, OB) | – |
| debit_ils | Money out | ILS |
| credit_ils | Money in | ILS |
| balance_ils | Running balance after the line | ILS |

### trial_balance_2026-11-30.csv – from the journal, including the opening entry
| Column | Meaning | Unit |
|---|---|---|
| report_id | TB-2611 | – |
| account / account_name / account_type | Account (`TOTAL` row at the end) | – |
| total_debit_ils / total_credit_ils | Sum of journal debits / credits | ILS |
| balance_debit_ils / balance_credit_ils | Closing balance on its natural side | ILS |

### vat_report_2026-11.csv – November VAT report (due 2026-12-15)
| Column | Meaning | Unit |
|---|---|---|
| report_id / period | VAT-2611 / 2026-11 | – |
| line_code | S1 taxable sales, S2 output VAT, P1 goods purchases, P2 input VAT on goods, P3 other expenses (with VAT), P4 input VAT on other expenses, T1 total input VAT, T2 net VAT payable | – |
| description | Line description | – |
| amount_ils | Amount | ILS |

### monthly_summary_2026-11.md
Nili's monthly summary (`SUM-2611`): P&L (COGS = opening stock + purchases − closing stock), sales figures, stock memo
(waste, count differences, short deliveries), balances at Nov 30 and open items for December.

---

## 07_activity_log/

### activity_log.csv – every routine action, chronological
| Column | Meaning |
|---|---|
| log_id | `LOG-2611-nnnnn` |
| datetime | When it happened |
| actor | George, Matan, Aviv or Nili |
| action | STORE_OPEN, STORE_CLOSE, SHIFT_START, SHIFT_END, DELIVERY_RECEIVED, SUPPLIER_INVOICE_RECEIVED, RESTOCK, PURCHASE_ORDER_SENT, CASH_DEPOSIT, WASTE_CHECK, Z_REPORT, EXPENSE_INVOICE_RECEIVED, PAYMENT_SENT, STOCK_COUNT_START, STOCK_COUNT_DONE, PAYROLL_PREPARED, VAT_REPORT_PREPARED, MONTH_CLOSE |
| details | Short description |
| doc_ref | Document(s) produced or used; empty when the action produced no document (e.g. nothing expired) |

---

## _simulation_ground_truth/ (NOT business documents – see its README)

### lost_sales.csv
| Column | Meaning | Unit |
|---|---|---|
| datetime | Customer checkout time | – |
| customer_id | `C-2611-nnnnnn` (simulation customer number, includes customers without a receipt) | – |
| receipt_id_if_any | Receipt, or empty if the customer bought nothing | – |
| sku / name_en / unit | Product | – |
| requested_qty / sold_qty / lost_qty | Wanted, got, and the difference | sale unit |
| lost_value_ils_incl_vat | lost qty × shelf price | ILS |

### shrinkage.csv
| Column | Meaning | Unit |
|---|---|---|
| datetime | When the unit disappeared | – |
| sku / name_en | Product | – |
| location / lot_id | SHELF and the lot it came from | – |
| qty | Units lost (always 1) | units |
| cost_value_ils | qty × cost | ILS |

### demand_model.csv
| Column | Meaning | Unit |
|---|---|---|
| sku / name_en / unit | Product | – |
| popularity_weight | Relative chance of being picked into a basket | – |
| thu_multiplier / fri_multiplier | Weight multiplier on Thursday / Friday (1.00 = none) | – |
| qty_per_line_min / qty_per_line_max | Range of quantity per receipt line | sale unit |
| expected_daily_demand_sun_wed / _thu / _fri | Expected demand per day at the base customer count (200 / 250 / 270) | sale unit |
