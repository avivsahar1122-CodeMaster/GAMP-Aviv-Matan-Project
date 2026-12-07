"""FreshCorner characterization analysis (super-agent, Demo 1).

Read only the business documents in FreshCorner-Demo/ and write the tables used in
02_super_agent/characterization.md into 02_super_agent/run_outputs/.
Run: python3 02_super_agent/run_outputs/analysis.py   (from demo_1/ or anywhere)
"""
import csv
import os
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
DEMO = os.path.normpath(os.path.join(HERE, "..", "..", "FreshCorner-Demo"))
OUT = HERE
DAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
WEEKDAY_ORDER = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri"]


# ---------- helpers ----------
def read_csv(rel_path: str) -> list:
    """Read a business CSV (UTF-8 with BOM) into a list of dicts."""
    rows = []
    with open(os.path.join(DEMO, rel_path), encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            rows.append(row)
    return rows


def write_csv(name: str, header: list, rows: list) -> None:
    """Write an output table to run_outputs/."""
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow(r)


def to_base(qty: str, is_kg: bool) -> int:
    """Convert a quantity to integer base units (grams for kg products, units otherwise)."""
    if is_kg:
        return int(round(float(qty) * 1000))
    return int(round(float(qty)))


def from_base(q: int, is_kg: bool) -> float:
    """Convert integer base units back to the sale unit."""
    if is_kg:
        return q / 1000.0
    return float(q)


def day_type(d: datetime) -> str:
    """Group days into the three demand types seen in the data: Sun-Wed, Thu, Fri."""
    name = DAY_NAMES[d.weekday()]
    if name == "Thu" or name == "Fri":
        return name
    return "SunWed"


def r2(x: float) -> float:
    """Round money to 2 decimals."""
    return round(x + 1e-9, 2)


# ---------- load ----------
def load_products() -> dict:
    """Index products by SKU and mark weighed products."""
    products = {}
    for p in read_csv("01_master_data/products.csv"):
        p["is_kg"] = p["sale_unit"] == "kg"
        p["price"] = float(p["sale_price_ils_incl_vat"])
        p["cost"] = float(p["unit_cost_ils_excl_vat"])
        products[p["sku"]] = p
    return products


def load_receipts() -> dict:
    """Index receipts by receipt_id with a parsed datetime."""
    receipts = {}
    for r in read_csv("02_sales/receipts.csv"):
        r["dt"] = datetime.strptime(r["date"] + " " + r["time"], "%Y-%m-%d %H:%M:%S")
        receipts[r["receipt_id"]] = r
    return receipts


# ---------- 1. sales, margins, payment mix ----------
def sales_kpis(products: dict, receipts: dict, lines: list, kpi: dict) -> None:
    """Compute sales totals, payment mix, weekday pattern and margin by category."""
    gross = 0.0
    pay = {"CASH": 0.0, "CARD": 0.0, "BIT": 0.0}
    for r in receipts.values():
        t = float(r["total_ils_incl_vat"])
        gross += t
        pay[r["payment_method"]] += t
    kpi["receipts"] = len(receipts)
    kpi["gross_sales_incl_vat"] = r2(gross)
    kpi["avg_receipt"] = r2(gross / len(receipts))
    for m in pay:
        kpi["pay_share_" + m.lower() + "_pct"] = round(100.0 * pay[m] / gross, 1)

    # Weekday pattern from Z reports
    zs = read_csv("02_sales/z_reports.csv")
    by_day = {}
    for z in zs:
        d = datetime.strptime(z["date"], "%Y-%m-%d")
        name = DAY_NAMES[d.weekday()]
        if name not in by_day:
            by_day[name] = [0, 0, 0.0]
        by_day[name][0] += 1
        by_day[name][1] += int(z["receipt_count"])
        by_day[name][2] += float(z["gross_sales_ils"])
    rows = []
    for name in WEEKDAY_ORDER:
        n, rc, g = by_day[name]
        rows.append([name, n, round(rc / n, 1), r2(g / n), r2(g / rc)])
        kpi["avg_basket_" + name] = r2(g / rc)
        kpi["avg_sales_day_" + name] = r2(g / n)
    write_csv("weekday_pattern.csv", ["weekday", "days", "avg_receipts", "avg_gross_sales_ils", "avg_receipt_ils"], rows)
    kpi["open_days"] = len(zs)

    # Margin by category (net revenue vs cost of units sold)
    cat = {}
    sku_net = {}
    for ln in lines:
        p = products[ln["sku"]]
        net = float(ln["line_total_ils"]) / 1.18
        cost = float(ln["qty"]) * p["cost"]
        if p["category"] not in cat:
            cat[p["category"]] = [0.0, 0.0]
        cat[p["category"]][0] += net
        cat[p["category"]][1] += cost
        if ln["sku"] not in sku_net:
            sku_net[ln["sku"]] = [0.0, 0.0]
        sku_net[ln["sku"]][0] += net
        sku_net[ln["sku"]][1] += cost
    rows = []
    tot_net = 0.0
    tot_cost = 0.0
    for c in cat:
        net, cost = cat[c]
        tot_net += net
        tot_cost += cost
        rows.append([c, r2(net), r2(cost), r2(net - cost), round(100.0 * (net - cost) / net, 1)])
    rows.sort(key=lambda x: -x[1])
    write_csv("margin_by_category.csv", ["category", "net_sales_ils", "cost_of_units_sold_ils", "margin_ils", "margin_pct"], rows)
    kpi["sold_units_margin_pct"] = round(100.0 * (tot_net - tot_cost) / tot_net, 1)
    for row in rows:
        kpi["margin_pct_" + row[0].replace(" ", "_")] = row[4]


# ---------- 2. gross margin from the books ----------
def books_kpis(kpi: dict) -> None:
    """Read P&L figures from the trial balance and payroll."""
    tb = {}
    for row in read_csv("06_finance/trial_balance_2026-11-30.csv"):
        tb[row["account"]] = row
    net_sales = float(tb["4000"]["balance_credit_ils"])
    purchases = float(tb["5000"]["balance_debit_ils"])
    inv_change = float(tb["5100"]["balance_credit_ils"] or 0) - float(tb["5100"]["balance_debit_ils"] or 0)
    cogs = purchases - inv_change
    kpi["net_sales"] = r2(net_sales)
    kpi["cogs"] = r2(cogs)
    kpi["gross_margin_pct"] = round(100.0 * (net_sales - cogs) / net_sales, 1)
    payroll = 0.0
    for row in read_csv("05_workforce/payroll_2026-11.csv"):
        payroll += float(row["gross_pay_ils"])
    kpi["payroll"] = r2(payroll)
    kpi["labor_pct_net_sales"] = round(100.0 * payroll / net_sales, 1)
    kpi["bank_nov30"] = float(tb["1020"]["balance_debit_ils"])
    kpi["sapaki_payable_nov30"] = float(tb["2100"]["balance_credit_ils"])
    kpi["owner_equity_debit"] = float(tb["3000"]["balance_debit_ils"] or 0)


# ---------- 3. shelf reconstruction and stockouts ----------
def build_events(products: dict, receipts: dict, lines: list) -> tuple:
    """Build time-ordered stock events per SKU for SHELF and WAREHOUSE."""
    shelf_open = {}
    wh_open = {}
    for sku in products:
        shelf_open[sku] = 0
        wh_open[sku] = 0
    for row in read_csv("01_master_data/opening_stock.csv"):
        q = to_base(row["qty"], products[row["sku"]]["is_kg"])
        if row["location"] == "SHELF":
            shelf_open[row["sku"]] += q
        else:
            wh_open[row["sku"]] += q
    shelf_ev = {}
    wh_ev = {}
    for sku in products:
        shelf_ev[sku] = []
        wh_ev[sku] = []
    for mv in read_csv("04_inventory/stock_movements.csv"):
        if mv["movement_type"] in ("SALE", "COUNT_ADJ"):
            continue
        dt = datetime.strptime(mv["datetime"], "%Y-%m-%d %H:%M:%S")
        q = to_base(mv["qty_change"], products[mv["sku"]]["is_kg"])
        if mv["location"] == "SHELF":
            shelf_ev[mv["sku"]].append((dt, q, mv["movement_type"], mv["doc_ref"]))
        else:
            wh_ev[mv["sku"]].append((dt, q, mv["movement_type"], mv["doc_ref"]))
    for ln in lines:
        dt = receipts[ln["receipt_id"]]["dt"]
        q = to_base(ln["qty"], products[ln["sku"]]["is_kg"])
        shelf_ev[ln["sku"]].append((dt, -q, "SALE_LINE", ln["receipt_id"]))
    for sku in products:
        shelf_ev[sku].sort(key=lambda e: e[0])
        wh_ev[sku].sort(key=lambda e: e[0])
    return shelf_open, wh_open, shelf_ev, wh_ev


def level_at(opening: int, events: list, t: datetime) -> int:
    """Return the stock level just after all events at or before time t."""
    level = opening
    for e in events:
        if e[0] > t:
            break
        level += e[1]
    return level


def selling_windows() -> list:
    """Return (date, open datetime, last receipt datetime, z_id) per open day from Z reports."""
    receipts_last = {}
    for r in read_csv("02_sales/receipts.csv"):
        receipts_last[r["receipt_id"]] = r["date"] + " " + r["time"]
    out = []
    for z in read_csv("02_sales/z_reports.csv"):
        start = datetime.strptime(z["date"] + " " + z["open_time"], "%Y-%m-%d %H:%M")
        end = datetime.strptime(receipts_last[z["last_receipt"]], "%Y-%m-%d %H:%M:%S")
        out.append((z["date"], start, end, z["z_id"]))
    return out


def empty_intervals(opening: int, events: list, windows: list) -> list:
    """Find intervals inside selling windows when the shelf level is zero."""
    result = []
    level = opening
    idx = 0
    for date, start, end, z_id in windows:
        while idx < len(events) and events[idx][0] <= start:
            level += events[idx][1]
            idx += 1
        empty_since = start if level <= 0 else None
        while idx < len(events) and events[idx][0] <= end:
            t, q, kind, ref = events[idx]
            level += q
            idx += 1
            if level <= 0 and empty_since is None:
                empty_since = t
            elif level > 0 and empty_since is not None:
                result.append((date, empty_since, t, z_id))
                empty_since = None
        if empty_since is not None:
            result.append((date, empty_since, end, z_id))
    return result


def traffic_profile(receipts: dict) -> tuple:
    """Average receipts per hour by day type, and the day-type of each date."""
    count = {}
    days = {}
    for r in receipts.values():
        dt_type = day_type(r["dt"])
        key = (dt_type, r["dt"].hour)
        count[key] = count.get(key, 0) + 1
        if dt_type not in days:
            days[dt_type] = set()
        days[dt_type].add(r["date"])
    prof = {}
    for key in count:
        prof[key] = count[key] / len(days[key[0]])
    return prof, days


def traffic_between(prof: dict, dtype: str, a: datetime, b: datetime) -> float:
    """Integrate expected receipts (traffic) between two times using the hourly profile."""
    total = 0.0
    t = a
    while t < b:
        hour_end = t.replace(minute=0, second=0) + timedelta(hours=1)
        seg_end = hour_end if hour_end < b else b
        frac = (seg_end - t).total_seconds() / 3600.0
        total += prof.get((dtype, t.hour), 0.0) * frac
        t = seg_end
    return total


def stockout_analysis(products: dict, receipts: dict, lines: list, kpi: dict) -> list:
    """Detect empty-shelf intervals, classify the cause and estimate lost sales."""
    shelf_open, wh_open, shelf_ev, wh_ev = build_events(products, receipts, lines)
    windows = selling_windows()
    prof, days = traffic_profile(receipts)

    # Check the reconstruction against the month-end book quantities
    book_shelf = {}
    for row in read_csv("04_inventory/stock_count_2026-11-30.csv"):
        if row["location"] == "SHELF":
            book_shelf[row["sku"]] = to_base(row["book_qty"], products[row["sku"]]["is_kg"])
    mismatches = 0
    for sku in products:
        end_level = shelf_open[sku]
        for e in shelf_ev[sku]:
            end_level += e[1]
        if end_level != book_shelf[sku]:
            mismatches += 1
    kpi["shelf_reconstruction_mismatches"] = mismatches

    # Short-shipped (sku, delivery date)
    short = {}
    for dn in read_csv("03_purchasing/delivery_notes.csv"):
        if float(dn["qty_short"]) > 0:
            short[(dn["sku"], dn["delivery_date"])] = dn["dn_id"]
    delivery_dates = []
    for po in read_csv("03_purchasing/purchase_orders.csv"):
        delivery_dates.append(po["expected_delivery"])

    detail = []
    per_sku = {}
    for sku in products:
        p = products[sku]
        ivs = empty_intervals(shelf_open[sku], shelf_ev[sku], windows)
        # Demand rate = units sold per unit of traffic while the shelf had stock
        sold = {}
        exposure = {}
        for date, start, end, z_id in windows:
            dtype = day_type(start)
            exposure[dtype] = exposure.get(dtype, 0.0) + traffic_between(prof, dtype, start, end)
        for e in shelf_ev[sku]:
            if e[2] == "SALE_LINE":
                dtype = day_type(e[0])
                sold[dtype] = sold.get(dtype, 0) - e[1]
        for date, a, b, z_id in ivs:
            dtype = day_type(a)
            exposure[dtype] -= traffic_between(prof, dtype, a, b)
        for date, a, b, z_id in ivs:
            dtype = day_type(a)
            rate = 0.0
            if exposure.get(dtype, 0.0) > 0:
                rate = sold.get(dtype, 0) / exposure[dtype]
            lost_q = rate * traffic_between(prof, dtype, a, b)
            lost_units = from_base(int(round(lost_q)), p["is_kg"])
            lost_ils = lost_units * p["price"]
            wh_level = level_at(wh_open[sku], wh_ev[sku], a)
            last_dn = ""
            for dd in delivery_dates:
                if dd <= date:
                    last_dn = dd
            if wh_level > 0:
                cause = "Shelf empty, warehouse had stock (restock timing)"
            elif (sku, last_dn) in short:
                cause = "Warehouse empty after short delivery " + short[(sku, last_dn)]
            else:
                cause = "Warehouse empty (order too small)"
            hours = (b - a).total_seconds() / 3600.0
            detail.append([date, DAY_NAMES[a.weekday()], sku, p["name_en"], a.strftime("%H:%M"), b.strftime("%H:%M"),
                           round(hours, 2), from_base(wh_level, p["is_kg"]), cause, round(lost_units, 3), r2(lost_ils), z_id])
            if sku not in per_sku:
                per_sku[sku] = [set(), 0.0, 0.0]
            per_sku[sku][0].add(date)
            per_sku[sku][1] += hours
            per_sku[sku][2] += lost_ils
    write_csv("stockouts_detail.csv", ["date", "weekday", "sku", "name", "empty_from", "empty_to", "hours_empty",
                                       "warehouse_qty_at_start", "cause", "est_lost_qty", "est_lost_sales_ils_incl_vat", "z_report"], detail)
    rows = []
    for sku in per_sku:
        d, h, v = per_sku[sku]
        rows.append([sku, products[sku]["name_en"], len(d), round(h, 1), r2(v)])
    rows.sort(key=lambda x: -x[4])
    write_csv("stockouts_by_sku.csv", ["sku", "name", "stockout_days", "hours_empty", "est_lost_sales_ils_incl_vat"], rows)

    # Totals, by cause and by weekday
    product_days = 0
    hours_total = 0.0
    lost_total = 0.0
    cause_tot = {}
    wd_tot = {}
    for sku in per_sku:
        product_days += len(per_sku[sku][0])
    for row in detail:
        hours_total += row[6]
        lost_total += row[10]
        key = row[8]
        if key.startswith("Warehouse empty after short"):
            key = "Warehouse empty after short delivery"
        if key not in cause_tot:
            cause_tot[key] = [0, 0.0, 0.0]
        cause_tot[key][0] += 1
        cause_tot[key][1] += row[6]
        cause_tot[key][2] += row[10]
        if row[1] not in wd_tot:
            wd_tot[row[1]] = [0, 0.0, 0.0]
        wd_tot[row[1]][0] += 1
        wd_tot[row[1]][1] += row[6]
        wd_tot[row[1]][2] += row[10]
    kpi["stockout_product_days"] = product_days
    kpi["stockout_intervals"] = len(detail)
    kpi["stockout_hours"] = round(hours_total, 1)
    kpi["est_lost_sales_incl_vat"] = r2(lost_total)
    kpi["skus_with_stockout"] = len(per_sku)
    rows = []
    for key in cause_tot:
        n, h, v = cause_tot[key]
        rows.append([key, n, round(h, 1), r2(v)])
        tag = "restock" if key.startswith("Shelf") else ("short" if "short" in key else "order")
        kpi["lost_" + tag] = r2(v)
        kpi["hours_" + tag] = round(h, 1)
    rows.sort(key=lambda x: -x[3])
    write_csv("stockouts_by_cause.csv", ["cause", "intervals", "hours_empty", "est_lost_sales_ils_incl_vat"], rows)
    rows = []
    for name in WEEKDAY_ORDER:
        n, h, v = wd_tot.get(name, [0, 0.0, 0.0])
        rows.append([name, n, round(h, 1), r2(v)])
        kpi["lost_" + name] = r2(v)
    write_csv("stockouts_by_weekday.csv", ["weekday", "intervals", "hours_empty", "est_lost_sales_ils_incl_vat"], rows)
    return detail


# ---------- 4. waste, short shipments, count ----------
def inventory_findings(products: dict, lines: list, kpi: dict) -> None:
    """Summarize waste, supplier short-shipments and count differences."""
    waste = {}
    total = 0.0
    for w in read_csv("04_inventory/waste_log.csv"):
        v = float(w["value_ils"])
        total += v
        if w["sku"] not in waste:
            waste[w["sku"]] = [0.0, 0.0, []]
        waste[w["sku"]][0] += float(w["qty"])
        waste[w["sku"]][1] += v
        waste[w["sku"]][2].append(w["waste_id"])
    delivered = {}
    for dn in read_csv("03_purchasing/delivery_notes.csv"):
        delivered[dn["sku"]] = delivered.get(dn["sku"], 0.0) + float(dn["qty_delivered"])
    rows = []
    for sku in waste:
        q, v, ids = waste[sku]
        pct = round(100.0 * q / delivered[sku], 1) if delivered.get(sku, 0) > 0 else ""
        uniq = []
        for i in ids:
            if i not in uniq:
                uniq.append(i)
        rows.append([sku, products[sku]["name_en"], products[sku]["category"], round(q, 3), r2(v), pct, ";".join(uniq)])
    rows.sort(key=lambda x: -x[4])
    write_csv("waste_by_sku.csv", ["sku", "name", "category", "qty_wasted", "value_at_cost_ils", "pct_of_delivered_qty", "waste_ids"], rows)
    kpi["waste_value"] = r2(total)
    kpi["waste_skus"] = len(waste)
    for row in rows[:5]:
        kpi["waste_" + row[0]] = row[4]
    cat = {}
    for row in rows:
        cat[row[2]] = cat.get(row[2], 0.0) + row[4]
    for c in cat:
        kpi["waste_cat_" + c] = r2(cat[c])

    # Supplier fill rate and short lines
    ordered_cost = 0.0
    delivered_cost = 0.0
    lines_ordered = 0
    short_rows = []
    for dn in read_csv("03_purchasing/delivery_notes.csv"):
        qo = float(dn["qty_ordered"])
        if qo <= 0:
            continue
        lines_ordered += 1
        c = products[dn["sku"]]["cost"]
        ordered_cost += qo * c
        delivered_cost += float(dn["qty_delivered"]) * c
        if float(dn["qty_short"]) > 0:
            short_rows.append([dn["dn_id"], dn["delivery_date"], dn["sku"], dn["name_en"], dn["qty_ordered"],
                               dn["qty_delivered"], dn["qty_short"], r2(float(dn["qty_short"]) * c)])
    write_csv("short_shipments.csv", ["dn_id", "delivery_date", "sku", "name", "qty_ordered", "qty_delivered", "qty_short", "short_value_at_cost_ils"], short_rows)
    kpi["order_lines"] = lines_ordered
    kpi["short_lines"] = len(short_rows)
    zero = 0
    short_val = 0.0
    for row in short_rows:
        short_val += row[7]
        if float(row[5]) == 0:
            zero += 1
    kpi["short_lines_zero_delivered"] = zero
    kpi["short_value_at_cost"] = r2(short_val)
    kpi["fill_rate_value_pct"] = round(100.0 * delivered_cost / ordered_cost, 2)

    # Count differences
    diff_rows = []
    dtot = 0.0
    dunits = 0.0
    for c in read_csv("04_inventory/stock_count_2026-11-30.csv"):
        if float(c["difference_qty"]) != 0:
            dtot += float(c["difference_value_ils"])
            dunits += float(c["difference_qty"])
            diff_rows.append([c["sku"], c["name_en"], c["location"], c["book_qty"], c["counted_qty"], c["difference_qty"], c["difference_value_ils"]])
    write_csv("count_differences.csv", ["sku", "name", "location", "book_qty", "counted_qty", "difference_qty", "difference_value_ils"], diff_rows)
    kpi["count_diff_value"] = r2(dtot)
    kpi["count_diff_units"] = int(dunits)
    kpi["count_diff_skus"] = len(diff_rows)


# ---------- 5. load vs staffing, labor hours ----------
def load_and_staff(receipts: dict, kpi: dict) -> None:
    """Compare receipts per hour with people on site, and check working hours."""
    ts = read_csv("05_workforce/timesheets.csv")
    staff = {}
    hours_by = {}
    days_by = {}
    max_day = {}
    week_hours = {}
    for t in ts:
        a = datetime.strptime(t["start"], "%Y-%m-%d %H:%M")
        b = datetime.strptime(t["end"], "%Y-%m-%d %H:%M")
        h = float(t["hours"])
        e = t["employee"]
        hours_by[e] = hours_by.get(e, 0.0) + h
        days_by[e] = days_by.get(e, 0) + 1
        if h > max_day.get(e, 0.0):
            max_day[e] = h
        week = a.isocalendar()[1] if a.weekday() != 6 else (a + timedelta(days=1)).isocalendar()[1]
        week_hours[(e, week)] = week_hours.get((e, week), 0.0) + h
        t0 = a
        while t0 < b:
            key = (t["date"], t0.hour)
            if key not in staff:
                staff[key] = []
            staff[key].append(e)
            t0 = t0 + timedelta(hours=1)
    for e in hours_by:
        kpi["hours_" + e] = round(hours_by[e], 2)
        kpi["days_" + e] = days_by[e]
        kpi["max_day_hours_" + e] = max_day[e]
    days_over_12 = 0
    for t in ts:
        if t["employee"] == "Matan" and float(t["hours"]) > 12:
            days_over_12 += 1
    kpi["matan_days_over_12h"] = days_over_12
    full_weeks = []
    for (e, w) in week_hours:
        if e == "Matan":
            full_weeks.append(week_hours[(e, w)])
    kpi["matan_max_week_hours"] = max(full_weeks)
    write_csv("labor_hours.csv", ["employee", "hours_nov", "days_worked", "max_hours_one_day"],
              [["George", hours_by["George"], days_by["George"], max_day["George"]],
               ["Matan", hours_by["Matan"], days_by["Matan"], max_day["Matan"]],
               ["Aviv", hours_by["Aviv"], days_by["Aviv"], max_day["Aviv"]]])

    # Receipts per hour by weekday and people on site
    cnt = {}
    dates = {}
    for r in receipts.values():
        name = DAY_NAMES[r["dt"].weekday()]
        cnt[(name, r["dt"].hour)] = cnt.get((name, r["dt"].hour), 0) + 1
        if name not in dates:
            dates[name] = set()
        dates[name].add(r["date"])
    ppl = {}
    for (date, hour) in staff:
        name = DAY_NAMES[datetime.strptime(date, "%Y-%m-%d").weekday()]
        if date == "2026-11-30":
            continue
        ppl[(name, hour)] = ppl.get((name, hour), 0) + len(staff[(date, hour)])
    rows = []
    peak = {}
    for name in WEEKDAY_ORDER:
        for hour in range(7, 23):
            if (name, hour) not in cnt:
                continue
            n_days = len(dates[name])
            avg = cnt[(name, hour)] / n_days
            n_staff_days = n_days - 1 if name == "Mon" else n_days
            people = ppl.get((name, hour), 0) / n_staff_days
            rows.append([name, "%02d:00" % hour, round(avg, 1), round(people, 1), round(avg / people, 1) if people else ""])
            if avg > peak.get(name, (0, 0))[1]:
                peak[name] = (hour, avg)
    write_csv("load_vs_staff_by_hour.csv", ["weekday", "hour", "avg_receipts", "avg_people_on_site", "receipts_per_person"], rows)
    for name in peak:
        kpi["peak_hour_" + name] = "%02d:00" % peak[name][0]
        kpi["peak_receipts_" + name] = round(peak[name][1], 1)
    # Evening (17-21) Sun-Wed: people and receipts
    ev = 0.0
    evn = 0
    for row in rows:
        if row[0] in ("Sun", "Mon", "Tue", "Wed") and row[1] in ("17:00", "18:00", "19:00", "20:00"):
            ev += row[2]
            evn += 1
    kpi["evening_sunwed_avg_receipts_per_hour"] = round(ev / evn, 1)


# ---------- 6. cash flow ----------
def cash_flow(kpi: dict) -> None:
    """Track bank balance, cash held in the store, and money due in December."""
    bank = read_csv("06_finance/bank_statement_2026-11.csv")
    low = None
    for b in bank:
        v = float(b["balance_ils"])
        if low is None or v < low[0]:
            low = (v, b["line_id"], b["date"])
    kpi["bank_min"] = low[0]
    kpi["bank_min_line"] = low[1]
    kpi["bank_min_date"] = low[2]
    # Cash held in the store at each closing (cash sales minus deposits)
    zs = read_csv("02_sales/z_reports.csv")
    deps = read_csv("06_finance/cash_deposits.csv")
    held = 16500.0
    peak = (0.0, "")
    rows = []
    for z in zs:
        for d in deps:
            if d["date"] <= z["date"] and d.get("_used") is None:
                held -= float(d["amount_ils"])
                d["_used"] = True
        held += float(z["cash_ils"])
        rows.append([z["date"], z["z_id"], r2(held)])
        if held > peak[0]:
            peak = (r2(held), z["date"])
    write_csv("cash_in_store_by_day.csv", ["date", "z_id", "undeposited_cash_after_close_ils"], rows)
    kpi["cash_in_store_peak"] = peak[0]
    kpi["cash_in_store_peak_date"] = peak[1]
    # December obligations (from the open items in the books)
    due = 0.0
    for inv in read_csv("03_purchasing/supplier_invoices.csv"):
        due += float(inv["total_ils"])
    kpi["sapaki_nov_invoices_total"] = r2(due)


# ---------- 7. Sunday weakness ----------
def sunday_mix(products: dict, receipts: dict, lines: list, kpi: dict) -> None:
    """Compare average daily sales per category on Sunday vs Mon-Wed."""
    per = {}
    days = {"Sun": set(), "MonWed": set()}
    for ln in lines:
        r = receipts[ln["receipt_id"]]
        name = DAY_NAMES[r["dt"].weekday()]
        if name == "Sun":
            grp = "Sun"
        elif name in ("Mon", "Tue", "Wed"):
            grp = "MonWed"
        else:
            continue
        days[grp].add(r["date"])
        c = products[ln["sku"]]["category"]
        per[(grp, c)] = per.get((grp, c), 0.0) + float(ln["line_total_ils"])
    cats = []
    for (g, c) in per:
        if c not in cats:
            cats.append(c)
    rows = []
    gap_total = 0.0
    for c in cats:
        s = per.get(("Sun", c), 0.0) / len(days["Sun"])
        m = per.get(("MonWed", c), 0.0) / len(days["MonWed"])
        gap_total += m - s
        rows.append([c, r2(s), r2(m), r2(s - m), round(100.0 * (s - m) / m, 1) if m else ""])
    rows.sort(key=lambda x: x[3])
    write_csv("sunday_vs_monwed_by_category.csv", ["category", "avg_sun_ils", "avg_mon_wed_ils", "diff_ils", "diff_pct"], rows)
    kpi["sunday_gap_per_day"] = r2(gap_total)
    for row in rows:
        kpi["sun_diff_pct_" + row[0].replace(" ", "_")] = row[4]


def main() -> None:
    """Run all analyses and write kpis.csv plus the detail tables."""
    kpi = {}
    products = load_products()
    receipts = load_receipts()
    lines = read_csv("02_sales/receipt_lines.csv")
    sales_kpis(products, receipts, lines, kpi)
    books_kpis(kpi)
    stockout_analysis(products, receipts, lines, kpi)
    inventory_findings(products, lines, kpi)
    load_and_staff(receipts, kpi)
    cash_flow(kpi)
    sunday_mix(products, receipts, lines, kpi)
    rows = []
    for k in kpi:
        rows.append([k, kpi[k]])
    write_csv("kpis.csv", ["kpi", "value"], rows)
    for k in kpi:
        print(k, "=", kpi[k])


if __name__ == "__main__":
    main()
