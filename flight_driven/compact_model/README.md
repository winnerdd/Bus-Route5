# Compact (bus-aggregated) model for the flight-driven instances

Author: Nawin Yanpirat
Date: 2026-12-13

## What this is
Because all buses are identical, the passenger-assignment MILP of the paper can be written without the bus index:
`y[t]`, `y2[t]` (a bus departs from CEI / Terminal 2 in period t), `n[t]`, `n2[t]` (buses available at each terminal),
and `f[a,t]` (passengers who arrived in period a and board the departure at t). It is equivalent to the model of the paper
(at most one departure per terminal per period, L = 0), has no symmetry among buses, and solves the flight-driven
instances to proven optimality in minutes with the open-source solver HiGHS.

Requirements: Python 3 with `pip install highspy numpy scipy`. Runs used HiGHS 1.16.1, one thread per run, on a four-core cloud server.

## Files
- `compact_model.py`: builds and solves the model (`build`, `solve`, `extract`, `summarize`).
- `verify.py`: independent check of a schedule. It assigns every departure to an individual bus and replays first-come, first-served boarding.
- `run_case.py <instance.json> <buses> <time limit s> <tag> [--unserved U]`: solves one case, verifies it, writes `results/<tag>.json` and the HiGHS log.
  A cost of 0.001 per departure is added so that, among schedules with the same squared waits, the one with the fewest trips is chosen.
  With `--unserved U`, at most U passengers may be left uncarried (second step of the service-level analysis).
- `max_carried.py <instance.json> <buses> <time limit s>`: first step, minimizes the number of passengers not carried within 60 minutes.
- `fixed_headway.py`, `fixed_headway_carried.py`: best fixed-headway timetable (40 offsets) under the same rules.
- `robustness_draws.py <buses> <seed list> <time limit s>`: first step for other random draws of the flight-driven demand.
- `irr_model.py`, `irr_scenarios.py`: the cash-flow model of the paper and the IRR of each fleet.
- `schedule_stats.py`: trips, layovers, idle per layover and empty trips of a saved schedule, in the definitions of Tables 1-3.
- `run_case_start.py`: like `run_case.py`, but starts from a schedule saved in the old result format.
- `results/`: solutions (`flight_B*.json`), HiGHS logs, robustness logs, equivalence checks (`val_*.json`), `summary.csv`.

## Equivalence check (uniform instances of the paper, w_max as in the instance files)
| Instance | Buses | Paper (CPLEX, original form) | Compact form (HiGHS) | Time (s) |
|---|---|---|---|---|
| 750/500 | 5 | 18,553 | 18,552 | 17 |
| 500/500 | 5 | 15,002 | 15,001 | 14 |
| 750/500 | 6 | 12,061 | 12,061 | 13 |
| 500/500 | 6 | 9,072 | 9,072 | 12 |
| 1,000/500 | 7 | 10,300 | 10,300 | 26 |
| 1,000/1,000 | 8 | 10,288 | 10,288 | 10 |

The two differences of 1 are within CPLEX's default relative optimality tolerance of 1e-4. Trip counts and maximum waits also match.

## Flight-driven instance (seed 2026), all proven optimal
| Buses | Carried | Objective | Avg. wait (min) | Max. wait (min) | Trips (with passengers + empty) | Solve time (s) |
|---|---|---|---|---|---|---|
| 5 | 1,381 | 139,397 | 14.4 | 58 | 102 (90 + 12) | 134 + 893 |
| 6 | 1,464 | 118,645 | 11.9 | 58 | 120 (104 + 16) | 14 + 1,148 |
| 7 | 1,500 | 93,334 | 9.4 | 58 | 136 (115 + 21) | 427 |
| 8 | 1,500 | 50,248 | 6.3 | 54 | 148 (129 + 19) | 255 |
| 9 | 1,500 | 27,092 | 4.3 | 46 | 166 (142 + 24) | 128 |

