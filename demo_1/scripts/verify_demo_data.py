#!/usr/bin/env python3
"""
Verify the FreshCorner Demo 1 dataset using ONLY the generated files.

Usage:  python3 verify_demo_data.py <demo_dir>

Every check prints PASS or FAIL with a short reason; exit code 1 on any failure.
"""

import csv
import datetime as dt
import os
import sys

VAT_PCT = 18
FLOAT_AGOROT = 50000
FEE_BASIS_POINTS = 70
MONTH_TAG = "2611"

RESULTS = []


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def half_up_div(n: int, d: int) -> int:
    """Divide integers and round half away from zero."""
    if n < 0:
        return -half_up_div(-n, d)
    return (2 * n + d) // (2 * d)


def ceil_div(n: int, d: int) -> int:
    """Divide integers and round up (n >= 0)."""
    return -((-n) // d)


def ag(text: str) -> int:
    """Parse a 2-decimal ILS string into integer agorot (strict format)."""
    if text == "":
        return 0
    neg = text.startswith("-")
    body = text[1:] if neg else text
    parts = body.split(".")
    if len(parts) != 2 or len(parts[1]) != 2 or not parts[0].isdigit() or not parts[1].isdigit():
        raise ValueError("bad money value: " + repr(text))
    v = int(parts[0]) * 100 + int(parts[1])
    return -v if neg else v


def base_qty(text: str, unit: str) -> int:
    """Parse a quantity into base units (units, or grams for kg with exactly 3 decimals)."""
    neg = text.startswith("-")
    body = text[1:] if neg else text
    if unit == "kg":
        parts = body.split(".")
        if len(parts) != 2 or len(parts[1]) != 3 or not parts[0].isdigit() or not parts[1].isdigit():
            raise ValueError("bad kg value: " + repr(text))
        v = int(parts[0]) * 1000 + int(parts[1])
    else:
        if not body.isdigit():
            raise ValueError("bad unit value: " + repr(text))
        v = int(body)
    return -v if neg else v


def value_of(unit: str, cost: int, base: int) -> int:
    """Cost value of a base quantity, per-row rounding as documented."""
    if unit == "kg":
        return half_up_div(cost * base, 1000)
    return cost * base


def pdate(text: str) -> dt.date:
    """Parse YYYY-MM-DD."""
    return dt.datetime.strptime(text, "%Y-%m-%d").date()


def pdt(text: str) -> dt.datetime:
    """Parse YYYY-MM-DD HH:MM[:SS]."""
    if len(text) == 16:
        return dt.datetime.strptime(text, "%Y-%m-%d %H:%M")
    return dt.datetime.strptime(text, "%Y-%m-%d %H:%M:%S")


def day_type(d: dt.date) -> str:
    """SUN_WED (incl. Monday), THU, FRI or CLOSED."""
    wd = d.weekday()
    if wd == 3:
        return "THU"
    if wd == 4:
        return "FRI"
    if wd == 5:
        return "CLOSED"
    return "SUN_WED"


def open_close(d: dt.date) -> tuple:
    """Opening and closing datetimes."""
    o = dt.datetime(d.year, d.month, d.day, 7, 0)
    c = dt.datetime(d.year, d.month, d.day, 15 if day_type(d) == "FRI" else 23, 0)
    return o, c


def next_open_day(d: dt.date) -> dt.date:
    """First open day after d."""
    n = d + dt.timedelta(days=1)
    while day_type(n) == "CLOSED":
        n = n + dt.timedelta(days=1)
    return n


def next_bank_day(d: dt.date) -> dt.date:
    """First bank day (Sun-Thu) after d."""
    n = d + dt.timedelta(days=1)
    while n.weekday() in (4, 5):
        n = n + dt.timedelta(days=1)
    return n


BUSINESS_DIR = "FreshCorner-Demo"


def doc_path(root: str, rel: str) -> str:
    """Map a document path to disk: business documents live under BUSINESS_DIR."""
    if rel.startswith("_"):
        return os.path.join(root, rel)
    return os.path.join(root, BUSINESS_DIR, rel)


def read(root: str, rel: str) -> list:
    """Read a CSV (UTF-8 with BOM required) into a list of dicts."""
    path = doc_path(root, rel)
    with open(path, "rb") as fb:
        if fb.read(3) != b"\xef\xbb\xbf":
            raise ValueError(rel + " has no UTF-8 BOM")
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = []
        for r in csv.DictReader(f):
            rows.append(r)
        return rows


def check(name: str, errors: list, detail: str = "") -> None:
    """Record a check result."""
    ok = len(errors) == 0
    RESULTS.append((name, ok))
    status = "PASS" if ok else "FAIL"
    line = "[" + status + "] " + name
    if detail != "":
        line = line + "  (" + detail + ")"
    print(line)
    shown = 0
    for e in errors:
        if shown >= 8:
            print("       ... " + str(len(errors) - shown) + " more")
            break
        print("       - " + e)
        shown = shown + 1


def nov_days() -> list:
    """All dates of November 2026."""
    out = []
    d = dt.date(2026, 11, 1)
    while d.month == 11:
        out.append(d)
        d = d + dt.timedelta(days=1)
    return out


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------


def main() -> None:
    """Run every check."""
    if len(sys.argv) != 2:
        print("usage: verify_demo_data.py <demo_dir>")
        sys.exit(2)
    root = sys.argv[1]

    files = ["01_master_data/products.csv", "01_master_data/employees.csv", "01_master_data/suppliers_and_vendors.csv",
             "01_master_data/chart_of_accounts.csv", "01_master_data/opening_balances.csv", "01_master_data/opening_stock.csv",
             "02_sales/receipts.csv", "02_sales/receipt_lines.csv", "02_sales/z_reports.csv",
             "03_purchasing/purchase_orders.csv", "03_purchasing/purchase_order_lines.csv", "03_purchasing/delivery_notes.csv",
             "03_purchasing/supplier_invoices.csv", "03_purchasing/supplier_invoice_lines.csv",
             "04_inventory/stock_movements.csv", "04_inventory/waste_log.csv", "04_inventory/stock_count_2026-11-30.csv",
             "05_workforce/timesheets.csv", "05_workforce/payroll_2026-11.csv",
             "06_finance/expense_invoices.csv", "06_finance/cash_deposits.csv", "06_finance/journal.csv",
             "06_finance/bank_statement_2026-11.csv", "06_finance/trial_balance_2026-11-30.csv", "06_finance/vat_report_2026-11.csv",
             "07_activity_log/activity_log.csv"]
    # Load the ground truth only when present (it is kept out of the public repository)
    has_gt = os.path.isdir(os.path.join(root, "_simulation_ground_truth"))
    if has_gt:
        files.append("_simulation_ground_truth/lost_sales.csv")
        files.append("_simulation_ground_truth/shrinkage.csv")
        files.append("_simulation_ground_truth/demand_model.csv")
    data = {}
    errs = []
    for f in files:
        try:
            data[f] = read(root, f)
        except Exception as ex:  # noqa: BLE001
            errs.append(f + ": " + str(ex))
    check("All CSV files present, readable, UTF-8 with BOM", errs, str(len(files)) + " files")
    if len(errs) > 0:
        sys.exit(1)

    products = {}
    for p in data["01_master_data/products.csv"]:
        products[p["sku"]] = {
            "unit": p["sale_unit"], "price": ag(p["sale_price_ils_incl_vat"]), "cost": ag(p["unit_cost_ils_excl_vat"]),
            "case": int(p["case_size"]) * (1000 if p["sale_unit"] == "kg" else 1),
            "cap": base_qty(p["shelf_capacity"], p["sale_unit"]), "par": base_qty(p["par_level"], p["sale_unit"]),
            "life": int(p["shelf_life_days"]), "barcode": p["barcode"],
        }

    # --- Master data -----------------------------------------------------
    errs = []
    if len(products) != 40:
        errs.append("expected 40 SKUs, found " + str(len(products)))
    barcodes = {}
    for sku in products:
        p = products[sku]
        b = p["barcode"]
        total = 0
        i = 0
        for ch in b[:12]:
            total = total + int(ch) * (1 if i % 2 == 0 else 3)
            i = i + 1
        if len(b) != 13 or (10 - total % 10) % 10 != int(b[12]):
            errs.append(sku + " bad EAN-13 " + b)
        if b in barcodes:
            errs.append("duplicate barcode " + b)
        barcodes[b] = sku
        if p["price"] <= 0 or p["cost"] <= 0 or p["case"] <= 0 or p["cap"] <= 0 or p["par"] <= 0:
            errs.append(sku + " has non-positive master value")
        if p["par"] % p["case"] != 0:
            errs.append(sku + " par level not a multiple of case size")
    check("Products: 40 SKUs, valid unique barcodes, positive prices/costs, par multiple of case", errs)

    # --- Sales -----------------------------------------------------------
    receipts = data["02_sales/receipts.csv"]
    rlines = data["02_sales/receipt_lines.csv"]
    lines_by_r = {}
    errs = []
    for ln in rlines:
        sku = ln["sku"]
        if sku not in products:
            errs.append("unknown sku " + sku)
            continue
        p = products[sku]
        q = base_qty(ln["qty"], p["unit"])
        if q <= 0:
            errs.append(ln["receipt_id"] + " non-positive qty")
        if ag(ln["unit_price_ils"]) != p["price"]:
            errs.append(ln["receipt_id"] + " price differs from master for " + sku)
        exp = half_up_div(p["price"] * q, 1000) if p["unit"] == "kg" else p["price"] * q
        if ag(ln["line_total_ils"]) != exp:
            errs.append(ln["receipt_id"] + " line total != qty x price")
        lines_by_r.setdefault(ln["receipt_id"], []).append(ln)
    check("Receipt lines: known SKUs, positive qty, master prices, line total = qty x price", errs, str(len(rlines)) + " lines")

    errs = []
    prev_t = None
    expected_n = 1
    sku_day_sales = {}
    day_agg = {}
    for r in receipts:
        rid = r["receipt_id"]
        if rid != "R-" + MONTH_TAG + "-" + str(expected_n).zfill(6):
            errs.append("non-contiguous receipt number at " + rid)
        expected_n = expected_n + 1
        t = pdt(r["date"] + " " + r["time"])
        if prev_t is not None and t <= prev_t:
            errs.append(rid + " not strictly after previous receipt")
        prev_t = t
        d = t.date()
        if day_type(d) == "CLOSED":
            errs.append(rid + " on Saturday")
        o, c = open_close(d)
        if t < o or t >= c:
            errs.append(rid + " outside opening hours")
        want_cashier = "Matan"
        if day_type(d) == "FRI" or (day_type(d) == "THU" and t.hour >= 15):
            want_cashier = "Aviv"
        if r["cashier"] != want_cashier:
            errs.append(rid + " cashier " + r["cashier"] + " expected " + want_cashier)
        ls = lines_by_r.get(rid, [])
        if len(ls) == 0:
            errs.append(rid + " has no lines")
        s = 0
        ln_no = 0
        skus_seen = {}
        for ln in ls:
            ln_no = ln_no + 1
            if int(ln["line_no"]) != ln_no:
                errs.append(rid + " line numbering")
            if ln["sku"] in skus_seen:
                errs.append(rid + " repeats sku " + ln["sku"])
            skus_seen[ln["sku"]] = 1
            s = s + ag(ln["line_total_ils"])
            key = (r["date"], ln["sku"])
            sku_day_sales[key] = sku_day_sales.get(key, 0) + base_qty(ln["qty"], products[ln["sku"]]["unit"])
        total = ag(r["total_ils_incl_vat"])
        vat = ag(r["vat_ils"])
        if int(r["line_count"]) != len(ls):
            errs.append(rid + " line_count mismatch")
        if s != total:
            errs.append(rid + " lines sum " + str(s) + " != total " + str(total))
        if total <= 0:
            errs.append(rid + " non-positive total")
        if vat != half_up_div(total * VAT_PCT, 100 + VAT_PCT):
            errs.append(rid + " VAT not 18/118 of total")
        if ag(r["net_ils"]) != total - vat:
            errs.append(rid + " net != total - vat")
        if r["payment_method"] not in ("CASH", "CARD", "BIT"):
            errs.append(rid + " bad payment method")
        a = day_agg.setdefault(r["date"], {"n": 0, "lines": 0, "gross": 0, "vat": 0, "CASH": 0, "CARD": 0, "BIT": 0, "first": rid, "last": rid})
        a["n"] = a["n"] + 1
        a["lines"] = a["lines"] + len(ls)
        a["gross"] = a["gross"] + total
        a["vat"] = a["vat"] + vat
        a[r["payment_method"]] = a[r["payment_method"]] + total
        a["last"] = rid
    if len(lines_by_r) != len(receipts):
        errs.append("receipt_lines reference receipts that do not exist")
    check("Receipts: contiguous numbers, chronological, open hours only, no Saturday, cashier rule, lines sum to total, VAT 18/118", errs,
          str(len(receipts)) + " receipts")

    zs = data["02_sales/z_reports.csv"]
    errs = []
    open_days = []
    for d in nov_days():
        if day_type(d) != "CLOSED":
            open_days.append(d.isoformat())
    z_by_date = {}
    i = 0
    for z in zs:
        i = i + 1
        if z["z_id"] != "Z-" + MONTH_TAG + "-" + str(i).zfill(2):
            errs.append("Z numbering at " + z["z_id"])
        z_by_date[z["date"]] = z
        a = day_agg.get(z["date"])
        if a is None:
            errs.append(z["z_id"] + " has no receipts (empty day)")
            continue
        pairs = [("receipt_count", a["n"], int(z["receipt_count"])), ("line_count", a["lines"], int(z["line_count"])),
                 ("gross", a["gross"], ag(z["gross_sales_ils"])), ("vat", a["vat"], ag(z["vat_ils"])),
                 ("cash", a["CASH"], ag(z["cash_ils"])), ("card", a["CARD"], ag(z["card_ils"])), ("bit", a["BIT"], ag(z["bit_ils"]))]
        for name, want, got in pairs:
            if want != got:
                errs.append(z["z_id"] + " " + name + " receipts=" + str(want) + " z=" + str(got))
        if ag(z["net_sales_ils"]) != ag(z["gross_sales_ils"]) - ag(z["vat_ils"]):
            errs.append(z["z_id"] + " net != gross - vat")
        if ag(z["cash_ils"]) + ag(z["card_ils"]) + ag(z["bit_ils"]) != ag(z["gross_sales_ils"]):
            errs.append(z["z_id"] + " payment split != gross")
        if z["first_receipt"] != a["first"] or z["last_receipt"] != a["last"]:
            errs.append(z["z_id"] + " first/last receipt mismatch")
        want_closer = "Aviv" if day_type(pdate(z["date"])) in ("THU", "FRI") else "Matan"
        if z["closed_by"] != want_closer:
            errs.append(z["z_id"] + " closed_by")
    zd = []
    for z in zs:
        zd.append(z["date"])
    if zd != open_days:
        errs.append("Z report dates != the 26 open days of November")
    for dkey in day_agg:
        if dkey not in z_by_date:
            errs.append("receipts on " + dkey + " without Z report")
    check("Z reports: one per open day (26), equal receipt aggregates, payment split, closer rule", errs, str(len(zs)) + " Z reports")

    # --- Purchasing ------------------------------------------------------
    pos = data["03_purchasing/purchase_orders.csv"]
    pol = data["03_purchasing/purchase_order_lines.csv"]
    dns = data["03_purchasing/delivery_notes.csv"]
    invs = data["03_purchasing/supplier_invoices.csv"]
    invl = data["03_purchasing/supplier_invoice_lines.csv"]
    errs = []
    po_lines_by = {}
    for ln in pol:
        p = products[ln["sku"]]
        q = base_qty(ln["qty_ordered"], p["unit"])
        oh = base_qty(ln["on_hand_at_order"], p["unit"])
        if q <= 0:
            errs.append(ln["po_id"] + " zero/negative ordered qty")
        if q != int(ln["cases"]) * p["case"]:
            errs.append(ln["po_id"] + " " + ln["sku"] + " qty != cases x case size")
        if base_qty(ln["par_level"], p["unit"]) != p["par"]:
            errs.append(ln["po_id"] + " par differs from master")
        if oh < 0 or oh >= p["par"] or q != ceil_div(p["par"] - oh, p["case"]) * p["case"]:
            errs.append(ln["po_id"] + " " + ln["sku"] + " qty does not follow par-level rule")
        if ag(ln["unit_cost_ils"]) != p["cost"] or ag(ln["line_total_ils_excl_vat"]) != value_of(p["unit"], p["cost"], q):
            errs.append(ln["po_id"] + " " + ln["sku"] + " cost/total")
        po_lines_by.setdefault(ln["po_id"], []).append(ln)
    for po in pos:
        ls = po_lines_by.get(po["po_id"], [])
        s = 0
        for ln in ls:
            s = s + ag(ln["line_total_ils_excl_vat"])
        if int(po["line_count"]) != len(ls) or s != ag(po["est_total_ils_excl_vat"]):
            errs.append(po["po_id"] + " header totals")
        od = pdate(po["order_date"])
        if od.weekday() not in (6, 2) or po["order_time"] != "08:30" or po["ordered_by"] != "George":
            errs.append(po["po_id"] + " not Sun/Wed 08:30 by George")
        if pdate(po["expected_delivery"]) != od + dt.timedelta(days=1):
            errs.append(po["po_id"] + " expected delivery not next day")
    check("Purchase orders: qty = cases x case size, par-level rule, costs, header totals, Sun/Wed 08:30", errs, str(len(pos)) + " POs")

    errs = []
    po_index = {}
    for ln in pol:
        po_index[(ln["po_id"], ln["line_no"])] = ln
    dn_seen = {}
    dn_meta = {}
    for ln in dns:
        p = products[ln["sku"]]
        key = (ln["po_id"], ln["line_no"])
        pl = po_index.get(key)
        if pl is None or pl["sku"] != ln["sku"] or pl["qty_ordered"] != ln["qty_ordered"]:
            errs.append(ln["dn_id"] + " line " + ln["line_no"] + " does not match PO line")
        dn_seen[key] = 1
        o = base_qty(ln["qty_ordered"], p["unit"])
        dlv = base_qty(ln["qty_delivered"], p["unit"])
        sh = base_qty(ln["qty_short"], p["unit"])
        if dlv < 0 or dlv > o or sh != o - dlv or dlv % p["case"] != 0:
            errs.append(ln["dn_id"] + " " + ln["sku"] + " delivered/short inconsistent")
        dd = pdate(ln["delivery_date"])
        if dlv > 0:
            if ln["lot_id"] != "L-" + dd.strftime("%y%m%d") + "-" + ln["sku"]:
                errs.append(ln["dn_id"] + " lot id")
            if pdate(ln["expiry_date"]) != dd + dt.timedelta(days=p["life"]):
                errs.append(ln["dn_id"] + " expiry != delivery + shelf life")
        elif ln["lot_id"] != "" or ln["expiry_date"] != "":
            errs.append(ln["dn_id"] + " zero delivery has a lot")
        if dd.weekday() not in (0, 3) or ln["delivery_time"] != "07:00" or ln["received_by"] != "Matan":
            errs.append(ln["dn_id"] + " not Mon/Thu 07:00 received by Matan")
        dn_meta[ln["dn_id"]] = (ln["po_id"], ln["delivery_date"])
    for key in po_index:
        if key not in dn_seen:
            errs.append("PO line " + str(key) + " missing from delivery notes")
    for po in pos:
        found = False
        for dn_id in dn_meta:
            if dn_meta[dn_id][0] == po["po_id"] and dn_meta[dn_id][1] == po["expected_delivery"]:
                found = True
        if not found:
            errs.append(po["po_id"] + " has no delivery note on expected date")
    check("Delivery notes: every PO line present, delivered <= ordered in whole cases, short = ordered - delivered, lots/expiry", errs,
          str(len(dns)) + " lines")

    errs = []
    dn_deliv = {}
    for ln in dns:
        p = products[ln["sku"]]
        dlv = base_qty(ln["qty_delivered"], p["unit"])
        if dlv > 0:
            dn_deliv.setdefault(ln["dn_id"], []).append((ln["sku"], dlv))
    il_by = {}
    for ln in invl:
        il_by.setdefault(ln["invoice_id"], []).append(ln)
    for inv in invs:
        ls = il_by.get(inv["invoice_id"], [])
        want = dn_deliv.get(inv["dn_id"], [])
        if inv["dn_id"] not in dn_meta or dn_meta[inv["dn_id"]][0] != inv["po_id"] or dn_meta[inv["dn_id"]][1] != inv["invoice_date"]:
            errs.append(inv["invoice_id"] + " dn/po/date link")
        if len(ls) != len(want):
            errs.append(inv["invoice_id"] + " line count != delivered lines")
        net = 0
        i = 0
        for ln in ls:
            p = products[ln["sku"]]
            q = base_qty(ln["qty"], p["unit"])
            if i < len(want) and (want[i][0] != ln["sku"] or want[i][1] != q):
                errs.append(inv["invoice_id"] + " line " + ln["line_no"] + " != delivered qty")
            if ag(ln["unit_cost_ils"]) != p["cost"] or ag(ln["line_net_ils"]) != value_of(p["unit"], p["cost"], q):
                errs.append(inv["invoice_id"] + " line value")
            if q <= 0:
                errs.append(inv["invoice_id"] + " zero qty line")
            net = net + ag(ln["line_net_ils"])
            i = i + 1
        if net != ag(inv["net_ils"]) or ag(inv["vat_ils"]) != half_up_div(net * VAT_PCT, 100) or ag(inv["total_ils"]) != net + ag(inv["vat_ils"]):
            errs.append(inv["invoice_id"] + " net/VAT/total")
        if inv["due_date"] != "2026-12-30":
            errs.append(inv["invoice_id"] + " due date not EOM+30")
    check("Supplier invoices: lines = delivered qty x cost, net/VAT 18%/total, linked to DN and PO, due EOM+30", errs, str(len(invs)) + " invoices")

    # --- Inventory -------------------------------------------------------
    mv = data["04_inventory/stock_movements.csv"]
    ost = data["01_master_data/opening_stock.csv"]
    cnt = data["04_inventory/stock_count_2026-11-30.csv"]
    wl = data["04_inventory/waste_log.csv"]
    errs = []
    bal = {}
    lot_bal = {}
    for sku in products:
        for loc in ("SHELF", "WAREHOUSE"):
            bal[(sku, loc)] = 0
    open_val = 0
    for r in ost:
        p = products[r["sku"]]
        q = base_qty(r["qty"], p["unit"])
        if q <= 0:
            errs.append("opening stock non-positive " + r["sku"])
        bal[(r["sku"], r["location"])] = bal[(r["sku"], r["location"])] + q
        lot_bal[(r["sku"], r["location"], r["lot_id"])] = q
        if ag(r["value_ils"]) != value_of(p["unit"], p["cost"], q):
            errs.append("opening stock value " + r["sku"])
        open_val = open_val + ag(r["value_ils"])
    by_type = {}
    sale_mv = {}
    deliv_mv = {}
    waste_mv = {}
    adj_mv = {}
    rst = {}
    prev = None
    i = 0
    for m in mv:
        i = i + 1
        if m["movement_id"] != "MV-" + MONTH_TAG + "-" + str(i).zfill(5):
            errs.append("movement numbering at " + m["movement_id"])
        t = pdt(m["datetime"])
        if prev is not None and t < prev:
            errs.append(m["movement_id"] + " out of chronological order")
        prev = t
        p = products[m["sku"]]
        q = base_qty(m["qty_change"], p["unit"])
        if q == 0:
            errs.append(m["movement_id"] + " zero-quantity movement")
        key = (m["sku"], m["location"])
        bal[key] = bal[key] + q
        if bal[key] < 0:
            errs.append(m["movement_id"] + " negative book stock " + str(key))
        typ = m["movement_type"]
        by_type[typ] = by_type.get(typ, 0) + 1
        if m["lot_id"] != "":
            lk = (m["sku"], m["location"], m["lot_id"])
            lot_bal[lk] = lot_bal.get(lk, 0) + q
            if m["location"] == "WAREHOUSE" and lot_bal[lk] < 0:
                errs.append(m["movement_id"] + " negative warehouse lot balance")
        if typ == "SALE":
            if m["location"] != "SHELF" or q >= 0:
                errs.append(m["movement_id"] + " sale not a SHELF decrease")
            z = z_by_date.get(t.date().isoformat())
            if z is None or m["doc_ref"] != z["z_id"]:
                errs.append(m["movement_id"] + " sale doc_ref is not the day's Z report")
            sale_mv[(t.date().isoformat(), m["sku"])] = sale_mv.get((t.date().isoformat(), m["sku"]), 0) - q
        elif typ == "DELIVERY":
            if m["location"] != "WAREHOUSE" or q <= 0:
                errs.append(m["movement_id"] + " delivery not a WAREHOUSE increase")
            deliv_mv[(m["doc_ref"], m["sku"], m["lot_id"])] = deliv_mv.get((m["doc_ref"], m["sku"], m["lot_id"]), 0) + q
        elif typ == "TRANSFER_OUT" or typ == "TRANSFER_IN":
            want_loc = "WAREHOUSE" if typ == "TRANSFER_OUT" else "SHELF"
            if m["location"] != want_loc or (typ == "TRANSFER_OUT" and q >= 0) or (typ == "TRANSFER_IN" and q <= 0):
                errs.append(m["movement_id"] + " transfer direction")
            rk = (m["doc_ref"], m["sku"], m["lot_id"])
            rst[rk] = rst.get(rk, 0) + q
            hm = t.strftime("%H:%M")
            okt = ("07:10", "11:00") if day_type(t.date()) == "FRI" else ("07:10", "15:00")
            if hm not in okt:
                errs.append(m["movement_id"] + " restock at unexpected time " + hm)
            if not m["doc_ref"].startswith("RST-" + t.strftime("%y%m%d") + "-"):
                errs.append(m["movement_id"] + " restock doc id/date")
        elif typ == "WASTE":
            waste_mv[(m["doc_ref"], m["sku"], m["location"], m["lot_id"])] = -q
            if q >= 0:
                errs.append(m["movement_id"] + " waste not a decrease")
        elif typ == "COUNT_ADJ":
            adj_mv[key] = adj_mv.get(key, 0) + q
            if m["doc_ref"] != "CNT-" + MONTH_TAG:
                errs.append(m["movement_id"] + " adjustment doc_ref")
        else:
            errs.append(m["movement_id"] + " unknown movement type " + typ)
    check("Stock movements: numbered, chronological, no zero qty, no negative stock (SKU x location, warehouse lots), valid types/times",
          errs, str(len(mv)) + " movements " + str(by_type))

    errs = []
    for k in rst:
        if rst[k] != 0:
            errs.append("restock " + str(k) + " OUT and IN do not cancel")
    lot_shelf_in = {}
    for m in mv:
        if m["movement_type"] == "TRANSFER_IN":
            lot_shelf_in[(m["sku"], m["lot_id"])] = 1
    for k in sale_mv:
        if sale_mv[k] != sku_day_sales.get(k, 0):
            errs.append("sales movement " + str(k) + " != receipt lines")
    for k in sku_day_sales:
        if sale_mv.get(k, 0) != sku_day_sales[k]:
            errs.append("receipt lines " + str(k) + " have no matching sales movement")
    dn_lot = {}
    for ln in dns:
        p = products[ln["sku"]]
        dlv = base_qty(ln["qty_delivered"], p["unit"])
        if dlv > 0:
            dn_lot[(ln["dn_id"], ln["sku"], ln["lot_id"])] = dlv
    if dn_lot != deliv_mv:
        errs.append("DELIVERY movements != delivery note delivered quantities")
    wl_map = {}
    waste_val = 0
    for w in wl:
        p = products[w["sku"]]
        q = base_qty(w["qty"], p["unit"])
        wl_map[(w["waste_id"], w["sku"], w["location"], w["lot_id"])] = q
        d = pdate(w["date"])
        if not pdate(w["expiry_date"]) < next_open_day(d):
            errs.append(w["waste_id"] + " " + w["sku"] + " removed before it expired")
        if w["waste_id"] != "WST-" + d.strftime("%y%m%d"):
            errs.append(w["waste_id"] + " id/date")
        if ag(w["value_ils"]) != value_of(p["unit"], p["cost"], q) or q <= 0:
            errs.append(w["waste_id"] + " value/qty")
        waste_val = waste_val + ag(w["value_ils"])
        # The whole remaining lot is removed: lot balance after the waste must be 0
        if lot_bal.get((w["sku"], w["location"], w["lot_id"]), 0) != 0 and w["location"] == "WAREHOUSE":
            errs.append(w["waste_id"] + " warehouse lot not fully removed")
    if wl_map != waste_mv:
        errs.append("WASTE movements != waste_log")
    check("Movements reconcile to documents: sales = receipt lines per SKU/day, deliveries = DN, waste = waste_log, restock OUT = IN",
          errs, "waste value " + str(waste_val / 100.0))

    errs = []
    close_val = 0
    seen = {}
    for r in cnt:
        p = products[r["sku"]]
        key = (r["sku"], r["location"])
        seen[key] = 1
        book = base_qty(r["book_qty"], p["unit"])
        counted = base_qty(r["counted_qty"], p["unit"])
        diff = base_qty(r["difference_qty"], p["unit"])
        if counted < 0:
            errs.append(str(key) + " negative count")
        if diff != counted - book:
            errs.append(str(key) + " difference != counted - book")
        if adj_mv.get(key, 0) != diff:
            errs.append(str(key) + " COUNT_ADJ movement != count difference")
        if bal[key] != counted:
            errs.append(str(key) + " opening + movements = " + str(bal[key]) + " but counted " + str(counted))
        if bal[key] - adj_mv.get(key, 0) != book:
            errs.append(str(key) + " book qty != opening + movements before count")
        if ag(r["counted_value_ils"]) != value_of(p["unit"], p["cost"], counted) or ag(r["difference_value_ils"]) != value_of(p["unit"], p["cost"], diff):
            errs.append(str(key) + " count values")
        close_val = close_val + ag(r["counted_value_ils"])
    if len(seen) != 80:
        errs.append("count does not cover 40 SKUs x 2 locations")
    check("Stock count: opening + deliveries - sales - waste +/- transfers +/- adjustments = counted, per SKU and location", errs,
          "closing stock value " + str(close_val / 100.0))

    # --- Journal / TB ----------------------------------------------------
    jl = data["06_finance/journal.csv"]
    coa = {}
    for a in data["01_master_data/chart_of_accounts.csv"]:
        coa[a["account"]] = a
    errs = []
    je = {}
    acct = {}
    for a in coa:
        acct[a] = [0, 0]
    order = []
    for ln in jl:
        if ln["je_id"] not in je:
            je[ln["je_id"]] = []
            order.append(ln["je_id"])
        je[ln["je_id"]].append(ln)
        d_amt = ag(ln["debit_ils"])
        c_amt = ag(ln["credit_ils"])
        if d_amt < 0 or c_amt < 0 or (d_amt == 0) == (c_amt == 0):
            errs.append(ln["je_id"] + " line must have exactly one positive side")
        if ln["account"] not in coa:
            errs.append(ln["je_id"] + " unknown account " + ln["account"])
            continue
        if ln["account_name"] != coa[ln["account"]]["account_name"]:
            errs.append(ln["je_id"] + " account name mismatch")
        if ln["source_doc"] == "":
            errs.append(ln["je_id"] + " line without source document")
        acct[ln["account"]][0] = acct[ln["account"]][0] + d_amt
        acct[ln["account"]][1] = acct[ln["account"]][1] + c_amt
    i = 0
    prev_d = None
    for je_id in order:
        i = i + 1
        if je_id != "JE-" + MONTH_TAG + "-" + str(i).zfill(4):
            errs.append("JE numbering at " + je_id)
        dsum = 0
        csum = 0
        for ln in je[je_id]:
            dsum = dsum + ag(ln["debit_ils"])
            csum = csum + ag(ln["credit_ils"])
        if dsum != csum:
            errs.append(je_id + " unbalanced " + str(dsum) + " vs " + str(csum))
        d = pdate(je[je_id][0]["date"])
        if prev_d is not None and d < prev_d:
            errs.append(je_id + " date out of order")
        prev_d = d
    check("Journal: every entry balanced, one side per line, known accounts, source doc on every line, numbered by date", errs,
          str(len(order)) + " entries / " + str(len(jl)) + " lines")

    def jb(code: str) -> int:
        """Debit-minus-credit balance of an account from the journal."""
        return acct[code][0] - acct[code][1]

    errs = []
    tb = data["06_finance/trial_balance_2026-11-30.csv"]
    td = 0
    tc = 0
    for r in tb:
        if r["account"] == "TOTAL":
            if ag(r["total_debit_ils"]) != td or ag(r["total_credit_ils"]) != tc:
                errs.append("TB TOTAL row")
            if ag(r["balance_debit_ils"]) != ag(r["balance_credit_ils"]):
                errs.append("TB balances: debits != credits")
            continue
        a = acct.get(r["account"])
        if a is None:
            errs.append("TB unknown account " + r["account"])
            continue
        if ag(r["total_debit_ils"]) != a[0] or ag(r["total_credit_ils"]) != a[1]:
            errs.append("TB " + r["account"] + " totals != journal")
        net = a[0] - a[1]
        if ag(r["balance_debit_ils"]) - ag(r["balance_credit_ils"]) != net:
            errs.append("TB " + r["account"] + " balance != journal")
        td = td + a[0]
        tc = tc + a[1]
    if td != tc:
        errs.append("journal total debits != credits")
    if len(tb) != len(coa) + 1:
        errs.append("TB does not list every account exactly once")
    check("Trial balance = journal per account; total debits = total credits", errs, "debits " + str(td / 100.0))

    # Opening balances
    ob = data["01_master_data/opening_balances.csv"]
    errs = []
    od = 0
    oc = 0
    ob_ids = {}
    for r in ob:
        od = od + ag(r["debit_ils"])
        oc = oc + ag(r["credit_ils"])
        ob_ids[r["ob_id"]] = r
    if od != oc:
        errs.append("opening balances not balanced")
    first = je[order[0]]
    if len(first) != len(ob):
        errs.append("first journal entry is not the opening balances")
    else:
        k = 0
        for r in ob:
            ln = first[k]
            if ln["account"] != r["account"] or ag(ln["debit_ils"]) != ag(r["debit_ils"]) or ag(ln["credit_ils"]) != ag(r["credit_ils"]) or ln["source_doc"] != r["ob_id"]:
                errs.append("opening JE line " + str(k + 1) + " != " + r["ob_id"])
            k = k + 1
    if "OB-06" in ob_ids and ag(ob_ids["OB-06"]["debit_ils"]) != open_val:
        errs.append("opening inventory balance != opening_stock.csv value")
    check("Opening balances: balanced, equal the opening journal entry, inventory = opening_stock value", errs)

    # Bank
    bank = data["06_finance/bank_statement_2026-11.csv"]
    errs = []
    run = None
    jbank = {}
    for ln in jl:
        if ln["account"] == "1020" and not ln["source_doc"].startswith("OB-01"):
            k = (ln["date"], ln["source_doc"], ag(ln["debit_ils"]) - ag(ln["credit_ils"]))
            jbank[k] = jbank.get(k, 0) + 1
    i = 0
    prev_d = None
    for r in bank:
        if r["line_id"] != "BNK-" + MONTH_TAG + "-" + str(i).zfill(3):
            errs.append("bank line numbering at " + r["line_id"])
        d = pdate(r["date"])
        if prev_d is not None and d < prev_d:
            errs.append(r["line_id"] + " date order")
        prev_d = d
        if i == 0:
            run = ag(r["balance_ils"])
            if run != ag(ob_ids["OB-01"]["debit_ils"]):
                errs.append("bank opening != OB-01")
        else:
            amt = ag(r["credit_ils"]) - ag(r["debit_ils"])
            if (r["credit_ils"] == "") == (r["debit_ils"] == ""):
                errs.append(r["line_id"] + " must have exactly one of debit/credit")
            run = run + amt
            if run != ag(r["balance_ils"]):
                errs.append(r["line_id"] + " running balance")
            if d.weekday() in (4, 5):
                errs.append(r["line_id"] + " bank transaction on Fri/Sat")
            k = (r["date"], r["reference"], amt)
            if jbank.get(k, 0) <= 0:
                errs.append(r["line_id"] + " has no matching journal line on 1020")
            else:
                jbank[k] = jbank[k] - 1
        i = i + 1
    for k in jbank:
        if jbank[k] != 0:
            errs.append("journal bank line without bank statement line " + str(k))
    if run != jb("1020"):
        errs.append("bank closing " + str(run) + " != journal 1020 " + str(jb("1020")))
    check("Bank statement: running balance, one-to-one with journal bank lines, closing = account 1020, bank days only", errs,
          "closing " + str(run / 100.0))

    # Z <-> journal, card clearing, cash
    errs = []
    z_je = {}
    for ln in jl:
        if ln["source_doc"].startswith("Z-") and ln["account"] in ("1010", "4000", "2200"):
            z_je.setdefault(ln["source_doc"], {})[ln["account"]] = ag(ln["debit_ils"]) + ag(ln["credit_ils"])
    clearing_open = 0
    cash_since = 0
    for z in zs:
        e = z_je.get(z["z_id"], {})
        if e.get("1010", 0) != ag(z["cash_ils"]) or e.get("4000", 0) != ag(z["net_sales_ils"]) or e.get("2200", 0) != ag(z["vat_ils"]):
            errs.append(z["z_id"] + " sales journal != Z report")
        cb = ag(z["card_ils"]) + ag(z["bit_ils"])
        settle = next_bank_day(pdate(z["date"]))
        found = False
        for r in bank:
            if r["reference"] == z["z_id"]:
                found = True
                if r["date"] != settle.isoformat() or ag(r["credit_ils"]) != cb:
                    errs.append(z["z_id"] + " settlement date/amount")
        if settle.month == 11 and not found:
            errs.append(z["z_id"] + " card/Bit never settled")
        if settle.month != 11:
            clearing_open = clearing_open + cb
    if jb("1110") != clearing_open:
        errs.append("card clearing balance " + str(jb("1110")) + " != unsettled card+Bit " + str(clearing_open))
    dep = data["06_finance/cash_deposits.csv"]
    zcash = {}
    for z in zs:
        zcash[z["z_id"]] = (ag(z["cash_ils"]), z["date"])
    zcash["OB-03"] = (ag(ob_ids["OB-03"]["debit_ils"]), "2026-10-30")
    covered = {}
    for dpt in dep:
        s = 0
        for ref in dpt["covers"].split(";"):
            if ref not in zcash or ref in covered:
                errs.append(dpt["deposit_id"] + " covers unknown or already deposited " + ref)
                continue
            covered[ref] = 1
            s = s + zcash[ref][0]
            if zcash[ref][1] >= dpt["date"]:
                errs.append(dpt["deposit_id"] + " deposits cash of a later day")
        if s != ag(dpt["amount_ils"]):
            errs.append(dpt["deposit_id"] + " amount != cash of covered days")
        if pdate(dpt["date"]).weekday() not in (6, 2) or dpt["time"] != "09:00":
            errs.append(dpt["deposit_id"] + " not Sun/Wed 09:00")
    for ref in zcash:
        if ref not in covered:
            cash_since = cash_since + zcash[ref][0]
    if jb("1010") != FLOAT_AGOROT + cash_since:
        errs.append("cash account " + str(jb("1010")) + " != float + undeposited cash " + str(FLOAT_AGOROT + cash_since))
    check("Cash and cards: sales JE = Z, card/Bit settled next bank day, clearing = unsettled, deposits = covered cash, cash = float + undeposited",
          errs, "cash on hand " + str(jb("1010") / 100.0))

    # Supplier invoices / expenses in journal
    errs = []
    sup_cr = {}
    for ln in jl:
        if ln["account"] == "2100" and ln["source_doc"].startswith("INV-"):
            sup_cr[ln["source_doc"]] = sup_cr.get(ln["source_doc"], 0) + ag(ln["credit_ils"])
    inv_total = 0
    for inv in invs:
        inv_total = inv_total + ag(inv["total_ils"])
        if sup_cr.get(inv["invoice_id"], 0) != ag(inv["total_ils"]):
            errs.append(inv["invoice_id"] + " not posted to 2100 at total")
    if -jb("2100") != inv_total:
        errs.append("supplier payable " + str(-jb("2100")) + " != unpaid November invoices " + str(inv_total))
    exps = data["06_finance/expense_invoices.csv"]
    card_bit = 0
    for z in zs:
        card_bit = card_bit + ag(z["card_ils"]) + ag(z["bit_ils"])
    unpaid = 0
    for e in exps:
        net = ag(e["net_ils"])
        vat = ag(e["vat_ils"])
        if e["vendor_id"] == "V-PSP":
            if vat != 0 or net != half_up_div(card_bit * FEE_BASIS_POINTS, 10000):
                errs.append(e["expense_id"] + " fee != 0.7% of card+Bit or has VAT")
        elif vat != half_up_div(net * VAT_PCT, 100):
            errs.append(e["expense_id"] + " VAT != 18%")
        if ag(e["total_ils"]) != net + vat:
            errs.append(e["expense_id"] + " total")
        posted = 0
        for ln in jl:
            if ln["source_doc"] == e["expense_id"] and ln["account"] == e["account"]:
                posted = posted + ag(ln["debit_ils"])
        if posted != net:
            errs.append(e["expense_id"] + " expense not posted to " + e["account"])
        if e["status_at_month_end"] == "Paid":
            ok = False
            for r in bank:
                if r["reference"] == e["expense_id"] and r["date"] == e["paid_date"] and ag(r["debit_ils"]) == ag(e["total_ils"]):
                    ok = True
            if not ok:
                errs.append(e["expense_id"] + " paid but no bank line")
        else:
            unpaid = unpaid + ag(e["total_ils"])
            if e["paid_date"] != "":
                errs.append(e["expense_id"] + " unpaid but has paid date")
    if -jb("2110") != unpaid:
        errs.append("other payables " + str(-jb("2110")) + " != unpaid expense invoices " + str(unpaid))
    if jb("2210") != 0:
        errs.append("October VAT settlement account not cleared")
    check("Payables: invoices posted at total, 2100 = unpaid Nov invoices, expenses posted, VAT 18% / fee 0.7% no VAT, paid ones in bank",
          errs)

    # VAT report
    errs = []
    vr = {}
    for r in data["06_finance/vat_report_2026-11.csv"]:
        vr[r["line_code"]] = ag(r["amount_ils"])
    out_vat = acct["2200"][1] - acct["2200"][0]
    in_vat = acct["1400"][0] - acct["1400"][1]
    zv = 0
    zn = 0
    for z in zs:
        zv = zv + ag(z["vat_ils"])
        zn = zn + ag(z["net_sales_ils"])
    iv = 0
    inet = 0
    for inv in invs:
        iv = iv + ag(inv["vat_ils"])
        inet = inet + ag(inv["net_ils"])
    ev = 0
    for e in exps:
        ev = ev + ag(e["vat_ils"])
    if vr.get("S2") != out_vat or vr.get("S2") != zv:
        errs.append("output VAT != account 2200 / Z reports")
    if vr.get("S1") != zn or vr.get("S1") != -jb("4000"):
        errs.append("taxable sales != Z net / account 4000")
    if vr.get("T1") != in_vat or vr.get("P2") != iv or vr.get("P4") != ev or vr.get("P2") + vr.get("P4") != vr.get("T1"):
        errs.append("input VAT != account 1400 / invoices")
    if vr.get("P1") != inet or vr.get("P1") != jb("5000"):
        errs.append("purchases net != invoices / account 5000")
    if vr.get("T2") != vr.get("S2") - vr.get("T1"):
        errs.append("net VAT != output - input")
    check("VAT report = journal VAT accounts (2200, 1400), Z reports and invoices; net = output - input", errs,
          "net VAT " + str(vr.get("T2", 0) / 100.0))

    # Inventory valuation
    errs = []
    if jb("1300") != close_val:
        errs.append("inventory account " + str(jb("1300")) + " != counted value " + str(close_val))
    if jb("5100") != open_val - close_val:
        errs.append("change in inventory != opening - closing")
    check("Inventory account = counted stock value; COGS = opening + purchases - closing", errs,
          "COGS " + str((jb("5000") + jb("5100")) / 100.0))

    # --- Workforce -------------------------------------------------------
    tsr = data["05_workforce/timesheets.csv"]
    errs = []
    minutes = {"George": 0, "Matan": 0, "Aviv": 0}
    seen_ts = {}
    i = 0
    for r in tsr:
        i = i + 1
        if r["ts_id"] != "TS-" + MONTH_TAG + "-" + str(i).zfill(3):
            errs.append("timesheet numbering " + r["ts_id"])
        d = pdate(r["date"])
        s = pdt(r["start"])
        e = pdt(r["end"])
        mins = int((e - s).total_seconds() // 60)
        if ag(r["hours"]) != half_up_div(mins * 100, 60):
            errs.append(r["ts_id"] + " hours != end - start")
        emp = r["employee"]
        minutes[emp] = minutes[emp] + mins
        if (d, emp) in seen_ts:
            errs.append(r["ts_id"] + " duplicate shift")
        seen_ts[(d, emp)] = 1
        dtp = day_type(d)
        last = d == dt.date(2026, 11, 30)
        o, c = open_close(d)
        if dtp == "CLOSED":
            errs.append(r["ts_id"] + " shift on Saturday")
        if emp == "Matan":
            want_end = c + dt.timedelta(hours=1) if last else c
            if s != o or e != want_end:
                errs.append(r["ts_id"] + " Matan shift != store hours")
        elif emp == "George":
            want_end = dt.datetime(2026, 12, 1, 0, 0) if last else dt.datetime(d.year, d.month, d.day, 17, 0)
            if dtp == "FRI" or s != dt.datetime(d.year, d.month, d.day, 8, 0) or e != want_end:
                errs.append(r["ts_id"] + " George shift != Sun-Thu 08:00-17:00")
        elif emp == "Aviv":
            ok = (dtp == "THU" and s == dt.datetime(d.year, d.month, d.day, 15, 0) and e == c) or (dtp == "FRI" and s == o and e == c)
            if not ok:
                errs.append(r["ts_id"] + " Aviv shift != Thu 15-23 / Fri 07-15")
        else:
            errs.append(r["ts_id"] + " unknown employee")
    for d in nov_days():
        dtp = day_type(d)
        if dtp != "CLOSED" and (d, "Matan") not in seen_ts:
            errs.append(d.isoformat() + " missing Matan")
        if dtp in ("SUN_WED", "THU") and (d, "George") not in seen_ts:
            errs.append(d.isoformat() + " missing George")
        if dtp in ("THU", "FRI") and (d, "Aviv") not in seen_ts:
            errs.append(d.isoformat() + " missing Aviv")
    check("Timesheets match stated schedules (Matan all open hours, George Sun-Thu 08-17, Aviv Thu 15-23 + Fri 07-15, Nov 30 count)", errs,
          str(len(tsr)) + " shifts")

    errs = []
    emp = {}
    for e in data["01_master_data/employees.csv"]:
        emp[e["name_en"]] = e
    total = 0
    for r in data["05_workforce/payroll_2026-11.csv"]:
        name = r["employee"]
        if ag(r["hours"]) != half_up_div(minutes[name] * 100, 60):
            errs.append(name + " payroll hours != timesheets")
        if emp[name]["pay_type"].startswith("Monthly"):
            if ag(r["gross_pay_ils"]) != ag(emp[name]["monthly_salary_ils"]):
                errs.append(name + " monthly salary")
        else:
            rate = ag(emp[name]["hourly_rate_ils"])
            if ag(r["hourly_rate_ils"]) != rate or ag(r["gross_pay_ils"]) != half_up_div(minutes[name] * rate, 60):
                errs.append(name + " gross != hours x rate")
        total = total + ag(r["gross_pay_ils"])
    sal_nov = 0
    for ln in jl:
        if ln["account"] == "6100":
            sal_nov = sal_nov + ag(ln["debit_ils"])
    if total != sal_nov:
        errs.append("payroll total != salaries expense in journal")
    if -jb("2300") != total:
        errs.append("salaries payable at month end != November payroll")
    check("Payroll = timesheet hours x rates (George monthly), = journal 6100 and payable 2300", errs, "gross " + str(total / 100.0))

    # --- Activity log ----------------------------------------------------
    al = data["07_activity_log/activity_log.csv"]
    errs = []
    ids = {}

    def reg(rows: list, col: str) -> None:
        """Register document IDs from a column."""
        for r in rows:
            if r[col] != "":
                ids[r[col]] = 1

    reg(receipts, "receipt_id")
    reg(zs, "z_id")
    reg(pos, "po_id")
    reg(dns, "dn_id")
    reg(invs, "invoice_id")
    reg(mv, "doc_ref")
    reg(wl, "waste_id")
    reg(cnt, "count_id")
    reg(tsr, "ts_id")
    reg(data["05_workforce/payroll_2026-11.csv"], "payroll_id")
    reg(exps, "expense_id")
    reg(dep, "deposit_id")
    reg(bank, "line_id")
    reg(jl, "je_id")
    reg(tb, "report_id")
    reg(data["06_finance/vat_report_2026-11.csv"], "report_id")
    reg(ob, "ob_id")
    summary_path = doc_path(root, "06_finance/monthly_summary_2026-11.md")
    with open(summary_path, encoding="utf-8") as f:
        summary = f.read()
    if "Document ID: SUM-" + MONTH_TAG in summary:
        ids["SUM-" + MONTH_TAG] = 1
    prev = None
    i = 0
    actions = {}
    for r in al:
        i = i + 1
        if r["log_id"] != "LOG-" + MONTH_TAG + "-" + str(i).zfill(5):
            errs.append("log numbering " + r["log_id"])
        t = pdt(r["datetime"])
        if prev is not None and t < prev:
            errs.append(r["log_id"] + " not chronological")
        prev = t
        if r["doc_ref"] != "":
            for ref in r["doc_ref"].split(";"):
                if ref not in ids:
                    errs.append(r["log_id"] + " references missing document " + ref)
                actions[(r["action"], ref)] = 1
    for z in zs:
        if ("Z_REPORT", z["z_id"]) not in actions:
            errs.append(z["z_id"] + " not in activity log")
    for po in pos:
        if ("PURCHASE_ORDER_SENT", po["po_id"]) not in actions:
            errs.append(po["po_id"] + " not in activity log")
    for dn_id in dn_meta:
        if ("DELIVERY_RECEIVED", dn_id) not in actions:
            errs.append(dn_id + " not in activity log")
    for inv in invs:
        if ("SUPPLIER_INVOICE_RECEIVED", inv["invoice_id"]) not in actions:
            errs.append(inv["invoice_id"] + " not in activity log")
    for dpt in dep:
        if ("CASH_DEPOSIT", dpt["deposit_id"]) not in actions:
            errs.append(dpt["deposit_id"] + " not in activity log")
    for r in tsr:
        if ("SHIFT_START", r["ts_id"]) not in actions or ("SHIFT_END", r["ts_id"]) not in actions:
            errs.append(r["ts_id"] + " shift start/end not logged")
    for k in rst:
        if ("RESTOCK", k[0]) not in actions:
            errs.append(k[0] + " not in activity log")
    for w in wl:
        if ("WASTE_CHECK", w["waste_id"]) not in actions:
            errs.append(w["waste_id"] + " not in activity log")
    for e in exps:
        if ("EXPENSE_INVOICE_RECEIVED", e["expense_id"]) not in actions:
            errs.append(e["expense_id"] + " receipt not logged")
    for need in (("STOCK_COUNT_DONE", "CNT-" + MONTH_TAG), ("PAYROLL_PREPARED", "PAY-" + MONTH_TAG), ("VAT_REPORT_PREPARED", "VAT-" + MONTH_TAG),
                 ("MONTH_CLOSE", "TB-" + MONTH_TAG), ("MONTH_CLOSE", "SUM-" + MONTH_TAG)):
        if need not in actions:
            errs.append(str(need) + " not logged")
    opens = 0
    closes = 0
    for r in al:
        if r["action"] == "STORE_OPEN":
            opens = opens + 1
        if r["action"] == "STORE_CLOSE":
            closes = closes + 1
    if opens != len(zs) or closes != len(zs):
        errs.append("store open/close count != open days")
    check("Activity log: numbered, chronological, references only existing documents, covers every routine document", errs,
          str(len(al)) + " entries")

    # --- Monthly summary and ground truth cross-checks ------------------
    errs = []
    sales = -jb("4000")
    cogs = jb("5000") + jb("5100")
    opex = 0
    for code in coa:
        if coa[code]["account_type"] == "Expense":
            opex = opex + jb(code)
    net_result = sales - cogs - opex
    sign = "-" if net_result < 0 else ""
    nr = sign + str(abs(net_result) // 100) + "." + str(abs(net_result) % 100).zfill(2)
    if "| **Net result for the month** | **" + nr + "** |" not in summary:
        errs.append("monthly summary net result != journal-derived " + nr)
    # Accounting equation at month end: all accounts net to zero
    s = 0
    for code in acct:
        s = s + jb(code)
    if s != 0:
        errs.append("accounts do not net to zero")
    check("Monthly summary net result = journal (sales - COGS - expenses)", errs, "net result " + nr)

    if not has_gt:
        print("[SKIP] Ground truth check: _simulation_ground_truth/ not present")
    errs = []
    shr = {}
    for r in data.get("_simulation_ground_truth/shrinkage.csv", []):
        k = (r["sku"], r["location"])
        shr[k] = shr.get(k, 0) + int(r["qty"])
    for k in adj_mv:
        if -adj_mv[k] != shr.get(k, 0):
            errs.append(str(k) + " count difference != ground-truth shrinkage")
    for k in shr:
        if -adj_mv.get(k, 0) != shr[k]:
            errs.append(str(k) + " shrinkage not visible in count")
    for r in data.get("_simulation_ground_truth/lost_sales.csv", []):
        p = products[r["sku"]]
        if base_qty(r["lost_qty"], p["unit"]) <= 0 or base_qty(r["requested_qty"], p["unit"]) - base_qty(r["sold_qty"], p["unit"]) != base_qty(r["lost_qty"], p["unit"]):
            errs.append("lost sale row inconsistent " + r["datetime"] + " " + r["sku"])
            break
    if has_gt:
        check("Ground truth: count differences = shrinkage exactly; lost-sales rows consistent", errs)

    failed = 0
    for name, ok in RESULTS:
        if not ok:
            failed = failed + 1
    print("")
    print("SUMMARY: " + str(len(RESULTS) - failed) + "/" + str(len(RESULTS)) + " checks passed")
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
