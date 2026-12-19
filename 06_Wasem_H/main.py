"""H: run all seven stages on one series and save reproducible evidence."""
import argparse
import csv
import json
from math import exp, log, sqrt
from pathlib import Path

from generate_data import SOURCE, IDLE, EQUILIBRIUM, TRUE_K, LIMIT, reference
from quality import error_report, load_sensor
from interpolation import interpolate
from trend import fit_line
from roots import bisection, newton
from rates import forward, backward, central, second_central
from integration import trapz, simpson
from ode import solve_euler, solve_rk4


def write_csv(path, columns, data):
    with path.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(columns)
        writer.writerows(data)


def run(raw=SOURCE, out_dir=None):
    # A. Validate raw data and inspect the known calibration error.
    raw_rows = load_sensor(raw)
    xs = [t for t, _, _ in raw_rows]
    calibrations = [(t, p) for t, p, note in raw_rows if note == "calibration"]
    if len(calibrations) != 1:
        raise ValueError("Expected exactly one marked calibration reading")
    tc, pc = calibrations[0]
    calibration = error_report(reference(tc), pc, 5)
    if not calibration[-1]:
        raise ValueError("The calibration reading failed the tolerance check")
    known_x = [t for t, p, _ in raw_rows if p is not None]
    known_y = [p for _, p, _ in raw_rows if p is not None]

    # B. Reconstruct one gap and demonstrate a lower-confidence extension.
    gap_index = next(i for i, (_, p, _) in enumerate(raw_rows) if p is None)
    gap_t = xs[gap_index]
    gap, gap_kind = interpolate(known_x, known_y, gap_t)
    outside_t = round(xs[-1]+0.1, 1)
    outside, outside_kind = interpolate(known_x, known_y, outside_t)
    ys = [gap if p is None else p for _, p, _ in raw_rows]

    # C. Use a line to explain the aggregate trend, not to forecast saturation.
    a, b, fitted, residuals, sse = fit_line(xs, ys)

    # D. Estimate k from the calibrated idle level and last reading.
    t_end, p_end = xs[-1], ys[-1]
    if xs[0] != 0 or not IDLE < p_end < EQUILIBRIUM:
        raise ValueError("Model needs a zero start and an endpoint between idle and plateau")
    def rate_parameter(last):
        return -log((EQUILIBRIUM-last)/(EQUILIBRIUM-IDLE))/t_end

    k = rate_parameter(p_end)

    def model(t):
        return EQUILIBRIUM - (EQUILIBRIUM-IDLE)*exp(-k*t)

    def event(t):
        return model(t) - LIMIT

    def event_derivative(t):
        return k*(EQUILIBRIUM-IDLE)*exp(-k*t)

    br, bi = bisection(event, 0, t_end)
    nr, ni = newton(event, event_derivative, t_end/2)
    log_ratio = log((EQUILIBRIUM-IDLE)/(EQUILIBRIUM-LIMIT))
    analytical_root = log_ratio/k
    first_measured = next((t for t, p, note in raw_rows
                           if note != "missing" and p >= LIMIT), None)
    uncertainty = [log_ratio/rate_parameter(p_end/(1+d)) for d in (0.02, -0.02)
                   if IDLE < p_end/(1+d) < EQUILIBRIUM]

    # E. Sampled derivatives and a separate controlled h experiment.
    sensor = dict(zip(xs, ys))
    def sampled(t):
        return sensor[round(t, 10)]

    target, h = xs[len(xs)//2], 0.1
    rate_methods = [forward, backward, central, second_central]
    observed_rates = [method(sampled, target, h) for method in rate_methods]
    reference_rate = TRUE_K*(EQUILIBRIUM-IDLE)*exp(-TRUE_K*target)
    reference_second = -TRUE_K*reference_rate
    h_study = []
    for step in (0.5, 0.1, 1e-14):
        estimate = central(reference, target, step)
        h_study.append([step, estimate, abs(estimate-reference_rate)])

    # F. Integrate kW over hours to obtain energy in kWh.
    trapezoid, sim = trapz(xs, ys), simpson(xs, ys)
    exact_energy = EQUILIBRIUM*t_end - (EQUILIBRIUM-IDLE)*(
        1-exp(-TRUE_K*t_end)
    )/TRUE_K

    # G. Start a one-hour forecast from the last measured sample.
    def rhs(t, p):
        return k*(EQUILIBRIUM-p)

    def exact_forecast(t):
        return EQUILIBRIUM - (EQUILIBRIUM-p_end)*exp(-k*(t-t_end))

    forecast, paths = [], []
    final_t = t_end+1
    exact_final = exact_forecast(final_t)
    for step in (0.5, 0.1):
        for solver in (solve_euler, solve_rk4):
            path = solver(rhs, t_end, p_end, step, round(1/step))
            p = path[-1][1]
            forecast.append([solver.__name__, step, len(path)-1, p,
                             exact_final, abs(p-exact_final)])
            paths.extend((solver.__name__, step, t, value, exact_forecast(t))
                         for t, value in path)

    result = {
        "calibration": calibration, "calibration_inputs": [tc, reference(tc), pc],
        "gap": [gap_t, gap, gap_kind, reference(gap_t), abs(gap-reference(gap_t))],
        "gap_neighbors": [[xs[i], ys[i]] for i in (gap_index-1, gap_index+1)],
        "outside": [outside_t, outside, outside_kind, reference(outside_t),
                    abs(outside-reference(outside_t))],
        "outside_neighbors": list(zip(xs[-2:], ys[-2:])),
        "trend": [a, b, sse, sqrt(sse/len(xs))],
        "root": [k, br, bi, nr, ni, analytical_root, first_measured,
                 log_ratio/TRUE_K, uncertainty, abs(event(br)), abs(event(nr))],
        "sampled_rate": [target, h, observed_rates, reference_rate, reference_second,
                         [sampled(target-h), sampled(target), sampled(target+h)]],
        "h_study": h_study, "energy": [trapezoid, sim, exact_energy],
        "forecast": forecast, "true_forecast": reference(final_t),
        "last_sample": [t_end, p_end], "n_samples": len(xs)
    }

    if out_dir is not None:
        out = Path(out_dir)
        out.mkdir(parents=True, exist_ok=True)
        write_csv(out/"data.csv", ["time_h", "power_kw", "status"],
                  ((t, p, "interpolated" if row[1] is None else row[2])
                   for t, p, row in zip(xs, ys, raw_rows)))
        write_csv(out/"residuals.csv", ["time_h", "power_kw", "fit_kw", "residual_kw"],
                  zip(xs, ys, fitted, residuals))
        write_csv(out/"forecast_paths.csv",
                  ["method", "step_h", "time_h", "power_kw", "model_exact_kw"], paths)
        (out/"results.json").write_text(json.dumps(result, indent=2)+"\n")
        plot(out, xs, ys, fitted, residuals, gap_index, model, br, paths)
    return result


def plot(out, xs, ys, fitted, residuals, gap_index, model, crossing, paths):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 1, figsize=(8, 5.8), sharex=True, layout="constrained")
    ax, residual_ax = axes
    ax.scatter(xs, ys, s=12, color="#007c82", label="Sensor series")
    ax.scatter(xs[gap_index], ys[gap_index], s=60, marker="D",
               color="#ef9e42", label="Interpolated gap")
    ax.plot(xs, fitted, "--", color="#7b5acc", label="Linear trend")
    ax.plot(xs, list(map(model, xs)), color="#183b60", label="Saturation model")
    ax.axhline(LIMIT, color="#ba4733", linewidth=1, label="3.2 kW limit")
    ax.axvline(crossing, color="#ba4733", linestyle=":", linewidth=1)
    ax.set(ylabel="Power (kW)", title="Server power: observations, trend, and decision")
    ax.legend(loc="lower right", ncols=2, fontsize=8)
    residual_ax.axhline(0, color="#183b60", linewidth=1)
    residual_ax.plot(xs, residuals, ".-", color="#007c82", markersize=4)
    residual_ax.set(xlabel="Time (h)", ylabel="Linear residual (kW)")
    fig.savefig(out/"monitor.png", dpi=155)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 3.7), layout="constrained")
    for name, color in (("solve_euler", "#ba4733"), ("solve_rk4", "#007c82")):
        for step, style in ((0.5, "--"), (0.1, ":")):
            selected = [(t, p) for method, h, t, p, exact in paths
                        if method == name and h == step]
            t, p = zip(*selected)
            ax.plot(t, p, style, color=color, marker=".", label=f"{name[6:]} h={step} h")
    exact_path = [(t, exact) for method, h, t, p, exact in paths
                  if method == "solve_rk4" and h == 0.1]
    t, p = zip(*exact_path)
    ax.plot(t, p, color="#183b60", linewidth=1, label="Exact fitted ODE")
    ax.set(xlabel="Time (h)", ylabel="Power (kW)", title="One-hour forecast from the last observation")
    ax.legend(ncols=3, fontsize=8)
    fig.savefig(out/"forecast.png", dpi=155)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=Path("outputs"))
    args = parser.parse_args()
    r = run(args.raw, args.out)
    print(f"A | Calibration error {r['calibration'][2]:.2f}%: accepted (5% tolerance)")
    print(f"B | Filled {r['gap'][0]:.1f} h with {r['gap'][1]:.4f} kW; "
          f"extrapolated {r['outside'][1]:.4f} kW (lower confidence)")
    print(f"C | Trend slope {r['trend'][1]:.4f} kW/h; RMSE {r['trend'][3]:.4f} kW")
    print(f"D | Limit at {r['root'][1]:.4f} h ({r['root'][2]} bisection iterations); "
          f"Newton {r['root'][3]:.4f} h ({r['root'][4]} iterations)")
    print(f"E | Central rate {r['sampled_rate'][2][2]:.4f} kW/h, h=0.1 h")
    print(f"F | Energy {r['energy'][0]:.4f} kWh (trapezoids), "
          f"{r['energy'][1]:.4f} kWh (Simpson)")
    print(f"G | Exact fitted forecast at 6 h: {r['forecast'][0][4]:.4f} kW; "
          f"largest solver error {max(row[-1] for row in r['forecast']):.4g} kW")
    print(f"H | Flag this run: model crosses {LIMIT:g} kW. Full errors and plots: {args.out}")


if __name__ == "__main__":
    main()
