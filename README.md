# Bus Route 5 test instances

Test instances for the electric airport shuttle between Mae Fah Luang–Chiang Rai International Airport (CEI) and Chiang Rai Bus Terminal 2 (T2).

Files are in `16_hours_case/` and are named `tc_<CEI pax/day>_<T2 pax/day>_<max wait in minutes>_<number of buses>.json`.

One time period is 2 minutes, so the 16-hour operating day (06:00–22:00) has 480 periods.

| Field | Meaning |
|---|---|
| `T` | Range of time periods (`0:480`) |
| `L` | Headway parameter: at most one departure from a terminal in any `L + 1` consecutive periods |
| `tau` | Travel time between the terminals in periods (20 = 40 minutes) |
| `c_max` | Bus capacity (passengers) |
| `w_max` | Maximum waiting time in periods (30 = 60 minutes) |
| `B` | Bus indices |
| `arrivals` | Arrival period of each passenger at `CEI` and at `T2` (passenger id → period) |

All files for the same demand scenario share the same passenger arrivals.

## Flight-driven instances

`flight_driven/` holds the flight-driven demand instances (arrivals follow a weekday flight schedule at CEI), their generator, and the code and results of the aggregated formulation solved with HiGHS. See `flight_driven/README.md`.
