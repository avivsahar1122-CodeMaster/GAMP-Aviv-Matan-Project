# run_outputs – Super-agent characterization run (Demo 1)

Re-create all tables: `python3 02_super_agent/run_outputs/analysis.py` (reads only `FreshCorner-Demo/`).

| File | What it is |
|---|---|
| [analysis.py](analysis.py) | The analysis script; computes every number used in `../characterization.md` |
| [kpis.csv](kpis.csv) | All headline KPIs (key, value) – the reference for checking the characterization |
| [weekday_pattern.csv](weekday_pattern.csv) | Receipts, sales and basket size per weekday |
| [margin_by_category.csv](margin_by_category.csv) | Net sales, cost of units sold and margin per category |
| [stockouts_detail.csv](stockouts_detail.csv) | Every empty-shelf interval (rebuilt shelf stock), cause and estimated lost sales |
| [stockouts_by_sku.csv](stockouts_by_sku.csv) / [stockouts_by_cause.csv](stockouts_by_cause.csv) / [stockouts_by_weekday.csv](stockouts_by_weekday.csv) | Stockout roll-ups |
| [sunday_vs_monwed_by_category.csv](sunday_vs_monwed_by_category.csv) | Sunday vs Mon–Wed daily sales per category |
| [waste_by_sku.csv](waste_by_sku.csv) | Expired-goods waste per product |
| [short_shipments.csv](short_shipments.csv) | Sapaki delivery lines delivered short |
| [count_differences.csv](count_differences.csv) | Month-end count differences |
| [labor_hours.csv](labor_hours.csv) | Hours per person in November |
| [load_vs_staff_by_hour.csv](load_vs_staff_by_hour.csv) | Receipts per hour vs people on site, by weekday |
| [cash_in_store_by_day.csv](cash_in_store_by_day.csv) | Undeposited cash in the store after each close |
| [owner_persona.md](owner_persona.md) | Simulated owner (George) used for the interview |
| [owner_interview.md](owner_interview.md) | Owner interview transcript (10 questions) |
| `work_meeting_2026-12-10_transcript.md` | Simulated work meeting between George and the super-agent (decisions and open gaps; summary in Phase 9) |

Lost sales are a **model estimate** (demand rate while the shelf was stocked × customer traffic during empty-shelf time); they do not count customers who left without buying.
