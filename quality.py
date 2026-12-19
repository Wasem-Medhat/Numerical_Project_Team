"""A: load the original CSV without replacing the missing measurement."""
import csv
from math import isclose
from common import number, positive


def error_report(exact, approximate, tolerance):
    """Tolerance and percent_error are percentages, e.g. 5 means 5%."""
    exact, approximate = number(exact), number(approximate)
    tolerance = number(tolerance)
    if exact == 0 or tolerance < 0:
        raise ValueError("Reference must be nonzero; tolerance must be nonnegative")
    absolute = abs(exact - approximate)
    relative = absolute / abs(exact)
    percent = 100 * relative
    return absolute, relative, percent, percent <= tolerance or isclose(
        percent, tolerance, rel_tol=1e-12, abs_tol=1e-12
    )


def load_sensor(path, spacing=0.1):
    spacing = positive(spacing)
    rows = []
    with open(path, newline="") as file:
        for row in csv.DictReader(file):
            t = number(row["time_h"])
            p = number(row["power_kw"]) if row["power_kw"] else None
            note = row["sensor_note"]
            if t < 0 or (p is not None and p < 0):
                raise ValueError("Time and power must be nonnegative")
            if (p is None) != (note == "missing") or note not in (
                "observed", "calibration", "missing"
            ):
                raise ValueError("Invalid sensor note or missingness")
            rows.append((t, p, note))
    rows.sort(key=lambda row: row[0])
    if len(rows) < 40:
        raise ValueError("Need at least 40 samples")
    if any(not isclose(b[0]-a[0], spacing, abs_tol=1e-9)
           for a, b in zip(rows, rows[1:])):
        raise ValueError("Duplicate timestamps or incorrect spacing")
    missing = [i for i, (_, p, _) in enumerate(rows) if p is None]
    if len(missing) != 1 or not 0 < missing[0] < len(rows)-1:
        raise ValueError("Expected one missing interior observation")
    return rows
