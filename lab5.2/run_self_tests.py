"""Автономный запуск проверок без pytest. Вариант 11."""
import math
import random
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from num_series.generator import two_harmonics_series, _validate_n
from num_series.stats import mean, median, spread, summarize, count_extrema
from num_series.moving_average import (
    simple_moving_average, simple_moving_average_deque,
    centered_moving_average, exponential_moving_average,
)
from num_series.deque_average import (
    simple_moving_average_deque as sma_deque_mod,
)

_checks = []


def check(fn):
    """Декоратор: регистрирует функцию как проверку."""
    _checks.append(fn)
    return fn


@check
def test_validate_n():
    _validate_n(5)
    for bad in (0, -1, 3.5, "abc"):
        try:
            _validate_n(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"_validate_n({bad!r}) не бросил ValueError")


@check
def test_two_harmonics():
    a = two_harmonics_series(50, seed=42)
    b = two_harmonics_series(50, seed=42)
    assert a == b
    assert len(a) == 50
    for i, x in enumerate(a):
        base = 3.0 * math.sin(0.05 * i) + 0.5 * math.cos(0.3 * i)
        assert abs(x - base) <= 0.2 + 1e-9


@check
def test_stats():
    assert mean([1, 2, 3]) == 2.0
    assert median([3, 1, 2]) == 2.0
    assert median([1, 2, 3, 4]) == 2.5
    assert spread([1, 5, 3]) == 4.0
    assert count_extrema([1, 3, 1, 3, 1]) == 4
    assert count_extrema([1, 2, 3, 4]) == 0


@check
def test_summarize_keys():
    s = summarize([1, 2, 3, 4, 5])
    assert set(s) == {"count", "mean", "median", "spread", "min", "max", "extrema"}


@check
def test_sma():
    assert simple_moving_average([1, 2, 3, 4, 5], 3) == [2.0, 3.0, 4.0]
    rng = random.Random(0)
    data = [rng.uniform(-10, 10) for _ in range(50)]
    naive = [sum(data[i:i + 7]) / 7 for i in range(len(data) - 7 + 1)]
    assert simple_moving_average(data, 7) == naive


@check
def test_sma_deque_matches_list():
    rng = random.Random(1)
    data = [rng.uniform(-50, 50) for _ in range(100)]
    for w in (1, 5, 25):
        a = simple_moving_average(data, w)
        b = simple_moving_average_deque(data, w)
        c = sma_deque_mod(data, w)
        for x, y, z in zip(a, b, c):
            assert abs(x - y) < 1e-9 and abs(x - z) < 1e-9


@check
def test_cma_ema():
    assert centered_moving_average([1, 2, 3, 4, 5], 3) == [2.0, 3.0, 4.0]
    assert exponential_moving_average([1, 2, 3], 0.5) == [1.0, 1.5, 2.25]


@check
def test_empty_raises():
    for fn in (mean, median, spread, summarize, count_extrema):
        try:
            fn([])
        except ValueError:
            pass
        else:
            raise AssertionError(f"{fn.__name__}([]) не бросил ValueError")


def main() -> int:
    total = len(_checks)
    failed = 0
    for fn in _checks:
        try:
            fn()
            print(f"OK   {fn.__name__}")
        except Exception:
            failed += 1
            print(f"FAIL {fn.__name__}")
            traceback.print_exc()
    print("-" * 40)
    print(f"Всего: {total}, провалено: {failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())