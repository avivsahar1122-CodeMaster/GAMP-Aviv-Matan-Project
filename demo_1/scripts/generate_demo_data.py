#!/usr/bin/env python3
"""
Generate one month (November 2026) of routine business documents for the
fictional FreshCorner supermarket (GAMP Demo 1).

Usage:  python3 generate_demo_data.py <output_dir>

The same seed always produces byte-identical output.
The business follows simple, non-optimized rules; stockouts, waste and short
deliveries emerge from those rules. Lost sales and shrinkage are written only
to _simulation_ground_truth/ (a normal store does not know them).
"""

import csv
import datetime as dt
import os
import random
import sys

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
STORE_NAME = "FreshCorner"
STORE_ADDRESS = "Rabenu Yeruham St 2, Tel Aviv-Yafo 6818211"
SEED = 2026
DEMAND_MODEL_SEED = 7
YEAR = 2026
MONTH = 11
MONTH_TAG = "2611"
VAT_PCT = 18
FLOAT_AGOROT = 50000
FEE_BASIS_POINTS = 70  # 0.70% of card + Bit sales
SHORT_SHIP_PROB = 0.04
SHRINK_PROB_PER_DAY = 0.35
PAR_DAYS = 4
OPENING_STOCK_DAYS = 2
MC_BASKETS = 20000

# Opening balances (agorot). Chosen round-ish, in line with simulated volumes.
OB_BANK = 8000000  # 80,000 ILS: about five open days of gross sales on the current account
OB_UNDEPOSITED_CASH = 1650000
OB_CARD_CLEARING_THU = 1350000
OB_CARD_CLEARING_FRI = 1400000
OB_SUPPLIER_PAYABLE_OCT = 27500000
OB_VAT_PAYABLE_OCT = 1400000
GEORGE_MONTHLY = 1400000
MATAN_RATE = 4000
AVIV_RATE = 5000

DAY_CUSTOMERS = {"SUN_WED": 200, "THU": 250, "FRI": 270}
CUSTOMER_JITTER = 0.08
PAY_METHODS = ["CASH", "CARD", "BIT"]
PAY_WEIGHTS = [30, 60, 10]

HOURLY_WEEKDAY = {7: 4, 8: 6, 9: 5, 10: 4, 11: 4, 12: 6, 13: 6, 14: 5, 15: 5,
                  16: 6, 17: 9, 18: 11, 19: 11, 20: 9, 21: 6, 22: 3}
HOURLY_FRIDAY = {7: 6, 8: 10, 9: 13, 10: 14, 11: 13, 12: 10, 13: 7, 14: 4}

THEFT_PRONE = ["SNK-002", "BEV-004", "BEV-005", "DRY-007", "DRY-005", "SNK-001", "DAI-003"]

# sku, name_en, name_he, category, unit, price ILS (incl. VAT), cost ILS (excl. VAT),
# case size (units or kg), shelf life days, storage, popularity weight,
# qty_min, qty_max (units, or grams for kg items), day multipliers
PRODUCT_SPECS = [
    ("DAI-001", "Milk 1L", "חלב 1 ליטר", "Dairy", "unit", 6, 4, 12, 7, "Chilled", 10, 1, 3, {}),
    ("DAI-002", "Cottage cheese", "קוטג'", "Dairy", "unit", 5, 3, 12, 10, "Chilled", 6, 1, 2, {}),
    ("DAI-003", "Yellow cheese 200g", "גבינה צהובה 200 גרם", "Dairy", "unit", 15, 10, 10, 21, "Chilled", 4, 1, 2, {}),
    ("DAI-004", "Yogurt", "יוגורט", "Dairy", "unit", 4, 2, 24, 14, "Chilled", 5, 1, 4, {}),
    ("DAI-005", "Butter", "חמאה", "Dairy", "unit", 10, 6, 10, 60, "Chilled", 2, 1, 1, {}),
    ("DAI-006", "Eggs 12-pack", "ביצים 12", "Dairy", "unit", 20, 12, 10, 21, "Chilled", 6, 1, 1, {}),
    ("BAK-001", "Bread", "לחם", "Bakery", "unit", 8, 5, 10, 4, "Ambient", 9, 1, 2, {"FRI": 1.5}),
    ("BAK-002", "Challah", "חלה", "Bakery", "unit", 12, 6, 10, 3, "Ambient", 1, 1, 2, {"FRI": 15.0}),
    ("BAK-003", "Pita 10-pack", "פיתות 10", "Bakery", "unit", 6, 3, 10, 3, "Ambient", 4, 1, 1, {}),
    ("BAK-004", "Rolls 6-pack", "לחמניות 6", "Bakery", "unit", 10, 5, 10, 3, "Ambient", 3, 1, 1, {}),
    ("PRD-001", "Cucumbers", "מלפפונים", "Produce", "kg", 10, 5, 10, 7, "Ambient", 8, 500, 2000, {}),
    ("PRD-002", "Tomatoes", "עגבניות", "Produce", "kg", 12, 6, 10, 5, "Ambient", 8, 500, 2000, {}),
    ("PRD-003", "Bananas", "בננות", "Produce", "kg", 8, 4, 10, 4, "Ambient", 5, 500, 1500, {}),
    ("PRD-004", "Apples", "תפוחים", "Produce", "kg", 15, 8, 10, 14, "Ambient", 4, 500, 1500, {}),
    ("PRD-005", "Grapes", "ענבים", "Produce", "kg", 220, 100, 5, 4, "Ambient", 1, 300, 1000, {}),
    ("PRD-006", "Potatoes", "תפוחי אדמה", "Produce", "kg", 5, 2, 20, 21, "Ambient", 4, 1000, 3000, {}),
    ("PRD-007", "Onions", "בצל", "Produce", "kg", 6, 3, 20, 21, "Ambient", 4, 500, 1500, {}),
    ("PRD-008", "Lemons", "לימונים", "Produce", "kg", 10, 5, 5, 14, "Ambient", 2, 200, 800, {}),
    ("MEA-001", "Chicken breast 1kg pack", "חזה עוף 1 ק\"ג", "Meat", "unit", 40, 25, 10, 5, "Chilled", 3, 1, 2, {"FRI": 2.0}),
    ("MEA-002", "Ground beef 500g", "בשר טחון 500 גרם", "Meat", "unit", 30, 20, 10, 3, "Chilled", 2, 1, 2, {"FRI": 2.0}),
    ("DRY-001", "Rice 1kg", "אורז 1 ק\"ג", "Dry goods", "unit", 10, 6, 10, 365, "Ambient", 3, 1, 2, {}),
    ("DRY-002", "Pasta 500g", "פסטה 500 גרם", "Dry goods", "unit", 5, 3, 20, 365, "Ambient", 4, 1, 3, {}),
    ("DRY-003", "Sugar 1kg", "סוכר 1 ק\"ג", "Dry goods", "unit", 5, 3, 10, 730, "Ambient", 2, 1, 1, {}),
    ("DRY-004", "Flour 1kg", "קמח 1 ק\"ג", "Dry goods", "unit", 5, 3, 10, 180, "Ambient", 2, 1, 1, {}),
    ("DRY-005", "Olive oil 1L", "שמן זית 1 ליטר", "Dry goods", "unit", 40, 25, 6, 540, "Ambient", 2, 1, 1, {}),
    ("DRY-006", "Tuna can", "טונה", "Dry goods", "unit", 8, 5, 24, 730, "Ambient", 3, 1, 4, {}),
    ("DRY-007", "Coffee 200g", "קפה 200 גרם", "Dry goods", "unit", 30, 18, 12, 365, "Ambient", 2, 1, 1, {}),
    ("BEV-001", "Water 1.5L", "מים 1.5 ליטר", "Beverages", "unit", 4, 2, 6, 365, "Ambient", 6, 1, 6, {}),
    ("BEV-002", "Cola 1.5L", "קולה 1.5 ליטר", "Beverages", "unit", 8, 4, 6, 180, "Ambient", 5, 1, 2, {"THU": 1.3, "FRI": 1.5}),
    ("BEV-003", "Orange juice 1L", "מיץ תפוזים 1 ליטר", "Beverages", "unit", 12, 7, 12, 6, "Chilled", 3, 1, 2, {}),
    ("BEV-004", "Beer 500ml", "בירה 500 מ\"ל", "Beverages", "unit", 10, 5, 24, 180, "Ambient", 3, 1, 6, {"THU": 2.0, "FRI": 2.5}),
    ("BEV-005", "Red wine", "יין אדום", "Beverages", "unit", 50, 30, 6, 730, "Ambient", 1, 1, 2, {"FRI": 3.0}),
    ("SNK-001", "Chips", "צ'יפס", "Snacks", "unit", 5, 3, 20, 120, "Ambient", 4, 1, 3, {}),
    ("SNK-002", "Chocolate bar", "שוקולד", "Snacks", "unit", 6, 3, 24, 270, "Ambient", 4, 1, 3, {}),
    ("SNK-003", "Bamba", "במבה", "Snacks", "unit", 4, 2, 24, 120, "Ambient", 5, 1, 4, {"FRI": 1.5}),
    ("FRZ-001", "Frozen pizza", "פיצה קפואה", "Frozen", "unit", 30, 18, 10, 180, "Frozen", 1, 1, 1, {}),
    ("FRZ-002", "Ice cream 1L", "גלידה 1 ליטר", "Frozen", "unit", 25, 15, 6, 365, "Frozen", 1, 1, 1, {}),
    ("HOU-001", "Toilet paper 8-pack", "נייר טואלט 8", "Household", "unit", 30, 18, 6, 999, "Ambient", 2, 1, 1, {}),
    ("HOU-002", "Dish soap", "סבון כלים", "Household", "unit", 10, 6, 12, 730, "Ambient", 2, 1, 1, {}),
    ("HOU-003", "Laundry detergent", "אבקת כביסה", "Household", "unit", 40, 25, 6, 730, "Ambient", 1, 1, 1, {}),
]

