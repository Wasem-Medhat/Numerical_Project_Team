# Data card: synthetic server power (CSC4104)
- Source: local reproducible generator [generate_data.py](../generate_data.py);
  no external URL or download applies. Generated 14 December 2026 (UTC).
- 51 equally spaced timestamps, 0.0 to 5.0 hours inclusive, spacing 0.1 h
  (six minutes). Power is in kW. Time zero is scenario start, not a clock time.
- Reference curve: P(t) = 4 - 3 exp(-0.45 t) kW. The baseline is 1 kW,
  plateau is 4 kW, and the generator's response constant is 0.45 /h.
- Seed: 4104. Ordinary observations have independently drawn multiplicative
  noise uniformly between -2% and +2%, with power stored to 12 decimals.
- Two deliberate overrides: power at 1.0 h uses exactly +4% before storage
  rounding (calibration case); power at 1.7 h is withheld (single missing value).
- Raw preservation: raw.csv is the unchanged output of the generator.
  data.csv is the cleaned snapshot produced by main.py. The pipeline sorts
  by time and rejects duplicate, irregular, negative, or non-finite data,
  and invalid missingness. No raw values are manually edited afterward.
- Cleaning: keep the 1.0 h calibration reading because its 4% error is within
  the 5% tolerance; replace only the blank at 1.7 h with an interpolated
  estimate. The cleaned CSV retains a status per row. The demonstration
  extrapolation at 5.1 h is never fed back into the dataset.
- Separation: the 1 and 4 kW engineering assumptions and the last observed
  power calibrate the decision and forecast model. The simulator's 0.45 /h
  is used for independent exact checks, not to calibrate that model.
- Scope: one simulated ramp. The results do not prove performance on a real
  server. A genuine alarm would require a trusted meter, repeated runs and
  explicit treatment of real load and measurement uncertainty.
