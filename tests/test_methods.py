"""Each role has valid, boundary, rejected, and hand/reference cases."""
from math import exp
import pytest

from quality import error_report, load_sensor
from interpolation import interpolate
from trend import fit_line
from roots import bisection, newton
from rates import forward, backward, central, second_central
from integration import trapz, simpson
from ode import solve_euler, solve_rk4
from generate_data import SOURCE, generate
from main import run


def test_a_accepts():
    assert error_report(100, 104, 5) == (4, 0.04, 4, True)


def test_a_tolerance_boundary():
    assert error_report(100, 105, 5)[-1] is True


def test_a_invalid():
    with pytest.raises(ValueError):
        error_report(0, 10, 5)


def test_a_manual():
    assert error_report(50, 45, 5) == (5, 0.1, 10, False)


def test_b_valid():
    assert interpolate([0, 1, 2], [0, 1, 3], 1.5) == (2, "interpolation")


def test_b_boundary():
    assert interpolate([0, 1], [2, 4], 1) == (4, "observed")


def test_b_invalid():
    with pytest.raises(ValueError):
        interpolate([0, 0], [2, 4], 0.5)


def test_b_manual():
    assert interpolate([2, 4], [120, 180], 3) == (150, "interpolation")
    assert interpolate([2, 4], [120, 180], 5) == (210, "extrapolation")


def test_c_valid():
    assert fit_line([0, 1, 2], [1, 3, 5]) == (1, 2, [1, 3, 5], [0, 0, 0], 0)


def test_c_boundary():
    assert fit_line([1, 2], [7, 7])[1] == 0


def test_c_invalid():
    with pytest.raises(ValueError):
        fit_line([1, 1], [2, 3])


def test_c_manual():
    a, b, predicted, residuals, sse = fit_line([0, 1, 2], [1, 2, 5])
    assert (a, b, sse) == pytest.approx((2/3, 2, 2/3))
    assert predicted == pytest.approx([2/3, 8/3, 14/3])
    assert residuals == pytest.approx([1/3, -2/3, 1/3])


def test_d_valid():
    assert bisection(lambda x: x*x-2, 1, 2)[0] == pytest.approx(2**0.5)
    assert newton(lambda x: x*x-2, lambda x: 2*x, 1.5)[0] == pytest.approx(2**0.5)


def test_d_boundary():
    assert bisection(lambda x: x-1, 1, 2) == (1, 0)
    assert newton(lambda x: x-1, lambda x: 1, 1) == (1, 0)


def test_d_invalid():
    with pytest.raises(ValueError):
        bisection(lambda x: x*x+1, -1, 1)
    with pytest.raises(ValueError):
        newton(lambda x: x*x+1, lambda x: 2*x, 0)


def test_d_manual():
    assert bisection(lambda x: x-3, 2, 4) == (3, 1)
    assert newton(lambda x: x-3, lambda x: 1, 2) == (3, 1)


def test_e_valid():
    assert central(lambda x: x*x, 2, 0.1) == pytest.approx(4)


def test_e_boundary():
    assert all(f(lambda x: 7, 0, 1) == 0 for f in
               (forward, backward, central, second_central))


@pytest.mark.parametrize("method", [forward, backward, central, second_central])
def test_e_invalid(method):
    with pytest.raises(ValueError):
        method(lambda x: x, 1, 0)


def test_e_manual():
    square = lambda x: x*x
    assert [method(square, 2, 0.5) for method in
            (forward, backward, central, second_central)] == [4.5, 3.5, 4, 2]


def test_f_valid():
    assert trapz([0, 0.5, 2], [0, 0.5, 2]) == 2


def test_f_boundary():
    assert trapz([0, 1], [2, 2]) == 2
    assert simpson([0, 1, 2], [2, 2, 2]) == 4


def test_f_invalid():
    with pytest.raises(ValueError, match="even"):
        simpson([0, 1, 2, 3], [0, 1, 4, 9])
    with pytest.raises(ValueError, match="spacing"):
        simpson([0, 1, 3], [0, 1, 9])
    with pytest.raises(ValueError):
        trapz([0, 0], [1, 2])


def test_f_manual():
    assert trapz([0, 1, 2], [0, 1, 4]) == 3
    assert simpson([0, 1, 2], [0, 1, 4]) == 8/3


def test_g_valid():
    for solve in (solve_euler, solve_rk4):
        assert solve(lambda t, y: 2, 0, 1, 0.5, 2) == [(0, 1), (0.5, 2), (1, 3)]


def test_g_boundary():
    for solve in (solve_euler, solve_rk4):
        assert solve(lambda t, y: 0, 5, 3, 0.5, 1) == [(5, 3), (5.5, 3)]


def test_g_invalid():
    for solve in (solve_euler, solve_rk4):
        with pytest.raises(ValueError):
            solve(lambda t, y: y, 0, 1, -0.1, 1)
        with pytest.raises(ValueError):
            solve(lambda t, y: y, 0, 1, 0.1, 0)


def test_g_manual():
    rhs = lambda t, y: y
    assert solve_euler(rhs, 0, 1, 0.1, 1)[-1][1] == pytest.approx(1.1)
    estimate = solve_rk4(rhs, 0, 1, 0.1, 1)[-1][1]
    assert estimate == pytest.approx(1.1051708333333334)
    assert abs(estimate-exp(0.1)) < 1e-6


def test_h_pipeline(tmp_path):
    result = run(SOURCE, tmp_path)
    assert result["n_samples"] == 51
    assert all((tmp_path/name).stat().st_size > 10 for name in (
        "results.json", "data.csv", "residuals.csv", "forecast_paths.csv",
        "monitor.png", "forecast.png",
    ))
    assert result["calibration"][-1]
    assert result["gap"][2] == "interpolation"
    assert result["outside"][2] == "extrapolation"


def test_h_boundary_reproducible_raw(tmp_path):
    target = tmp_path/"raw.csv"
    generate(target)
    assert target.read_bytes().replace(b"\r\n", b"\n") == SOURCE.read_bytes().replace(b"\r\n", b"\n")
    rows = load_sensor(target)
    assert rows[0][0] == 0.0 and rows[-1][0] == 5.0


def test_h_reject_duplicate(tmp_path):
    target = tmp_path/"bad.csv"
    target.write_text(SOURCE.read_text().replace("3.2,", "3.1,", 1))
    with pytest.raises(ValueError, match="Duplicate"):
        run(target)


def test_h_reference_and_refinement():
    r = run()
    k = r["root"][0]
    with pytest.raises(ValueError, match="sign change"):
        bisection(lambda t: 0.8 - 3*exp(-k*t), 0, 1)
    assert r["root"][1] == pytest.approx(r["root"][5], abs=1e-8)
    assert r["root"][3] == pytest.approx(r["root"][5], abs=1e-8)
    assert abs(r["energy"][1]-r["energy"][2]) < 0.04
    euler_coarse, rk_coarse, euler_fine, rk_fine = [row[-1] for row in r["forecast"]]
    assert rk_fine < rk_coarse < euler_coarse
    assert euler_fine < euler_coarse
    assert r["h_study"][1][2] < min(r["h_study"][0][2], r["h_study"][2][2])
