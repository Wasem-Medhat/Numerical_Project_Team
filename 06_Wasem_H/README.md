# Smart Server Power Monitor
CSC4104 Numerical Methods team project

A simulated server warms up under increasing load. The tool checks a sensor
reading, fills a gap, estimates the trend and change rate, finds when power
crosses 3.2 kW, totals energy, and forecasts one hour ahead.

## Run on Windows or Linux
From this folder, using Python 3.10 or newer:
```bash
python -m pip install -r requirements.txt
python main.py
python -m pytest -q
```
Use `py` in place of `python` on Windows if needed. No Internet or credentials
are needed after dependencies are installed. To reproduce the raw CSV, run
`python generate_data.py`. To keep a new run separate, use
`python main.py --out rerun`. Keep the original `data/raw.csv` unchanged for
submission; the generator reproduces it deterministically.

## Data and outputs
Read [the data card](data/DATA_CARD.md) for generation, units, QC and edits.
The default command writes the clean CSV, residuals, complete forecast paths,
plots, and detailed numeric results to `outputs/`. `data/data.csv` is the
cleaned snapshot from that default run. `outputs/pytest.txt` is the test
summary. The report and slides are distributed separately to protect student IDs.

## Code map and rehearsal
| Role | Module | Explain and show |
|---|---|---|
| A | `quality.py`, `generate_data.py` | Calibration: 4% is accepted at 5%; raw versus cleaned rows |
| B | `interpolation.py` | Fill 1.7 h; why 5.1 h is lower confidence |
| C | `trend.py` | Fit the slope, then inspect curved residuals |
| D | `roots.py` | Sign-changing bracket, rejected bracket, Newton iteration count |
| E | `rates.py` | Four finite differences and the small-step rounding demonstration |
| F | `integration.py` | kW × h = kWh; reject odd intervals or irregular spacing in Simpson |
| G | `ode.py` | Two values of h, exact solution, method versus model error |
| H | `main.py`, `tests/` | Run the pipeline, show test cases, explain the final decision |

## Proposed responsibilities (alphabetical)

| Name | Role | Responsibility | Files |
|---|---|---|---|
| Antony Nashed Rady Nashed | A | Generate and clean sensor data, check calibration and error tolerance | common.py generate_data.py quality.py data |
| Bishoy Ashraf Fathy | B+C | Fill the gap, explain extrapolation, fit the trend and inspect residuals | interpolation.py trend.py |
| George Magdy Nagib | D | Compare bisection and Newton, check invalid brackets and iteration counts | roots.py |
| Joly Hany Makram | E | Estimate derivatives and explain step size, noise and rounding | rates.py |
| Rolan Nader Farouk | F+G | Compare trapezoids with Simpson and forecast with Euler and RK4 | integration.py ode.py |
| Wasem Medhat Ramzy | H | Integrate the pipeline, run tests, check outputs and coordinate documentation | main.py requirements.txt pytest.ini tests outputs README.md |

Each member should review the assigned code, verify the related tests and explain the results. The test suite is centrally maintained in tests/test_methods.py. Confirm the six-person arrangement with the instructor.

## AI assistance
ChatGPT organized the distribution packages and drafted this role table.

## Method sources

- CSC4104 Team Project Brief, sections 1–7.
- Numerical Methods Lectures 1, 3, 4, 5, 6, 7 and 8 for the individual
  method formulas and validation examples; Lecture 9 for the integrated flow.
