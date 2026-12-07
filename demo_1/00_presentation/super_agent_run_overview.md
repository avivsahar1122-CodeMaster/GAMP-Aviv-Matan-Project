# Super-Agent Run – What Happened and What It Found

**GAMP – Aviv & Matan Project · Demo 1, Part 2 · Prepared for the mentor meeting on December 21, 2026**
Business: FreshCorner, the fictional supermarket (see [`business_overview.md`](business_overview.md)). Data: November 2026.

## What we did
We ran the super-agent on the store as if it had just been given access to a new business. The run was deliberately short, about 5–10 minutes of reading, questions and analysis, to show the flow rather than depth.

| Step | What the super-agent did | Output |
|---|---|---|
| 1. Read the documents | Read the month's documents and computed basic KPIs with a small script (sales by day, waste, short deliveries, stock count, staffing vs load, empty shelves) | [`analysis.py`](../02_super_agent/run_outputs/analysis.py) + KPI tables |
| 2. Interview the owner | Asked only what the data could not answer: 10 questions, highest uncertainty first. The owner was played from a persona written **before** the interview | [`owner_interview.md`](../02_super_agent/run_outputs/owner_interview.md) |
| 3. Quick market check | Two web searches on neighborhood grocery stores in Tel Aviv | Phase 3 in the characterization |
| 4. Findings and agents | Ranked automation opportunities and designed 3 helper agents | Phase 7 |
| 5. Validation | Showed the findings to the owner; each one confirmed, corrected or postponed | Phase 8 |
| 6. Work meeting | Meeting between the manager and the super-agent; decisions and open gaps documented | [`work_meeting_2026-12-10_transcript.md`](../02_super_agent/run_outputs/work_meeting_2026-12-10_transcript.md), Phase 9 |

Full record: [`characterization.md`](../02_super_agent/characterization.md). Every finding cites the file it comes from, is tagged by source (data / owner / external), and has a confidence level.

**Example questions the super-agent asked:** "Which tasks eat most of your week?" · "How do you decide how much to order?" · "The data shows Sunday sales are the lowest of the week. Why, in your view?" · "What would you let an agent do without asking you?"

## What the super-agent concluded about the business
1. **Empty shelves cost far more than waste.** Expired goods: 1,776 ILS. Estimated sales lost to empty shelves: about **25,990 ILS** (220 product-days, 33 of 40 products). This is an estimate (medium confidence).
2. **The main cause is ordering, not the supplier.** Orders that were too small explain ~13,895 ILS, refill timing ~6,170 ILS, short deliveries from Sapaki ~5,925 ILS. Sapaki delivered 98% of what was ordered.
3. **Sunday is not quiet, it is empty-shelved.** It has as many customers as Mon–Wed, but the average receipt is 59 ILS instead of 71–76. The Wednesday order must last Thursday, Friday and Sunday. Sunday and Friday carry ~21,700 ILS of the estimated loss.
4. **Challah is both wasted and missing.** It is thrown away early in the week and runs out by ~08:00 on Fridays (largest single loss, ~5,808 ILS).
5. **One employee carries the store, beyond the legal limit.** Matan worked 385 hours in November, more than 12 hours on 22 days, with no overtime premium in payroll.

**Where the owner was wrong (Contradiction Log):** the owner blamed the supplier for running out, and believed fewer customers come on Sunday. The data showed otherwise, and the owner accepted both after seeing it. On waste, the owner was right: it is small.

## Recommended automations
| Priority | Automation | Why |
|---|---|---|
| 1 | Day-aware ordering, automatic re-order of short deliveries | Biggest share of lost sales; ~2 h/week of the manager's time |
| 2 | Refill plan (extra Friday 08:00 challah refill, evening refill before the rush) | Cheap fix for ~6,170 ILS of refill-timing losses |
| 3 | Legal shift plan matched to the busy hours | Removes legal exposure; costs money, so it is the owner's decision |
| 4 | Weekly one-page owner report and due-date reminders | Saves paperwork; earlier warnings |

## Proposed helper agents
| Agent | Does | Needs the owner's approval for | Status after the meeting |
|---|---|---|---|
| **Ordering & Inventory** | Draft orders twice a week, refill lists, short-delivery alerts | Sending any order to the supplier | Approved as a pilot |
| **Staffing & Shift** | Legal weekly schedule matched to load, hours alerts | Publishing the schedule, any extra cost | On hold (waiting for the bookkeeper's cost estimate) |
| **Bookkeeping & Reporting** | Weekly KPI report, reminders (salaries Dec 9, VAT Dec 15, supplier Dec 30) | Nothing: read and report only, never pays | Approved |

## Open tasks after the work meeting
| # | Gap | Owner |
|---|---|---|
| G1 | No web presence: a landing page was requested by the manager | Super-agent |
| G2 | Missing details: VAT number, supplier ordering contact, bookkeeper's email | Manager |
| G3 | How the manager approves orders (WhatsApp, email…) not decided | Manager + super-agent |
| G4 | Decision on Matan's hours, waiting for the bookkeeper | Manager + bookkeeper |
| G5 | Two-week "item missing" test to measure lost sales directly | Super-agent + Matan |
| G6 | Food safety and power-outage risks not checked | Super-agent |

**Next step:** solve G1 end to end (gap → task → agent → landing page → documentation updated), to show how an open gap from a meeting turns into a finished result.

## Limits of this run
- The owner's answers are simulated from a persona; contact details in the interview are fictional.
- Lost sales are an estimate built from sales rates and customer traffic. The hidden ground truth (not shown to the super-agent) will let us check how close it got.
- Market research and the labor-law limits rest on a few secondary sources only.