For 5 and 6 buses the two times are the two steps (maximize passengers carried, then minimize squared waits).
CPLEX with the original form stopped after 24 hours at 95,738 / 51,160 / 27,429 for 7 / 8 / 9 buses (gaps 6.3% / 5.3% / 4.8%).

Passengers not carried with 5 buses, by hour of arrival at CEI: 09h 14, 10h 55, 15h 3, 18h 1, 19h 46. With 6 buses: 09h 3, 10h 26, 18h 1, 19h 6.
With first-come, first-served boarding and passengers leaving after 60 minutes, the same timetables carry the same numbers (1,381 and 1,464); the average waits are then 17.6 and 13.4 minutes.

## Fixed-headway timetables under the same rules (best of 40 offsets)
| Buses | Carried | Objective | Avg. wait | Max. wait | Trips |
|---|---|---|---|---|---|
| 5 | 1,360 | 186,896 | 17.5 | 60 | 115 |
| 6 | 1,440 | 172,594 | 15.9 | 60 | 140 |
| 7 | 1,478 | 127,700 | 12.8 | 60 | 161 |
| 8 | 1,500 | 109,524 | 11.1 | 60 | 184 |
| 9 | 1,500 | 63,549 | 8.5 | 46 | 208 |

## Other random draws, 5 buses (passengers not carried per day, all at CEI, all proven optimal)
Seeds 1–10: 87, 81, 90, 94, 102, 72, 72, 101, 92, 87 (mean 87.8). Seed 11: 83. Paper instance (seed 2026): 119.

## IRR at a fare of 25 THB (equity / project)
5 buses uniform 29.2% / 16.2%; 5 buses flight-driven 18.9% / 11.8% (21.6% / 13.0% at the mean of seeds 1–10);
6 buses 7.8% / 6.7%; 7 buses −2.9% / 1.3%. Annual ridership = 400,000 × share of CEI passengers carried + 182,500.

## Uniform-demand rows that hit the 24-hour limit in the paper, re-solved (all proven optimal)
| CEI/T2 | Buses | Paper (CPLEX, 24 h) | Compact form (HiGHS) | Time (s) | Avg. wait | Max. wait | Trips with passengers | Idle per layover (min) |
|---|---|---|---|---|---|---|---|---|
| 1,000/500 | 5 | 27,276 (gap 3.6%) | 27,086 | 656 | 6.944 | 24 | 111 | 1.283 |
| 1,000/1,000 | 5 | 42,444 (gap 6.2%) | 41,334 | 2,307 | 7.522 | 24 | 114 | 0.771 |
| 1,500/500 | 7 | 25,242 (gap 17.8%) | 21,647 | 242 | 5.349 | 16 | 157 | 0.520 |
| 1,500/500 | 8 | 11,374 (gap 4.6%) | 11,189 | 214 | 3.723 | 12 | 176 (+1 empty) | 1.018 |
| 1,500/500 | 9 | 7,979 (gap 1.7%) | 7,977 | 123 | 3.095 | 10 | 197 | 1.202 |
| 1,500/1,000 | 7 | no solution found | 26,184 | 658 | 5.285 | 16 | 157 | 0.533 |
| 1,500/1,000 | 8 | 14,101 (gap 1.8%) | 14,077 | 134 | 3.716 | 12 | 177 | 1.124 |
| 1,500/1,000 | 9 | 10,206 (gap 1.1%) | 10,172 | 51 | 3.125 | 10 | 201 | 0.729 |

Files `results/open_*.json`, statistics by `schedule_stats.py` (definitions of Tables 1-3), table in `results/summary_uniform_resolved.csv`.
The 1,000/1,000 five-bus run was started from the schedule CPLEX had found (`run_case_start.py`); the others started from scratch.
Tables 1, 3 and 4 of the paper keep the values obtained with the original form; a recomputation of all uniform instances in the compact form is reported separately.