ACCOUNTS = [
    ("1010", "Cash on hand (register + safe)", "Asset"),
    ("1020", "Bank current account", "Asset"),
    ("1110", "Card and Bit clearing", "Asset"),
    ("1300", "Inventory", "Asset"),
    ("1400", "VAT input", "Asset"),
    ("2100", "Supplier payable - Sapaki", "Liability"),
    ("2110", "Other vendors payable", "Liability"),
    ("2200", "VAT output", "Liability"),
    ("2210", "VAT payable to tax authority (settlement)", "Liability"),
    ("2300", "Salaries payable", "Liability"),
    ("3000", "Owner's equity", "Equity"),
    ("4000", "Sales", "Revenue"),
    ("5000", "Purchases - goods for resale", "Cost of sales"),
    ("5100", "Change in inventory", "Cost of sales"),
    ("6100", "Salaries (gross)", "Expense"),
    ("6200", "Rent", "Expense"),
    ("6210", "Municipal tax (arnona)", "Expense"),
    ("6220", "Electricity", "Expense"),
    ("6230", "Water", "Expense"),
    ("6240", "Insurance", "Expense"),
    ("6250", "POS software", "Expense"),
    ("6260", "Bookkeeping fees", "Expense"),
    ("6300", "Payment processing fees", "Expense"),
]

# expense id suffix, vendor id, category, account, net ILS, VAT applies, invoice date, due date, paid date (None = unpaid), vendor invoice no
EXPENSE_SPECS = [
    ("01", "V-RENT", "Rent November 2026", "6200", 20000, True, 1, 1, 1, "YP-2026-11"),
    ("02", "V-POS", "POS software subscription November", "6250", 200, True, 1, 2, 2, "KS-88011"),
    ("03", "V-INS", "Shop insurance November", "6240", 1000, True, 1, 2, 2, "SS-5511"),
    ("04", "V-MUNI", "Municipal tax (arnona) November", "6210", 4000, True, 1, 10, 10, "ARN-301122"),
    ("05", "V-WATER", "Water Oct 15 - Nov 11", "6230", 300, True, 12, 19, 19, "CW-77120"),
    ("06", "V-POWER", "Electricity Oct 15 - Nov 14", "6220", 3000, True, 18, 25, 25, "CP-440912"),
    ("07", "V-NILI", "Bookkeeping services November", "6260", 2000, True, 30, None, None, "NILI-1126"),
]

VENDORS = [
    ("SPK", "Sapaki Ltd", "ספקי בע\"מ", "Goods supplier (all 40 SKUs)", "End of month + 30 days", "Deliveries Mon & Thu 07:00 after orders Sun & Wed"),
    ("V-RENT", "Yeruham Properties Ltd", "ירוחם נכסים בע\"מ", "Landlord", "1st of month", "Monthly rent"),
    ("V-MUNI", "Tel Aviv-Yafo Municipality", "עיריית תל אביב-יפו", "Municipal tax (arnona)", "10th of month", "Bimonthly in reality; billed monthly here"),
    ("V-POWER", "City Power Co. (fictional)", "חברת חשמל עירונית (בדיוני)", "Electricity", "7 days", "Monthly bill"),
    ("V-WATER", "City Water Co. (fictional)", "תאגיד מים עירוני (בדיוני)", "Water", "7 days", "Monthly bill"),
    ("V-INS", "SafeShop Insurance (fictional)", "ספשופ ביטוח (בדיוני)", "Shop insurance", "Direct debit 2nd of month", "Monthly premium"),
    ("V-POS", "KupaSoft Ltd (fictional)", "קופהסופט (בדיוני)", "POS / cash register software", "Direct debit 2nd of month", "Monthly subscription"),
    ("V-NILI", "Nili - Bookkeeping Services", "נילי - הנהלת חשבונות", "External bookkeeper", "10th of next month", "Monthly fee; keeps journal, payroll, VAT report"),
    ("V-PSP", "PayLine Processing (fictional)", "פיילין סליקה (בדיוני)", "Card + Bit payment processing", "Direct debit last day of month", "0.7% of card + Bit sales, no VAT"),
]

EMPLOYEES = [
    ("E01", "George", "ג'ורג'", "Manager", "Monthly salary", "14000.00", "", "Sun-Thu 08:00-17:00", "Orders goods, deposits cash, pays bills, month-end count"),
    ("E02", "Matan", "מתן", "Permanent employee", "Hourly", "", "40.00", "Sun-Thu 07:00-23:00, Fri 07:00-15:00", "Opens/closes store, receives deliveries, restocks, cashier when Aviv is off, waste check, Z report"),
    ("E03", "Aviv", "אביב", "Employee (part-time)", "Hourly", "", "50.00", "Thu 15:00-23:00, Fri 07:00-15:00", "Cashier during his shifts, Z report at close of his shifts"),
]

# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------


def half_up_div(n: int, d: int) -> int:
    """Divide integers and round half away from zero."""
    if n < 0:
        return -half_up_div(-n, d)
    return (2 * n + d) // (2 * d)


