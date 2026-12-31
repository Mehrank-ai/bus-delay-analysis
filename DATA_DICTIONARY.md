# Data dictionary

Real data: [Bus Breakdown and Delays](https://data.cityofnewyork.us/d/ez4e-fazm), NYC Open Data. Four school years are used, 2022-2023 to 2025-2026. They held 353,878 rows when downloaded on 29 December 2026. Your download may differ slightly because the city can update records.

## Main table: `bus_main.csv` (one row per reported incident)

| Column | Type | Unit | Allowed values | Source |
|---|---|---|---|---|
| school_year | text | | 2022-2023 to 2025-2026 | Real |
| busbreakdown_id | integer | | Unique; repeats are removed | Real, primary key |
| run_type | text | | Special Ed AM Run, General Ed PM Run, Pre-K/EI and others | Real |
| bus_no | text | | Bus number | Real |
| route_number | text | | Such as Q002 | Real |
| reason | text | | Heavy Traffic, Mechanical Problem, Won't Start and others; can be blank | Real |
| schools_serviced | text | | School codes separated by commas | Real |
| occurred_on | timestamp | New York local time | Within the school year | Real |
| created_on, informed_on | timestamp | New York local time | | Real |
| boro | text | | Five boroughs, nearby counties and states, All Boroughs; can be blank | Real, links to borough table |
| bus_company_name | text | | Company name; spellings vary | Real |
| how_long_delayed | text | minutes | 0-15, 16-30, 31-45, 46-60, 61-90 Min; can be blank | Real |
| number_of_students_on_the_bus | integer | students | 0 to 100 accepted; larger is treated as an error | Real |
| has_contractor_notified_schools | text | | Yes, No | Real |
| has_contractor_notified_parents | text | | Yes, No | Real |
| have_you_alerted_opt | text | | Yes, No | Real |
| incident_number | text | | Mostly blank | Real |
| last_updated_on | timestamp | | 1900-01-01 appears as a placeholder | Real |
| breakdown_or_running_late | text | | Breakdown, Running Late | Real |
| school_age_or_prek | text | | School-Age, Pre-K | Real |
| sim_funding_per_student | decimal | US dollars per trip | 1 or more | **Simulated** |
| sim_cost_per_student | decimal | US dollars per trip | 1 or more | **Simulated** |
| sim_channel | text | | Phone, App, Email | **Simulated** |
| sim_parent_comment | text | | One of 9 sentences | **Simulated** |
| sim_rating | integer | stars | 1 to 5, matches the mood of the comment | **Simulated** |

## Calculated columns

| Column | Type | Unit | Rule |
|---|---|---|---|
| delay_minutes | decimal | minutes | Middle of the recorded range: 16-30 becomes 23. "More than 90" is set to 105, an assumption |
| is_long_delay | 0 or 1 | | 1 when delay_minutes is over 30 |
| boro_clean | text | | "Nassau" becomes "Nassau County"; blank and "All Boroughs" become "Unknown" |
| reason_clean | text | | Two spellings of "Won't Start" and of "Late return from Field Trip" are joined; blank becomes "Unknown" |
| company_clean | text | | Capitals; brackets, punctuation and endings such as INC removed; four spellings of Phillip Bus Service and two of Careful Bus joined |
| students_clean | integer | students | Counts over 100 become missing |

## Borough table: `borough_lookup.xlsx`

| Column | Type | Unit | Allowed values | Source |
|---|---|---|---|---|
| boro_name | text | | 12 areas | Made by hand, primary key; links to boro_clean |
| latitude, longitude | decimal | degrees | Approximate centre of the area | Made by hand |
| area_type | text | | NYC borough, Outside NYC | Made by hand |

"Unknown" is left out of this table on purpose, so the joins in step 2.7 have unmatched rows to find.

## Weather table: `weather.csv` (one row per day)

Real data: NOAA daily summaries, station USW00094728 (Central Park, New York).

| Column | Type | Unit | Allowed values |
|---|---|---|---|
| date | date | | Primary key; links to the date of occurred_on |
| rain_mm | decimal | millimetres | 0 or more |
| snow_mm | decimal | millimetres | 0 or more |
| tmax_c, tmin_c | decimal | degrees Celsius | |

One station stands in for the whole area.

## Feature columns (`src/features.py`)

| Column | Meaning |
|---|---|
| hour, weekday, month | Taken from occurred_on. Weekday 1 is Sunday |
| company_avg30, company_avg90, company_n30, company_n90 | Average delay and number of incidents for that company in the previous 30 and 90 days. The current day is never included |
| boro_..., run_... | The same for borough and run type |
| student_minutes | delay_minutes x students_clean, only where 1 or more students were recorded |

## How the simulated columns were made

Script: `scripts/02_add_simulated_columns.py`, seed 7. No rows are simulated.

- **Funding:** base of $32 for Special Ed runs and $14 for other runs, plus random variation (standard deviation $2).
- **Cost:** base of $26 for Special Ed and $11 for others, plus $4 when the borough is outside the five NYC boroughs or unknown, plus random variation (standard deviation $2.50).
- **Channel:** random, 50% Phone, 35% App, 15% Email.
- **Parent comment:** chosen from 9 written sentences by length of delay. 20% get a random mood instead, so the text does not simply repeat the delay.

These base values are invented. Revenue, profit and comment sentiment built on them are practice results, not findings about New York City.

## Known limits

- The data records ranges, so no model can be exact to the minute.
- Every breakdown record (19,666) has a blank how_long_delayed, and every running-late record has one. Delay results therefore describe running-late incidents only. Blanks must not be filled with an average.
- About two-thirds of records show 0 students. It is not known whether those buses were empty or the count was not entered.
- Removing brackets from company names joins contracts such as "L & M BUS CORP (A)" and "L & M BUS CORP." into one company.
