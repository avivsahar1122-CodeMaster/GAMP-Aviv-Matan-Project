# Meeting Summary #3 – Demo 1 Review
**Date:** December 21, 2026  
**Participants:** George Kour (Mentor), Aviv Sahar, Matan Guetta

## Overview
We presented Demo 1: FreshCorner, a fictional supermarket with one month of generated business documents, and the super-agent's characterization run on it. The discussion focused on how realistic the approach is and on which inputs the agent really needs.

## Decisions
- We will focus on the **realism** direction (closest to our product and to the direction we chose), not on building a benchmark.
- Next step: move from generated data to a **real business**.

## Mentor Feedback
- **Realism:** What output did we get relative to the input? Do real businesses actually have this kind of data? Are the agent's working assumptions realistic?
- **Benchmark:** An alternative direction: "I define a game", i.e. using the simulation we built as a benchmark to measure other agents.
- **Main data source:** What is the main source of the information the agent receives?
- **The banana example:** From banana order quantities, banana deliveries and average consumption alone, you can infer when bananas ran out because of under-ordering. The point: ask how to **minimize the inputs** the agent needs.
- **Low barrier to entry:** The higher the barrier to entry, the harder it is to recruit businesses. The key is a low barrier to entry.
- **Idea:** Try to pull data from Rivhit (רווחית), an accounting system used by Israeli accountants.

## Action Items
| Task | Owner | Due |
|---|---|---|
| Observe a real business and collect its receipts | Aviv & Matan | Next meeting |
| Map the minimal set of inputs the agent needs, aiming for the lowest possible barrier to entry | Aviv & Matan | Next meeting |
| Check whether data can be pulled from Rivhit | Aviv & Matan | Next meeting |

## Next Meeting
**Monday, December 28, 2026, 16:00**
