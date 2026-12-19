"""Reproducible synthetic server-power sensor, not a real measurement."""
import csv
import random
from math import exp
from pathlib import Path

SOURCE = Path(__file__).parent / "data" / "raw.csv"
SEED = 4104
IDLE = 1.0
EQUILIBRIUM = 4.0
TRUE_K = 0.45
LIMIT = 3.2


def reference(t):
    return EQUILIBRIUM - (EQUILIBRIUM - IDLE) * exp(-TRUE_K * t)


def generate(path=SOURCE):
    rng = random.Random(SEED)
    with open(path, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["time_h", "power_kw", "sensor_note"])
        for i in range(51):
            t = i / 10
            multiplier = 1 + rng.uniform(-0.02, 0.02)
            if i == 17:
                value, note = "", "missing"
            elif i == 10:
                value, note = f"{reference(t) * 1.04:.12f}", "calibration"
            else:
                value, note = f"{reference(t) * multiplier:.12f}", "observed"
            writer.writerow([f"{t:.1f}", value, note])


if __name__ == "__main__":
    generate()
    print(f"Wrote {SOURCE.name}")
