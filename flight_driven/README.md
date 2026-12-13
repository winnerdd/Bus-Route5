# Flight-driven demand instances

Author: Nawin Yanpirat

Normal demand (1,000 passengers per day at CEI and 500 at Terminal 2) whose arrival times follow a representative weekday flight schedule at CEI instead of a homogeneous Poisson process. These are the instances of the flight-driven scenario in the paper (Figure 1b and Table 5).

## Files

- `tc_flight_1000_500_60_<buses>.json` for 5 to 9 buses. The format and parameters are the same as in `16_hours_case/` (480 two-minute periods, `tau` = 20, `c_max` = 20, `w_max` = 30 periods = 60 minutes). All five files share the same passenger arrivals; only `B` differs. The models in the paper allow at most one departure from each terminal per period (L = 0).
- `gen_flight_instances.py`: the generator. `python3 gen_flight_instances.py` rewrites the five files (seed 2026) and prints the hourly arrivals.
- `compact_model/`: the aggregated formulation of Section 2.8 of the paper, solved with HiGHS, with its results. See `compact_model/README.md`.

## Flight schedule

Local time, compiled from public flight-tracking data on 2026-12-10.

- 20 arrivals: 07:55, 08:20, 09:30, 09:40, 09:50, 10:05, 10:45, 11:55, 13:10, 14:00, 14:50, 14:55, 15:40, 16:00, 16:55, 18:20, 18:45, 19:25, 19:35, 19:55
- 22 departures: 08:30, 08:55, 09:55, 10:10, 10:15, 10:30, 11:10, 11:15, 12:35, 13:25, 14:00, 14:25, 14:40, 15:30, 16:10, 16:35, 17:40, 18:55, 19:15, 20:00, 20:05, 20:30 (10:10, 15:30, 16:35, and 20:30 are inferred from the turnaround of the matching arrival)

## Generation

- CEI: each of the 1,000 passengers picks an arriving flight uniformly at random and reaches the bus stop 10 to 40 minutes after landing (uniform).
- Terminal 2: each of the 500 passengers picks a departing flight uniformly at random and reaches Terminal 2 110 to 170 minutes before departure (uniform). Arrivals before 06:00 are set to period 0.

Between 09:40 and 11:08 (periods 110 to 154), 242 passengers arrive at CEI and must leave by 12:08. A bus can leave CEI at most twice in that window, so six buses offer only 240 seats, and carrying every passenger within 60 minutes takes at least seven buses.