def ceil_div(n: int, d: int) -> int:
    """Divide integers and round up (n >= 0)."""
    return -((-n) // d)


def money(agorot: int) -> str:
    """Format integer agorot as a 2-decimal ILS string."""
    sign = "-" if agorot < 0 else ""
    a = abs(agorot)
    return sign + str(a // 100) + "." + str(a % 100).zfill(2)


def qty_text(product: dict, base: int) -> str:
    """Format a base quantity (units, or grams for kg items) in the product's sale unit."""
    if product["unit"] == "kg":
        sign = "-" if base < 0 else ""
        b = abs(base)
        return sign + str(b // 1000) + "." + str(b % 1000).zfill(3)
    return str(base)


def value_of(product: dict, base: int) -> int:
    """Return the cost value (agorot) of a base quantity."""
    if product["unit"] == "kg":
        return half_up_div(product["cost"] * base, 1000)
    return product["cost"] * base


def ts(t: dt.datetime) -> str:
    """Format a timestamp."""
    return t.strftime("%Y-%m-%d %H:%M:%S")


def ds(d: dt.date) -> str:
    """Format a date."""
    return d.strftime("%Y-%m-%d")


def yymmdd(d: dt.date) -> str:
    """Return the compact date tag used inside document IDs."""
    return d.strftime("%y%m%d")


def day_type(d: dt.date) -> str:
    """Classify a date: SUN_WED (incl. Monday), THU, FRI or CLOSED (Saturday)."""
    wd = d.weekday()
    if wd == 3:
        return "THU"
    if wd == 4:
        return "FRI"
    if wd == 5:
        return "CLOSED"
    return "SUN_WED"


def is_bank_day(d: dt.date) -> bool:
    """Banks work Sun-Thu."""
    return d.weekday() in (6, 0, 1, 2, 3)


def next_bank_day(d: dt.date) -> dt.date:
    """Return the first bank day strictly after d."""
    n = d + dt.timedelta(days=1)
    while not is_bank_day(n):
        n = n + dt.timedelta(days=1)
    return n


def next_open_day(d: dt.date) -> dt.date:
    """Return the first store-open day strictly after d."""
    n = d + dt.timedelta(days=1)
    while day_type(n) == "CLOSED":
        n = n + dt.timedelta(days=1)
    return n


def open_close(d: dt.date) -> tuple:
    """Return the opening and closing datetimes for a date."""
    start = dt.datetime(d.year, d.month, d.day, 7, 0, 0)
    if day_type(d) == "FRI":
        end = dt.datetime(d.year, d.month, d.day, 15, 0, 0)
    else:
        end = dt.datetime(d.year, d.month, d.day, 23, 0, 0)
    return start, end


def at(d: dt.date, hh: int, mm: int, ss: int = 0) -> dt.datetime:
    """Build a datetime on date d."""
    return dt.datetime(d.year, d.month, d.day, hh, mm, ss)


def ean13(body12: str) -> str:
    """Append the EAN-13 check digit."""
    total = 0
    i = 0
    for ch in body12:
        weight = 1 if i % 2 == 0 else 3
        total = total + int(ch) * weight
        i = i + 1
    check = (10 - total % 10) % 10
    return body12 + str(check)


def write_csv(path: str, header: list, rows: list) -> int:
    """Write a UTF-8-with-BOM CSV and return the number of data rows."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(header)
        for r in rows:
            w.writerow(r)
    return len(rows)


def weighted_pick(rng: random.Random, keys: list, weights: list) -> object:
    """Pick one key by weight using a single uniform draw."""
    total = 0.0
    for w in weights:
        total = total + w
    x = rng.random() * total
    acc = 0.0
    i = 0
    for w in weights:
        acc = acc + w
        if x < acc:
            return keys[i]
        i = i + 1
    return keys[len(keys) - 1]


# ---------------------------------------------------------------------------
# Products and demand model
# ---------------------------------------------------------------------------


def build_products() -> list:
    """Turn PRODUCT_SPECS into product dicts (money in agorot, quantities in base units)."""
    products = []
    idx = 1
    for spec in PRODUCT_SPECS:
        (sku, en, he, cat, unit, price, cost, case, life, storage, weight, qa, qb, mults) = spec
        p = {
            "sku": sku, "name_en": en, "name_he": he, "category": cat, "unit": unit,
            "price": price * 100, "cost": cost * 100, "case_size": case,
            "case_base": case * 1000 if unit == "kg" else case,
            "life": life, "storage": storage, "weight": float(weight),
            "qmin": qa, "qmax": qb, "mults": mults,
            "barcode": ean13("72900000" + str(idx).zfill(4)),
        }
        products.append(p)
        idx = idx + 1
    return products


def day_weight(p: dict, dtype: str) -> float:
    """Return the popularity weight of a product on a given day type."""
    m = 1.0
    if dtype in p["mults"]:
        m = p["mults"][dtype]
    return p["weight"] * m


def draw_basket(rng: random.Random, products: list, dtype: str) -> list:
    """Draw a basket: 1-8 distinct products (weighted, no repeats) with requested base quantities."""
    k = rng.randint(1, 8)
    remaining = []
    weights = []
    for p in products:
        remaining.append(p)
        weights.append(day_weight(p, dtype))
    basket = []
    n = 0
    while n < k:
        chosen = weighted_pick(rng, list(range(len(remaining))), weights)
        p = remaining[chosen]
        q = rng.randint(p["qmin"], p["qmax"])
        basket.append((p, q))
        del remaining[chosen]
        del weights[chosen]
        n = n + 1
    return basket


def build_demand_model(products: list) -> dict:
    """Estimate expected requested base quantity per customer per day type by Monte Carlo."""
    model = {}
    for dtype in ("SUN_WED", "THU", "FRI"):
        rng = random.Random(DEMAND_MODEL_SEED)
        totals = {}
        for p in products:
            totals[p["sku"]] = 0
        i = 0
        while i < MC_BASKETS:
            for item in draw_basket(rng, products, dtype):
                totals[item[0]["sku"]] = totals[item[0]["sku"]] + item[1]
            i = i + 1
        per_customer = {}
        for p in products:
            per_customer[p["sku"]] = totals[p["sku"]] / MC_BASKETS
        model[dtype] = per_customer
    return model


def set_manager_levels(products: list, model: dict) -> None:
    """Set par level (~4 weekday days, rounded up to case), shelf capacity and opening qty."""
    for p in products:
        weekday_daily = model["SUN_WED"][p["sku"]] * DAY_CUSTOMERS["SUN_WED"]
        p["weekday_daily"] = weekday_daily
        p["par_base"] = ceil_div(int(round(PAR_DAYS * weekday_daily)), p["case_base"]) * p["case_base"]
        step = 5000 if p["unit"] == "kg" else 5
        cap = ceil_div(int(round(weekday_daily)), step) * step
        if cap < step:
            cap = step
        p["cap_base"] = cap
        unit_step = 1000 if p["unit"] == "kg" else 1
        p["opening_base"] = ceil_div(int(round(OPENING_STOCK_DAYS * weekday_daily)), unit_step) * unit_step


# ---------------------------------------------------------------------------
# Stock state: lots per location, FIFO by expiry
# ---------------------------------------------------------------------------


class Stock:
    """Physical stock in WAREHOUSE and SHELF as lots [lot_id, expiry_date, qty_base]."""

    def __init__(self, products: list) -> None:
        self.lots = {"WAREHOUSE": {}, "SHELF": {}}
        self.book = {"WAREHOUSE": {}, "SHELF": {}}
        for p in products:
            for loc in ("WAREHOUSE", "SHELF"):
                self.lots[loc][p["sku"]] = []
                self.book[loc][p["sku"]] = 0

    def total(self, loc: str, sku: str) -> int:
        """Return the actual quantity of a SKU at a location."""
        s = 0
        for lot in self.lots[loc][sku]:
            s = s + lot[2]
        return s

    def add(self, loc: str, sku: str, lot_id: str, expiry: dt.date, qty: int) -> None:
        """Add quantity to a lot (merge when the lot already exists) and keep FIFO order."""
        for lot in self.lots[loc][sku]:
            if lot[0] == lot_id:
                lot[2] = lot[2] + qty
                return
        self.lots[loc][sku].append([lot_id, expiry, qty])
        self.lots[loc][sku].sort(key=lambda x: (x[1], x[0]))

    def take(self, loc: str, sku: str, qty: int) -> list:
        """Remove up to qty FIFO (earliest expiry first); return [(lot_id, expiry, taken)]."""
        taken = []
        need = qty
        keep = []
        for lot in self.lots[loc][sku]:
            if need > 0 and lot[2] > 0:
                q = lot[2] if lot[2] <= need else need
                lot[2] = lot[2] - q
                need = need - q
                taken.append((lot[0], lot[1], q))
            if lot[2] > 0:
                keep.append(lot)
        self.lots[loc][sku] = keep
        return taken

    def remove_expired(self, loc: str, sku: str, before: dt.date) -> list:
        """Remove lots whose expiry date is earlier than 'before'; return removed lots."""
        removed = []
        keep = []
        for lot in self.lots[loc][sku]:
            if lot[1] < before and lot[2] > 0:
                removed.append((lot[0], lot[1], lot[2]))
            else:
                keep.append(lot)
        self.lots[loc][sku] = keep
        return removed


# ---------------------------------------------------------------------------
# Simulation
# ---------------------------------------------------------------------------


class Sim:
    """Hold all generated records."""

    def __init__(self, products: list) -> None:
        self.products = products
        self.by_sku = {}
        for p in products:
            self.by_sku[p["sku"]] = p
        self.rng = random.Random(SEED)
        self.stock = Stock(products)
        self.movements = []        # [datetime, sku, location, lot_id, type, qty_base, doc_ref, note]
        self.receipts = []
        self.receipt_lines = []
        self.z_reports = []
        self.pos = []
        self.po_lines = []
        self.dn_lines = []
        self.invoices = []
        self.invoice_lines = []
        self.waste = []
        self.count_rows = []
        self.timesheets = []
        self.payroll = []
        self.expenses = []
        self.deposits = []
        self.bank = []             # [datetime, description, reference, amount(+in/-out)]
        self.journal = []          # [datetime, description, lines]
        self.activity = []         # [datetime, actor, action, details, doc_ref]
        self.lost = []
        self.shrink = []
        self.opening_stock_rows = []
        self.receipt_seq = 0
        self.customer_seq = 0
        self.cash_since_deposit = OB_UNDEPOSITED_CASH
        self.z_since_deposit = ["OB-03"]
        self.pending_po = None
        self.month_card_bit = 0
        self.daily_stats = []

    # --- bookkeeping helpers -------------------------------------------------

    def move(self, t: dt.datetime, sku: str, loc: str, lot_id: str, mtype: str, qty: int, doc: str, note: str = "") -> None:
        """Record a documented stock movement and update the book quantity."""
        self.movements.append([t, sku, loc, lot_id, mtype, qty, doc, note])
        self.stock.book[loc][sku] = self.stock.book[loc][sku] + qty

    def log(self, t: dt.datetime, actor: str, action: str, details: str, doc: str) -> None:
        """Append an activity log row."""
        self.activity.append([t, actor, action, details, doc])

    def je(self, t: dt.datetime, desc: str, lines: list) -> None:
        """Append a journal entry; lines are (account, debit, credit, source_doc)."""
        self.journal.append([t, desc, lines])

    def bank_tx(self, t: dt.datetime, desc: str, ref: str, amount: int) -> None:
        """Append a bank statement transaction (+ money in, - money out)."""
        self.bank.append([t, desc, ref, amount])

    # --- opening -----------------------------------------------------------

    def opening(self) -> None:
        """Create opening stock lots (last October delivery: Thu Oct 29)."""
        oct29 = dt.date(2026, 10, 29)
        for p in self.products:
            total = p["opening_base"]
            shelf = total if total <= p["cap_base"] else p["cap_base"]
            wh = total - shelf
            lot_id = "L-" + yymmdd(oct29) + "-" + p["sku"]
            expiry = oct29 + dt.timedelta(days=p["life"])
            for loc, q in (("SHELF", shelf), ("WAREHOUSE", wh)):
                if q > 0:
                    self.stock.add(loc, p["sku"], lot_id, expiry, q)
                    self.stock.book[loc][p["sku"]] = self.stock.book[loc][p["sku"]] + q
                    self.opening_stock_rows.append([p, loc, lot_id, expiry, q])

    # --- daily events --------------------------------------------------------

    def customer_times(self, d: dt.date) -> list:
        """Draw sorted, strictly increasing customer checkout times for the day."""
        dtype = day_type(d)
        base = DAY_CUSTOMERS[dtype]
        n = int(round(base * self.rng.uniform(1 - CUSTOMER_JITTER, 1 + CUSTOMER_JITTER)))
        profile = HOURLY_FRIDAY if dtype == "FRI" else HOURLY_WEEKDAY
        hours = []
        weights = []
        for h in profile:
            hours.append(h)
            weights.append(profile[h])
        last_hour = hours[len(hours) - 1]
        secs = []
        i = 0
        while i < n:
            h = weighted_pick(self.rng, hours, weights)
            limit = 2699 if h == last_hour else 3599   # last customers by close - 15 min
            secs.append(h * 3600 + self.rng.randint(0, limit))
            i = i + 1
        secs.sort()
        out = []
        prev = -1
        for s in secs:
            if s <= prev:
                s = prev + 1
            out.append(at(d, 0, 0) + dt.timedelta(seconds=s))
            prev = s
        return out

    def cashier_at(self, t: dt.datetime) -> str:
        """Aviv is cashier on Thu 15:00-23:00 and all Friday; Matan otherwise."""
        dtype = day_type(t.date())
        if dtype == "FRI":
            return "Aviv"
        if dtype == "THU" and t.hour >= 15:
            return "Aviv"
        return "Matan"

    def do_delivery(self, d: dt.date, t: dt.datetime) -> None:
        """Receive the pending PO into the warehouse; supplier may short-ship lines."""
        po = self.pending_po
        if po is None:
            return
        n = po["n"]
        dn_id = "DN-SPK-" + MONTH_TAG + "-" + str(n).zfill(2)
        inv_id = "INV-SPK-" + MONTH_TAG + "-" + str(n).zfill(2)
        inv_net = 0
        inv_line_no = 0
        line_no = 0
        for pl in po["lines"]:
            p = pl["p"]
            ordered = pl["qty"]
            delivered = ordered
            cases = ordered // p["case_base"]
            if self.rng.random() < SHORT_SHIP_PROB:
                short_cases = self.rng.randint(1, cases)
                delivered = (cases - short_cases) * p["case_base"]
            line_no = line_no + 1
            lot_id = ""
            expiry = ""
            if delivered > 0:
                lot_id = "L-" + yymmdd(d) + "-" + p["sku"]
                exp_date = d + dt.timedelta(days=p["life"])
                expiry = ds(exp_date)
                self.stock.add("WAREHOUSE", p["sku"], lot_id, exp_date, delivered)
                self.move(t, p["sku"], "WAREHOUSE", lot_id, "DELIVERY", delivered, dn_id)
                inv_line_no = inv_line_no + 1
                line_net = value_of(p, delivered)
                inv_net = inv_net + line_net
                self.invoice_lines.append([inv_id, inv_line_no, p, delivered, line_net])
            self.dn_lines.append([dn_id, d, t, po["id"], line_no, p, ordered, delivered, lot_id, expiry])
        vat = half_up_div(inv_net * VAT_PCT, 100)
        due = dt.date(2026, 12, 30)
        self.invoices.append([inv_id, d, dn_id, po["id"], inv_net, vat, inv_net + vat, due])
        self.log(t, "Matan", "DELIVERY_RECEIVED", "Sapaki delivery received into WAREHOUSE (" + str(line_no) + " lines)", dn_id + ";" + po["id"])
        self.log(t + dt.timedelta(minutes=5), "Matan", "SUPPLIER_INVOICE_RECEIVED", "Invoice handed over with the delivery, filed for Nili", inv_id)
        self.je(t, "Sapaki invoice " + inv_id, [("5000", inv_net, 0, inv_id), ("1400", vat, 0, inv_id), ("2100", 0, inv_net + vat, inv_id)])
        self.pending_po = None

    def do_restock(self, d: dt.date, t: dt.datetime, n: int, who: str) -> None:
        """Move stock WAREHOUSE -> SHELF up to shelf capacity, FIFO by expiry."""
        doc = "RST-" + yymmdd(d) + "-" + str(n)
        moved_lines = 0
        for p in self.products:
            sku = p["sku"]
            need = p["cap_base"] - self.stock.total("SHELF", sku)
            if need <= 0:
                continue
            for lot_id, expiry, q in self.stock.take("WAREHOUSE", sku, need):
                self.stock.add("SHELF", sku, lot_id, expiry, q)
                self.move(t, sku, "WAREHOUSE", lot_id, "TRANSFER_OUT", -q, doc)
                self.move(t, sku, "SHELF", lot_id, "TRANSFER_IN", q, doc)
                moved_lines = moved_lines + 1
        if moved_lines > 0:
            self.log(t, who, "RESTOCK", "Shelves refilled from warehouse (" + str(moved_lines) + " lot moves)", doc)
        else:
            self.log(t, who, "RESTOCK", "Restock round: nothing to move", "")

    def do_order(self, d: dt.date, t: dt.datetime, n: int) -> None:
        """George orders (par - on hand) rounded up to case size for next-morning delivery."""
        po_id = "PO-" + MONTH_TAG + "-" + str(n).zfill(2)
        lines = []
        total = 0
        line_no = 0
        for p in self.products:
            on_hand = self.stock.total("SHELF", p["sku"]) + self.stock.total("WAREHOUSE", p["sku"])
            gap = p["par_base"] - on_hand
            if gap <= 0:
                continue
            qty = ceil_div(gap, p["case_base"]) * p["case_base"]
            line_no = line_no + 1
            lines.append({"p": p, "qty": qty, "line": line_no, "on_hand": on_hand})
            total = total + value_of(p, qty)
        delivery = d + dt.timedelta(days=1)
        self.pos.append([po_id, d, t, delivery, len(lines), total])
        for ln in lines:
            self.po_lines.append([po_id, ln["line"], ln["p"], ln["on_hand"], ln["qty"]])
        self.pending_po = {"id": po_id, "n": n, "lines": lines}
        self.log(t, "George", "PURCHASE_ORDER_SENT", "Order to Sapaki by par-level rule (" + str(len(lines)) + " lines)", po_id)

    def do_deposit(self, d: dt.date, t: dt.datetime, n: int) -> None:
        """George deposits all cash above the float, as counted at the last close."""
        dep_id = "DEP-" + MONTH_TAG + "-" + str(n).zfill(2)
        amount = self.cash_since_deposit
        covers = ";".join(self.z_since_deposit)
        self.deposits.append([dep_id, d, t, amount, covers])
        self.bank_tx(t, "Cash deposit " + dep_id, dep_id, amount)
        self.je(t, "Cash deposit to bank " + dep_id, [("1020", amount, 0, dep_id), ("1010", 0, amount, dep_id)])
        self.log(t, "George", "CASH_DEPOSIT", "Cash above 500 ILS float deposited at the bank", dep_id)
        self.cash_since_deposit = 0
        self.z_since_deposit = []

    def do_customer(self, d: dt.date, t: dt.datetime, day_lines: dict, day_tot: dict) -> None:
        """Serve one customer from the SHELF; record unmet demand only in ground truth."""
        dtype = day_type(d)
        self.customer_seq = self.customer_seq + 1
        basket = draw_basket(self.rng, self.products, dtype)
        sold_lines = []
        lost_lines = []
        for p, requested in basket:
            avail = self.stock.total("SHELF", p["sku"])
            sold = requested if requested <= avail else avail
            if sold > 0:
                self.stock.take("SHELF", p["sku"], sold)
                sold_lines.append((p, sold))
            if requested - sold > 0:
                lost_lines.append((p, requested, sold))
        method = weighted_pick(self.rng, PAY_METHODS, PAY_WEIGHTS)
        rid = ""
        if len(sold_lines) > 0:
            self.receipt_seq = self.receipt_seq + 1
            rid = "R-" + MONTH_TAG + "-" + str(self.receipt_seq).zfill(6)
            total = 0
            ln = 0
            for p, q in sold_lines:
                ln = ln + 1
                if p["unit"] == "kg":
                    lt = half_up_div(p["price"] * q, 1000)
                else:
                    lt = p["price"] * q
                total = total + lt
                self.receipt_lines.append([rid, ln, p, q, lt])
                day_lines[p["sku"]] = day_lines.get(p["sku"], 0) + q
            vat = half_up_div(total * VAT_PCT, 100 + VAT_PCT)
            self.receipts.append([rid, t, self.cashier_at(t), method, ln, total, vat])
            day_tot["n"] = day_tot["n"] + 1
            day_tot["gross"] = day_tot["gross"] + total
            day_tot["vat"] = day_tot["vat"] + vat
            day_tot["lines"] = day_tot["lines"] + ln
            day_tot[method] = day_tot[method] + total
            if day_tot["first"] == "":
                day_tot["first"] = rid
            day_tot["last"] = rid
        for p, requested, sold in lost_lines:
            lost_q = requested - sold
            if p["unit"] == "kg":
                lost_v = half_up_div(p["price"] * lost_q, 1000)
            else:
                lost_v = p["price"] * lost_q
            self.lost.append([t, self.customer_seq, rid, p, requested, sold, lost_q, lost_v])

    def do_shrink(self, t: dt.datetime) -> None:
        """One unit silently disappears from the shelf (ground truth only)."""
        sku = THEFT_PRONE[self.rng.randint(0, len(THEFT_PRONE) - 1)]
        if self.stock.total("SHELF", sku) <= 0:
            return
        taken = self.stock.take("SHELF", sku, 1)
        p = self.by_sku[sku]
        self.shrink.append([t, p, taken[0][0], 1, value_of(p, 1)])

    def do_waste(self, d: dt.date, t: dt.datetime, who: str) -> None:
        """Remove lots that will be expired by the next opening day and log them."""
        before = next_open_day(d)
        wst = "WST-" + yymmdd(d)
        count = 0
        for p in self.products:
            for loc in ("SHELF", "WAREHOUSE"):
                for lot_id, expiry, q in self.stock.remove_expired(loc, p["sku"], before):
                    count = count + 1
                    self.move(t, p["sku"], loc, lot_id, "WASTE", -q, wst)
                    self.waste.append([wst, d, t, p, lot_id, loc, q, expiry, value_of(p, q), who])
        if count > 0:
            self.log(t, who, "WASTE_CHECK", "Expired lots removed and logged (" + str(count) + " lines)", wst)
        else:
            self.log(t, who, "WASTE_CHECK", "Expiry check: nothing expired", "")

    def do_z(self, d: dt.date, t: dt.datetime, zn: int, who: str, day_lines: dict, day_tot: dict) -> str:
        """Close the register: Z report, aggregated sale movements, sales journal entry."""
        z_id = "Z-" + MONTH_TAG + "-" + str(zn).zfill(2)
        net = day_tot["gross"] - day_tot["vat"]
        self.z_reports.append([z_id, d, open_close(d)[0], t, day_tot["first"], day_tot["last"], day_tot["n"], day_tot["lines"],
                               day_tot["gross"], day_tot["vat"], net, day_tot["CASH"], day_tot["CARD"], day_tot["BIT"], who])
        for p in self.products:
            q = day_lines.get(p["sku"], 0)
            if q > 0:
                self.move(t, p["sku"], "SHELF", "", "SALE", -q, z_id, "Daily sales total from POS")
        card_bit = day_tot["CARD"] + day_tot["BIT"]
        self.je(t, "Daily sales " + z_id, [("1010", day_tot["CASH"], 0, z_id), ("1110", card_bit, 0, z_id),
                                            ("4000", 0, net, z_id), ("2200", 0, day_tot["vat"], z_id)])
        self.cash_since_deposit = self.cash_since_deposit + day_tot["CASH"]
        self.z_since_deposit.append(z_id)
        self.month_card_bit = self.month_card_bit + card_bit
        settle = next_bank_day(d)
        if settle.month == MONTH:
            st = at(settle, 6, 0)
            self.bank_tx(st, "Card & Bit settlement for " + z_id, z_id, card_bit)
            self.je(st, "Card & Bit settlement " + z_id, [("1020", card_bit, 0, z_id), ("1110", 0, card_bit, z_id)])
        self.log(t, who, "Z_REPORT", "Register closed, Z report printed (" + str(day_tot["n"]) + " receipts)", z_id)
        return z_id

    def timesheet(self, d: dt.date, emp: str, start: dt.datetime, end: dt.datetime, role: str, note: str) -> None:
        """Record one timesheet row and its shift start/end log lines."""
        tid = "TS-" + MONTH_TAG + "-" + str(len(self.timesheets) + 1).zfill(3)
        hours_min = int((end - start).total_seconds() // 60)
        self.timesheets.append([tid, d, emp, start, end, hours_min, role, note])
        self.log(start, emp, "SHIFT_START", role, tid)
        self.log(end, emp, "SHIFT_END", role, tid)

    def run(self) -> None:
        """Simulate every day of the month."""
        self.opening()
        zn = 0
        po_n = 0
        dep_n = 0
        d = dt.date(YEAR, MONTH, 1)
        last = dt.date(YEAR, MONTH, 30)
        while d <= last:
            dtype = day_type(d)
            if dtype == "CLOSED":
                d = d + dt.timedelta(days=1)
                continue
            opn, cls = open_close(d)
            wd = d.weekday()
            events = []
            # (time, priority, kind, payload)
            if wd in (0, 3):
                events.append((at(d, 7, 0), 1, "DELIVERY", None))
            events.append((at(d, 7, 10), 2, "RESTOCK", 1))
            if dtype == "FRI":
                events.append((at(d, 11, 0), 2, "RESTOCK", 2))
            else:
                events.append((at(d, 15, 0), 2, "RESTOCK", 2))
            if wd in (6, 2):
                events.append((at(d, 8, 30), 3, "ORDER", None))
                events.append((at(d, 9, 0), 3, "DEPOSIT", None))
            if self.rng.random() < SHRINK_PROB_PER_DAY:
                span = int((cls - opn).total_seconds()) - 7200
                events.append((opn + dt.timedelta(seconds=3600 + self.rng.randint(0, span)), 4, "SHRINK", None))
            for t in self.customer_times(d):
                events.append((t, 5, "CUSTOMER", None))
            events.append((cls - dt.timedelta(minutes=10), 6, "WASTE", None))
            events.append((cls - dt.timedelta(minutes=5), 7, "Z", None))
            events.sort(key=lambda e: (e[0], e[1]))

            closer = "Aviv" if dtype in ("THU", "FRI") else "Matan"
            # Staff shifts
            self.log(opn, "Matan", "STORE_OPEN", "Store opened, register float 500.00 ILS checked", "")
            if dtype == "FRI":
                self.timesheet(d, "Matan", opn, cls, "Stock / receiving", "")
                self.timesheet(d, "Aviv", opn, cls, "Cashier", "")
            else:
                m_end = cls
                if d == last:
                    m_end = at(d, 23, 0) + dt.timedelta(hours=1)
                role = "Cashier + stock" if dtype == "SUN_WED" else "Cashier until 15:00, then stock"
                self.timesheet(d, "Matan", opn, m_end, role, "Month-end stock count 23:00-24:00" if d == last else "")
                g_end = at(d, 17, 0)
                if d == last:
                    g_end = at(d, 23, 0) + dt.timedelta(hours=1)
                self.timesheet(d, "George", at(d, 8, 0), g_end, "Manager", "Stayed for month-end stock count" if d == last else "")
                if dtype == "THU":
                    self.timesheet(d, "Aviv", at(d, 15, 0), cls, "Cashier", "")

            day_lines = {}
            day_tot = {"n": 0, "gross": 0, "vat": 0, "lines": 0, "CASH": 0, "CARD": 0, "BIT": 0, "first": "", "last": ""}
            z_id = ""
            for e in events:
                t = e[0]
                kind = e[2]
                if kind == "DELIVERY":
                    self.do_delivery(d, t)
                elif kind == "RESTOCK":
                    who = "Matan"
                    if e[3] == 2 and dtype == "SUN_WED":
                        who = "George"
                    self.do_restock(d, t, e[3], who)
                elif kind == "ORDER":
                    po_n = po_n + 1
                    self.do_order(d, t, po_n)
                elif kind == "DEPOSIT":
                    dep_n = dep_n + 1
                    self.do_deposit(d, t, dep_n)
                elif kind == "SHRINK":
                    self.do_shrink(t)
                elif kind == "CUSTOMER":
                    self.do_customer(d, t, day_lines, day_tot)
                elif kind == "WASTE":
                    self.do_waste(d, t, "Matan")
                elif kind == "Z":
                    zn = zn + 1
                    z_id = self.do_z(d, t, zn, closer, day_lines, day_tot)
            self.log(cls, "Matan", "STORE_CLOSE", "Store closed and locked", z_id)
            self.daily_stats.append([d, day_tot["n"], day_tot["gross"]])
            if d == last:
                self.stock_count(d)
            d = d + dt.timedelta(days=1)

    def stock_count(self, d: dt.date) -> None:
        """Month-end physical count; post differences as adjustments."""
        t0 = at(d, 23, 0)
        t1 = at(d, 23, 45)
        self.log(t0, "George", "STOCK_COUNT_START", "Month-end physical count with Matan (shelf + warehouse)", "")
        for p in self.products:
            for loc in ("SHELF", "WAREHOUSE"):
                counted = self.stock.total(loc, p["sku"])
                book = self.stock.book[loc][p["sku"]]
                diff = counted - book
                if diff != 0:
                    self.move(t1, p["sku"], loc, "", "COUNT_ADJ", diff, "CNT-" + MONTH_TAG, "Count difference")
                self.count_rows.append([p, loc, book, counted, diff])
        self.log(t1, "George", "STOCK_COUNT_DONE", "Count sheet signed; differences posted as stock adjustments", "CNT-" + MONTH_TAG)


# ---------------------------------------------------------------------------
# Finance (non-sales) events and month end
# ---------------------------------------------------------------------------


def finance(sim: Sim) -> dict:
    """Add opening balances, expenses, payments, payroll, VAT and inventory valuation."""
    nov1 = dt.date(2026, 11, 1)
    t_open = dt.datetime(2026, 11, 1, 0, 0, 0)
    out = {}

    # Opening inventory value
    inv_open = 0
    for p, loc, lot_id, expiry, q in sim.opening_stock_rows:
        inv_open = inv_open + value_of(p, q)
    out["inv_open"] = inv_open

    # October payroll (same rules, October 2026: 21 Sun-Thu days, 5 Fridays, 10 Aviv shifts)
    oct_salaries = GEORGE_MONTHLY + (21 * 16 + 5 * 8) * MATAN_RATE + 10 * 8 * AVIV_RATE
    out["oct_salaries"] = oct_salaries

    ob = [
        ["OB-01", "1020", "Bank balance (bank statement Oct 31)", OB_BANK, 0, "Bank statement"],
        ["OB-02", "1010", "Register float", FLOAT_AGOROT, 0, "Stays in register"],
        ["OB-03", "1010", "Undeposited October cash (Z reports Oct 28-30)", OB_UNDEPOSITED_CASH, 0, "DEP-" + MONTH_TAG + "-01"],
        ["OB-04", "1110", "Card & Bit clearing - sales Thu Oct 29", OB_CARD_CLEARING_THU, 0, "Bank credit Nov 1"],
        ["OB-05", "1110", "Card & Bit clearing - sales Fri Oct 30", OB_CARD_CLEARING_FRI, 0, "Bank credit Nov 1"],
        ["OB-06", "1300", "Inventory at cost (opening_stock.csv)", inv_open, 0, "Month-end valuation"],
        ["OB-07", "2100", "Sapaki payable - October invoices (EOM+30, due Nov 30)", 0, OB_SUPPLIER_PAYABLE_OCT, "Bank payment Nov 30"],
        ["OB-08", "2300", "October salaries payable (paid Nov 9)", 0, oct_salaries, "Bank payment Nov 9"],
        ["OB-09", "2210", "October VAT payable (due Nov 15)", 0, OB_VAT_PAYABLE_OCT, "Bank payment Nov 15"],
    ]
    dr = 0
    cr = 0
    for r in ob:
        dr = dr + r[3]
        cr = cr + r[4]
    equity = dr - cr
    if equity >= 0:
        ob.append(["OB-10", "3000", "Owner's equity (balancing figure)", 0, equity, ""])
    else:
        ob.append(["OB-10", "3000", "Owner's equity (balancing figure, negative)", -equity, 0, ""])
    out["ob"] = ob
    lines = []
    for r in ob:
        lines.append((r[1], r[3], r[4], r[0]))
    sim.je(t_open, "Opening balances November 2026", lines)

    # October card clearing settles on the first bank day of November
    sim.bank_tx(at(nov1, 6, 0), "Card & Bit settlement for Oct 29 sales", "OB-04", OB_CARD_CLEARING_THU)
    sim.je(at(nov1, 6, 0), "Card & Bit settlement (October)", [("1020", OB_CARD_CLEARING_THU, 0, "OB-04"), ("1110", 0, OB_CARD_CLEARING_THU, "OB-04")])
    sim.bank_tx(at(nov1, 6, 0), "Card & Bit settlement for Oct 30 sales", "OB-05", OB_CARD_CLEARING_FRI)
    sim.je(at(nov1, 6, 0), "Card & Bit settlement (October)", [("1020", OB_CARD_CLEARING_FRI, 0, "OB-05"), ("1110", 0, OB_CARD_CLEARING_FRI, "OB-05")])

    # Fixed monthly expenses
    vendor_names = {}
    for v in VENDORS:
        vendor_names[v[0]] = v[1]
    for spec in EXPENSE_SPECS:
        (suffix, vid, desc, acct, net_ils, has_vat, inv_day, due_day, paid_day, vno) = spec
        exp_id = "EXP-" + MONTH_TAG + "-" + suffix
        net = net_ils * 100
        vat = half_up_div(net * VAT_PCT, 100) if has_vat else 0
        inv_date = dt.date(2026, 11, inv_day)
        due = dt.date(2026, 11, due_day) if due_day is not None else dt.date(2026, 12, 10)
        paid = dt.date(2026, 11, paid_day) if paid_day is not None else None
        t_inv = at(inv_date, 10, 0) if vid != "V-NILI" else at(inv_date, 18, 0)
        sim.expenses.append([exp_id, vid, vno, desc, acct, inv_date, due, net, vat, net + vat, paid])
        sim.je(t_inv, "Invoice " + vendor_names[vid] + " " + vno, [(acct, net, 0, exp_id), ("1400", vat, 0, exp_id), ("2110", 0, net + vat, exp_id)])
        sim.log(t_inv, "George", "EXPENSE_INVOICE_RECEIVED", vendor_names[vid] + ": " + desc, exp_id)
        if paid is not None:
            t_pay = at(paid, 10, 30)
            sim.bank_tx(t_pay, "Payment " + vendor_names[vid] + " " + vno, exp_id, -(net + vat))
            sim.je(t_pay, "Payment " + vendor_names[vid] + " " + vno, [("2110", net + vat, 0, exp_id), ("1020", 0, net + vat, exp_id)])
            sim.log(t_pay, "George", "PAYMENT_SENT", "Bank transfer / direct debit to " + vendor_names[vid], exp_id)

    # Payment processing fee (0.7% of November card + Bit sales, no VAT)
    nov30 = dt.date(2026, 11, 30)
    fee = half_up_div(sim.month_card_bit * FEE_BASIS_POINTS, 10000)
    fee_id = "EXP-" + MONTH_TAG + "-08"
    sim.expenses.append([fee_id, "V-PSP", "PL-2611", "Processing fee 0.7% of November card + Bit sales", "6300", nov30, nov30, fee, 0, fee, nov30])
    t_fee = at(nov30, 12, 0)
    sim.je(t_fee, "PayLine processing fee November", [("6300", fee, 0, fee_id), ("2110", 0, fee, fee_id)])
    sim.bank_tx(t_fee, "PayLine processing fee November", fee_id, -fee)
    sim.je(t_fee, "PayLine fee direct debit", [("2110", fee, 0, fee_id), ("1020", 0, fee, fee_id)])
    sim.log(t_fee, "George", "EXPENSE_INVOICE_RECEIVED", "PayLine monthly fee statement (direct debit)", fee_id)
    out["fee"] = fee

    # October liabilities paid in November
    t = at(dt.date(2026, 11, 9), 10, 0)
    sim.bank_tx(t, "Salaries October 2026", "OB-08", -oct_salaries)
    sim.je(t, "Pay October salaries", [("2300", oct_salaries, 0, "OB-08"), ("1020", 0, oct_salaries, "OB-08")])
    sim.log(t, "George", "PAYMENT_SENT", "October salaries transferred (prepared by Nili)", "OB-08")
    t = at(dt.date(2026, 11, 15), 10, 0)
    sim.bank_tx(t, "VAT October 2026", "OB-09", -OB_VAT_PAYABLE_OCT)
    sim.je(t, "Pay October VAT", [("2210", OB_VAT_PAYABLE_OCT, 0, "OB-09"), ("1020", 0, OB_VAT_PAYABLE_OCT, "OB-09")])
    sim.log(t, "George", "PAYMENT_SENT", "October VAT paid (report prepared by Nili)", "OB-09")
    t = at(nov30, 10, 0)
    sim.bank_tx(t, "Sapaki - October invoices (EOM+30)", "OB-07", -OB_SUPPLIER_PAYABLE_OCT)
    sim.je(t, "Pay Sapaki October invoices", [("2100", OB_SUPPLIER_PAYABLE_OCT, 0, "OB-07"), ("1020", 0, OB_SUPPLIER_PAYABLE_OCT, "OB-07")])
    sim.log(t, "George", "PAYMENT_SENT", "Sapaki October balance paid by bank transfer", "OB-07")

    # November payroll (gross only)
    hours = {"George": 0, "Matan": 0, "Aviv": 0}
    for row in sim.timesheets:
        hours[row[2]] = hours[row[2]] + row[5]
    matan_gross = half_up_div(hours["Matan"] * MATAN_RATE, 60)
    aviv_gross = half_up_div(hours["Aviv"] * AVIV_RATE, 60)
    sim.payroll = [
        ["PAY-" + MONTH_TAG, "E01", "George", "Monthly salary", hours["George"], "", GEORGE_MONTHLY],
        ["PAY-" + MONTH_TAG, "E02", "Matan", "Hourly", hours["Matan"], MATAN_RATE, matan_gross],
        ["PAY-" + MONTH_TAG, "E03", "Aviv", "Hourly", hours["Aviv"], AVIV_RATE, aviv_gross],
    ]
    payroll_total = GEORGE_MONTHLY + matan_gross + aviv_gross
    out["payroll"] = payroll_total
    t = at(nov30, 23, 59, 0)
    sim.je(t, "Accrue November salaries (pay date Dec 9)", [("6100", payroll_total, 0, "PAY-" + MONTH_TAG), ("2300", 0, payroll_total, "PAY-" + MONTH_TAG)])
    sim.log(dt.datetime(2026, 12, 1, 10, 0), "Nili", "PAYROLL_PREPARED", "November payroll from timesheets (gross only), pay date Dec 9", "PAY-" + MONTH_TAG)

    # Inventory valuation from the count
    inv_close = 0
    for p, loc, book, counted, diff in sim.count_rows:
        inv_close = inv_close + value_of(p, counted)
    out["inv_close"] = inv_close
    change = inv_close - inv_open
    t = at(nov30, 23, 59, 30)
    if change >= 0:
        sim.je(t, "Month-end inventory valuation (count CNT-" + MONTH_TAG + ")", [("1300", change, 0, "CNT-" + MONTH_TAG), ("5100", 0, change, "CNT-" + MONTH_TAG)])
    else:
        sim.je(t, "Month-end inventory valuation (count CNT-" + MONTH_TAG + ")", [("5100", -change, 0, "CNT-" + MONTH_TAG), ("1300", 0, -change, "CNT-" + MONTH_TAG)])
    return out


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------


def account_name(code: str) -> str:
    """Return the account name for a code."""
    for a in ACCOUNTS:
        if a[0] == code:
            return a[1]
    raise KeyError(code)


BUSINESS_DIR = "FreshCorner-Demo"


def doc_path(root: str, rel: str) -> str:
    """Map a document path to disk: business documents live under BUSINESS_DIR."""
    if rel.startswith("_"):
        return os.path.join(root, rel)
    return os.path.join(root, BUSINESS_DIR, rel)


def write_all(sim: Sim, fin: dict, model: dict, out_dir: str) -> dict:
    """Write every CSV / MD document; return row counts per file."""
    counts = {}

    def put(rel: str, header: list, rows: list) -> None:
        """Write one CSV relative to out_dir."""
        counts[rel] = write_csv(doc_path(out_dir, rel), header, rows)

    # 01 master data
    rows = []
    for p in sim.products:
        rows.append([p["sku"], p["barcode"], p["name_en"], p["name_he"], p["category"], p["unit"], money(p["price"]),
                     money(p["cost"]), p["case_size"], qty_text(p, p["cap_base"]), qty_text(p, p["par_base"]),
                     p["life"], p["storage"], "SPK"])
    put("01_master_data/products.csv",
        ["sku", "barcode", "name_en", "name_he", "category", "sale_unit", "sale_price_ils_incl_vat", "unit_cost_ils_excl_vat",
         "case_size", "shelf_capacity", "par_level", "shelf_life_days", "storage", "supplier_id"], rows)

    rows = []
    for e in EMPLOYEES:
        rows.append(list(e))
    put("01_master_data/employees.csv",
        ["employee_id", "name_en", "name_he", "role", "pay_type", "monthly_salary_ils", "hourly_rate_ils", "regular_schedule", "main_duties"], rows)

    rows = []
    for v in VENDORS:
        rows.append(list(v))
    put("01_master_data/suppliers_and_vendors.csv",
        ["vendor_id", "name_en", "name_he", "role", "payment_terms", "notes"], rows)

    rows = []
    for a in ACCOUNTS:
        rows.append(list(a))
    put("01_master_data/chart_of_accounts.csv", ["account", "account_name", "account_type"], rows)

    rows = []
    for r in fin["ob"]:
        rows.append([r[0], "2026-11-01", r[1], account_name(r[1]), r[2], money(r[3]), money(r[4]), r[5]])
    put("01_master_data/opening_balances.csv",
        ["ob_id", "date", "account", "account_name", "description", "debit_ils", "credit_ils", "settled_by"], rows)

    rows = []
    for p, loc, lot_id, expiry, q in sim.opening_stock_rows:
        rows.append(["2026-11-01", p["sku"], p["name_en"], loc, lot_id, ds(expiry), qty_text(p, q), p["unit"], money(p["cost"]), money(value_of(p, q))])
    put("01_master_data/opening_stock.csv",
        ["date", "sku", "name_en", "location", "lot_id", "expiry_date", "qty", "unit", "unit_cost_ils", "value_ils"], rows)

    # 02 sales
    rows = []
    for r in sim.receipts:
        rows.append([r[0], ds(r[1].date()), r[1].strftime("%H:%M:%S"), r[2], r[3], r[4], money(r[5]), money(r[6]), money(r[5] - r[6])])
    put("02_sales/receipts.csv",
        ["receipt_id", "date", "time", "cashier", "payment_method", "line_count", "total_ils_incl_vat", "vat_ils", "net_ils"], rows)
    rows = []
    for rid, ln, p, q, lt in sim.receipt_lines:
        rows.append([rid, ln, p["sku"], p["name_en"], qty_text(p, q), p["unit"], money(p["price"]), money(lt)])
    put("02_sales/receipt_lines.csv",
        ["receipt_id", "line_no", "sku", "name_en", "qty", "unit", "unit_price_ils", "line_total_ils"], rows)
    rows = []
    for z in sim.z_reports:
        rows.append([z[0], ds(z[1]), z[2].strftime("%H:%M"), z[3].strftime("%H:%M"), z[4], z[5], z[6], z[7], money(z[8]),
                     money(z[9]), money(z[10]), money(z[11]), money(z[12]), money(z[13]), z[14]])
    put("02_sales/z_reports.csv",
        ["z_id", "date", "open_time", "z_time", "first_receipt", "last_receipt", "receipt_count", "line_count",
         "gross_sales_ils", "vat_ils", "net_sales_ils", "cash_ils", "card_ils", "bit_ils", "closed_by"], rows)

    # 03 purchasing
    rows = []
    for po in sim.pos:
        rows.append([po[0], ds(po[1]), po[2].strftime("%H:%M"), "George", "SPK", ds(po[3]), po[4], money(po[5])])
    put("03_purchasing/purchase_orders.csv",
        ["po_id", "order_date", "order_time", "ordered_by", "supplier_id", "expected_delivery", "line_count", "est_total_ils_excl_vat"], rows)
    rows = []
    for po_id, ln, p, on_hand, qty in sim.po_lines:
        rows.append([po_id, ln, p["sku"], p["name_en"], p["unit"], qty_text(p, p["par_base"]), qty_text(p, on_hand),
                     qty // p["case_base"], p["case_size"], qty_text(p, qty), money(p["cost"]), money(value_of(p, qty))])
    put("03_purchasing/purchase_order_lines.csv",
        ["po_id", "line_no", "sku", "name_en", "unit", "par_level", "on_hand_at_order", "cases", "case_size", "qty_ordered",
         "unit_cost_ils", "line_total_ils_excl_vat"], rows)
    rows = []
    for dn_id, d, t, po_id, ln, p, ordered, delivered, lot_id, expiry in sim.dn_lines:
        rows.append([dn_id, ds(d), t.strftime("%H:%M"), "SPK", po_id, ln, p["sku"], p["name_en"], p["unit"], qty_text(p, ordered),
                     qty_text(p, delivered), qty_text(p, ordered - delivered), lot_id, expiry, "Matan"])
    put("03_purchasing/delivery_notes.csv",
        ["dn_id", "delivery_date", "delivery_time", "supplier_id", "po_id", "line_no", "sku", "name_en", "unit", "qty_ordered",
         "qty_delivered", "qty_short", "lot_id", "expiry_date", "received_by"], rows)
    rows = []
    for inv in sim.invoices:
        rows.append([inv[0], ds(inv[1]), "SPK", inv[2], inv[3], money(inv[4]), money(inv[5]), money(inv[6]), ds(inv[7]), "Unpaid"])
    put("03_purchasing/supplier_invoices.csv",
        ["invoice_id", "invoice_date", "supplier_id", "dn_id", "po_id", "net_ils", "vat_ils", "total_ils", "due_date", "status_at_month_end"], rows)
    rows = []
    for inv_id, ln, p, q, lt in sim.invoice_lines:
        rows.append([inv_id, ln, p["sku"], p["name_en"], qty_text(p, q), p["unit"], money(p["cost"]), money(lt)])
    put("03_purchasing/supplier_invoice_lines.csv",
        ["invoice_id", "line_no", "sku", "name_en", "qty", "unit", "unit_cost_ils", "line_net_ils"], rows)

    # 04 inventory
    rows = []
    n = 0
    for m in sim.movements:
        n = n + 1
        p = sim.by_sku[m[1]]
        rows.append(["MV-" + MONTH_TAG + "-" + str(n).zfill(5), ts(m[0]), m[1], p["name_en"], m[2], m[3], m[4], qty_text(p, m[5]), p["unit"], m[6], m[7]])
    put("04_inventory/stock_movements.csv",
        ["movement_id", "datetime", "sku", "name_en", "location", "lot_id", "movement_type", "qty_change", "unit", "doc_ref", "note"], rows)
    rows = []
    for w in sim.waste:
        p = w[3]
        rows.append([w[0], ds(w[1]), w[2].strftime("%H:%M"), p["sku"], p["name_en"], w[4], w[5], qty_text(p, w[6]), p["unit"], ds(w[7]),
                     money(p["cost"]), money(w[8]), "Expired", w[9]])
    put("04_inventory/waste_log.csv",
        ["waste_id", "date", "time", "sku", "name_en", "lot_id", "location", "qty", "unit", "expiry_date", "unit_cost_ils", "value_ils", "reason", "recorded_by"], rows)
    rows = []
    for p, loc, book, counted, diff in sim.count_rows:
        rows.append(["CNT-" + MONTH_TAG, "2026-11-30", p["sku"], p["name_en"], loc, p["unit"], qty_text(p, book), qty_text(p, counted),
                     qty_text(p, diff), money(p["cost"]), money(value_of(p, counted)), money(value_of(p, diff)), "George;Matan"])
    put("04_inventory/stock_count_2026-11-30.csv",
        ["count_id", "count_date", "sku", "name_en", "location", "unit", "book_qty", "counted_qty", "difference_qty", "unit_cost_ils",
         "counted_value_ils", "difference_value_ils", "counted_by"], rows)

    # 05 workforce
    rows = []
    for r in sim.timesheets:
        rows.append([r[0], ds(r[1]), r[2], ts(r[3])[:16], ts(r[4])[:16], money(half_up_div(r[5] * 100, 60)), r[6], r[7]])
    put("05_workforce/timesheets.csv",
        ["ts_id", "date", "employee", "start", "end", "hours", "role", "note"], rows)
    rows = []
    for r in sim.payroll:
        rows.append([r[0], "2026-11", r[1], r[2], r[3], money(half_up_div(r[4] * 100, 60)), money(r[5]) if r[5] != "" else "", money(r[6]), "2026-12-09",
                     "Gross only; no overtime premium, social contributions or tax modeled"])
    put("05_workforce/payroll_2026-11.csv",
        ["payroll_id", "period", "employee_id", "employee", "pay_type", "hours", "hourly_rate_ils", "gross_pay_ils", "pay_date", "note"], rows)

    # 06 finance
    rows = []
    for e in sim.expenses:
        rows.append([e[0], e[1], e[2], e[3], e[4], ds(e[5]), ds(e[6]), money(e[7]), money(e[8]), money(e[9]), ds(e[10]) if e[10] is not None else "",
                     "Paid" if e[10] is not None else "Unpaid"])
    put("06_finance/expense_invoices.csv",
        ["expense_id", "vendor_id", "vendor_invoice_no", "description", "account", "invoice_date", "due_date", "net_ils", "vat_ils", "total_ils",
         "paid_date", "status_at_month_end"], rows)
    rows = []
    for dep in sim.deposits:
        rows.append([dep[0], ds(dep[1]), dep[2].strftime("%H:%M"), "George", money(dep[3]), dep[4]])
    put("06_finance/cash_deposits.csv", ["deposit_id", "date", "time", "deposited_by", "amount_ils", "covers"], rows)

    # Bank statement (sorted, running balance)
    bank_sorted = sorted(sim.bank, key=lambda b: (b[0], b[2]))
    rows = [["BNK-" + MONTH_TAG + "-000", "2026-11-01", "Opening balance", "OB-01", "", "", money(OB_BANK)]]
    bal = OB_BANK
    n = 0
    for b in bank_sorted:
        n = n + 1
        bal = bal + b[3]
        bid = "BNK-" + MONTH_TAG + "-" + str(n).zfill(3)
        rows.append([bid, ds(b[0].date()), b[1], b[2], money(-b[3]) if b[3] < 0 else "", money(b[3]) if b[3] > 0 else "", money(bal)])
    put("06_finance/bank_statement_2026-11.csv", ["line_id", "date", "description", "reference", "debit_ils", "credit_ils", "balance_ils"], rows)
    fin["bank_close"] = bal

    # Journal (sorted, numbered)
    j_sorted = sorted(sim.journal, key=lambda j: j[0])
    rows = []
    n = 0
    balances = {}
    for a in ACCOUNTS:
        balances[a[0]] = [0, 0]
    for t, desc, lines in j_sorted:
        n = n + 1
        je_id = "JE-" + MONTH_TAG + "-" + str(n).zfill(4)
        ln = 0
        for acct, d_amt, c_amt, src in lines:
            if d_amt == 0 and c_amt == 0:
                continue
            ln = ln + 1
            rows.append([je_id, ds(t.date()), ln, acct, account_name(acct), money(d_amt), money(c_amt), desc, src])
            balances[acct][0] = balances[acct][0] + d_amt
            balances[acct][1] = balances[acct][1] + c_amt
        if n == len(j_sorted):
            fin["last_je"] = je_id
    put("06_finance/journal.csv", ["je_id", "date", "line_no", "account", "account_name", "debit_ils", "credit_ils", "description", "source_doc"], rows)

    rows = []
    tot_d = 0
    tot_c = 0
    tot_bd = 0
    tot_bc = 0
    for a in ACCOUNTS:
        d_amt, c_amt = balances[a[0]]
        net = d_amt - c_amt
        bd = net if net > 0 else 0
        bc = -net if net < 0 else 0
        tot_d = tot_d + d_amt
        tot_c = tot_c + c_amt
        tot_bd = tot_bd + bd
        tot_bc = tot_bc + bc
        rows.append(["TB-" + MONTH_TAG, a[0], a[1], a[2], money(d_amt), money(c_amt), money(bd), money(bc)])
    rows.append(["TB-" + MONTH_TAG, "TOTAL", "", "", money(tot_d), money(tot_c), money(tot_bd), money(tot_bc)])
    put("06_finance/trial_balance_2026-11-30.csv",
        ["report_id", "account", "account_name", "account_type", "total_debit_ils", "total_credit_ils", "balance_debit_ils", "balance_credit_ils"], rows)
    fin["balances"] = balances

    # VAT report (November movements only)
    out_vat = 0
    sales_net = 0
    for z in sim.z_reports:
        out_vat = out_vat + z[9]
        sales_net = sales_net + z[10]
    in_vat_sup = 0
    pur_net = 0
    for inv in sim.invoices:
        in_vat_sup = in_vat_sup + inv[5]
        pur_net = pur_net + inv[4]
    in_vat_exp = 0
    exp_net = 0
    for e in sim.expenses:
        in_vat_exp = in_vat_exp + e[8]
        if e[8] > 0:
            exp_net = exp_net + e[7]
    payable = out_vat - in_vat_sup - in_vat_exp
    vid = "VAT-" + MONTH_TAG
    rows = [
        [vid, "2026-11", "S1", "Taxable sales (net of VAT) - Z reports", money(sales_net)],
        [vid, "2026-11", "S2", "Output VAT 18% (account 2200)", money(out_vat)],
        [vid, "2026-11", "P1", "Goods purchases net - Sapaki invoices", money(pur_net)],
        [vid, "2026-11", "P2", "Input VAT on goods purchases", money(in_vat_sup)],
        [vid, "2026-11", "P3", "Other expenses net (with VAT)", money(exp_net)],
        [vid, "2026-11", "P4", "Input VAT on other expenses", money(in_vat_exp)],
        [vid, "2026-11", "T1", "Total input VAT (account 1400)", money(in_vat_sup + in_vat_exp)],
        [vid, "2026-11", "T2", "Net VAT payable (S2 - T1), due 2026-12-15", money(payable)],
    ]
    put("06_finance/vat_report_2026-11.csv", ["report_id", "period", "line_code", "description", "amount_ils"], rows)
    fin["vat_payable"] = payable
    fin["out_vat"] = out_vat
    fin["sales_net"] = sales_net
    fin["purchases"] = pur_net

    # Activity log
    sim.log(dt.datetime(2026, 12, 3, 11, 0), "Nili", "VAT_REPORT_PREPARED", "November VAT report prepared, due 2026-12-15", vid)
    sim.log(dt.datetime(2026, 12, 3, 12, 0), "Nili", "MONTH_CLOSE", "Journal posted (" + fin["last_je"] + " last entry), trial balance and monthly summary issued",
            "TB-" + MONTH_TAG + ";SUM-" + MONTH_TAG)
    act_sorted = sorted(sim.activity, key=lambda a: a[0])
    rows = []
    n = 0
    for a in act_sorted:
        n = n + 1
        rows.append(["LOG-" + MONTH_TAG + "-" + str(n).zfill(5), ts(a[0]), a[1], a[2], a[3], a[4]])
    put("07_activity_log/activity_log.csv", ["log_id", "datetime", "actor", "action", "details", "doc_ref"], rows)

    # Ground truth
    rows = []
    for t, cseq, rid, p, req, sold, lost_q, lost_v in sim.lost:
        rows.append([ts(t), "C-" + MONTH_TAG + "-" + str(cseq).zfill(6), rid, p["sku"], p["name_en"], p["unit"], qty_text(p, req),
                     qty_text(p, sold), qty_text(p, lost_q), money(lost_v)])
    put("_simulation_ground_truth/lost_sales.csv",
        ["datetime", "customer_id", "receipt_id_if_any", "sku", "name_en", "unit", "requested_qty", "sold_qty", "lost_qty", "lost_value_ils_incl_vat"], rows)
    rows = []
    for t, p, lot_id, q, v in sim.shrink:
        rows.append([ts(t), p["sku"], p["name_en"], "SHELF", lot_id, q, money(v)])
    put("_simulation_ground_truth/shrinkage.csv", ["datetime", "sku", "name_en", "location", "lot_id", "qty", "cost_value_ils"], rows)
    rows = []
    for p in sim.products:
        mt = p["mults"].get("THU", 1.0)
        mf = p["mults"].get("FRI", 1.0)
        exp = []
        for dtype in ("SUN_WED", "THU", "FRI"):
            v = model[dtype][p["sku"]] * DAY_CUSTOMERS[dtype]
            if p["unit"] == "kg":
                exp.append("%.3f" % (v / 1000.0))
            else:
                exp.append("%.2f" % v)
        qmin = qty_text(p, p["qmin"])
        qmax = qty_text(p, p["qmax"])
        rows.append([p["sku"], p["name_en"], p["unit"], "%.1f" % p["weight"], "%.2f" % mt, "%.2f" % mf, qmin, qmax, exp[0], exp[1], exp[2]])
    put("_simulation_ground_truth/demand_model.csv",
        ["sku", "name_en", "unit", "popularity_weight", "thu_multiplier", "fri_multiplier", "qty_per_line_min", "qty_per_line_max",
         "expected_daily_demand_sun_wed", "expected_daily_demand_thu", "expected_daily_demand_fri"], rows)

    return counts


def write_summary(sim: Sim, fin: dict, out_dir: str) -> None:
    """Write the monthly summary (P&L and key operating figures) as Markdown."""
    b = fin["balances"]

    def bal(acct: str) -> int:
        """Return the debit-minus-credit balance of an account."""
        return b[acct][0] - b[acct][1]

    sales = -bal("4000")
    purchases = bal("5000")
    inv_change = bal("5100")
    cogs = purchases + inv_change
    gross = sales - cogs
    exp_lines = []
    exp_total = 0
    for code in ("6100", "6200", "6210", "6220", "6230", "6240", "6250", "6260", "6300"):
        exp_lines.append((code, account_name(code), bal(code)))
        exp_total = exp_total + bal(code)
    net_result = gross - exp_total
    fin["net_result"] = net_result
    gross_incl = 0
    cash = 0
    card = 0
    bit = 0
    for z in sim.z_reports:
        gross_incl = gross_incl + z[8]
        cash = cash + z[11]
        card = card + z[12]
        bit = bit + z[13]
    waste_v = 0
    for w in sim.waste:
        waste_v = waste_v + w[8]
    cnt_v = 0
    for p, loc, book, counted, diff in sim.count_rows:
        cnt_v = cnt_v + value_of(p, diff)
    fin["waste_value"] = waste_v
    fin["count_diff_value"] = cnt_v
    fin["gross_incl"] = gross_incl
    short_lines = 0
    for r in sim.dn_lines:
        if r[7] < r[6]:
            short_lines = short_lines + 1

    L = []
    L.append("# " + STORE_NAME + " - Monthly Summary, November 2026")
    L.append("")
    L.append("Document ID: SUM-" + MONTH_TAG + "  ")
    L.append("Prepared by: Nili (external bookkeeper), 2026-12-03  ")
    L.append("Source: journal.csv / trial_balance_2026-11-30.csv (all amounts in ILS)")
    L.append("")
    L.append("## Profit and loss (excl. VAT)")
    L.append("")
    L.append("| Line | Amount (ILS) |")
    L.append("|---|---:|")
    L.append("| Sales (net of VAT) | " + money(sales) + " |")
    L.append("| Opening inventory (Nov 1, at cost) | " + money(fin["inv_open"]) + " |")
    L.append("| + Purchases (Sapaki invoices) | " + money(purchases) + " |")
    L.append("| - Closing inventory (count Nov 30, at cost) | " + money(fin["inv_close"]) + " |")
    L.append("| **Cost of goods sold** | **" + money(cogs) + "** |")
    L.append("| **Gross profit** | **" + money(gross) + "** |")
    for code, name, v in exp_lines:
        L.append("| " + name + " (" + code + ") | " + money(v) + " |")
    L.append("| **Total operating expenses** | **" + money(exp_total) + "** |")
    L.append("| **Net result for the month** | **" + money(net_result) + "** |")
    L.append("")
    L.append("Payroll is gross pay only (no employer social contributions or tax). COGS = opening stock + purchases - closing stock; it includes expired-goods waste and count differences.")
    L.append("")
    L.append("## Sales")
    L.append("")
    L.append("| Figure | Value |")
    L.append("|---|---:|")
    L.append("| Open days | " + str(len(sim.z_reports)) + " |")
    L.append("| Receipts | " + str(len(sim.receipts)) + " |")
    L.append("| Gross sales incl. VAT | " + money(gross_incl) + " |")
    L.append("| Average receipt incl. VAT | " + money(half_up_div(gross_incl, len(sim.receipts))) + " |")
    L.append("| Cash | " + money(cash) + " |")
    L.append("| Card | " + money(card) + " |")
    L.append("| Bit | " + money(bit) + " |")
    L.append("")
    L.append("## Stock and purchasing (memo)")
    L.append("")
    L.append("| Figure | Value |")
    L.append("|---|---:|")
    L.append("| Purchase orders / deliveries | " + str(len(sim.pos)) + " / " + str(len(sim.invoices)) + " |")
    L.append("| Delivery lines short-shipped by Sapaki | " + str(short_lines) + " of " + str(len(sim.dn_lines)) + " |")
    L.append("| Expired goods written off (waste_log, at cost) | " + money(waste_v) + " |")
    L.append("| Stock count differences (CNT-" + MONTH_TAG + ", at cost) | " + money(cnt_v) + " |")
    L.append("")
    L.append("## Balances at 2026-11-30")
    L.append("")
    L.append("| Account | Balance (ILS) |")
    L.append("|---|---:|")
    for code in ("1010", "1020", "1110", "1300", "1400", "2100", "2110", "2200", "2210", "2300", "3000"):
        v = bal(code)
        L.append("| " + code + " " + account_name(code) + " | " + money(v if v >= 0 else -v) + (" Dr" if v >= 0 else " Cr") + " |")
    L.append("")
    L.append("## Open items carried into December")
    L.append("")
    L.append("- Sapaki November invoices: " + money(bal("2100") * -1) + " (EOM+30, due 2026-12-30).")
    L.append("- Nili's bookkeeping invoice EXP-" + MONTH_TAG + "-07, due 2026-12-10.")
    L.append("- November salaries " + money(fin["payroll"]) + " (PAY-" + MONTH_TAG + "), pay date 2026-12-09.")
    L.append("- November VAT " + money(fin["vat_payable"]) + " (VAT-" + MONTH_TAG + "), due 2026-12-15.")
    L.append("- Card & Bit sales of Nov 30 settle on 2026-12-01; cash since the last deposit is in the safe.")
    L.append("")
    with open(doc_path(out_dir, "06_finance/monthly_summary_2026-11.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))


def main() -> None:
    """Generate the full Demo 1 dataset into the given output directory."""
    if len(sys.argv) != 2:
        print("usage: generate_demo_data.py <output_dir>")
        sys.exit(2)
    out_dir = sys.argv[1]
    products = build_products()
    model = build_demand_model(products)
    set_manager_levels(products, model)
    sim = Sim(products)
    sim.run()
    fin = finance(sim)
    counts = write_all(sim, fin, model, out_dir)
    write_summary(sim, fin, out_dir)
    for rel in counts:
        print(rel + ": " + str(counts[rel]) + " rows")
    print("receipts=" + str(len(sim.receipts)) + " gross_incl_vat=" + money(fin["gross_incl"]) + " purchases=" + money(fin["purchases"]) +
          " waste=" + money(fin["waste_value"]) + " count_diff=" + money(fin["count_diff_value"]) + " payroll=" + money(fin["payroll"]) +
          " net_result=" + money(fin["net_result"]) + " bank_close=" + money(fin["bank_close"]))


if __name__ == "__main__":
    main()
