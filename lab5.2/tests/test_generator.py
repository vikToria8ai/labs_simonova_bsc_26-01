"""Тесты модуля num_series.generator (Вариант 11)."""
import math
import pytest
from num_series.generator import (
    random_series, sine_series, trend_series, two_harmonics_series, _validate_n,
)


class TestValidateN:
    @pytest.mark.parametrize("n", [1, 5, 100, 1000])
    def test_positive_int_passes(self, n):
        _validate_n(n)

    @pytest.mark.parametrize("n", [0, -1, -100])
    def test_zero_and_negative_rejected(self, n):
        with pytest.raises(ValueError, match="положительным целым"):
            _validate_n(n)

    @pytest.mark.parametrize("n", [3.5, -0.1, 1.0000001])
    def test_non_integer_float_rejected(self, n):
        with pytest.raises(ValueError, match="положительным целым"):
            _validate_n(n)

    @pytest.mark.parametrize("n", ["5", "abc", None, [5], {"n": 5}])
    def test_bad_types_rejected(self, n):
        with pytest.raises(ValueError, match="положительным целым"):
            _validate_n(n)

    def test_error_message_contains_repr_and_cause(self):
        with pytest.raises(ValueError) as exc_info:
            _validate_n("abc")
        msg = str(exc_info.value)
        assert "abc" in msg
        assert "причина" in msg


class TestTwoHarmonicsSeries:
    def test_length(self):
        assert len(two_harmonics_series(50, seed=1)) == 50

    def test_reproducible(self):
        a = two_harmonics_series(20, seed=42)
        b = two_harmonics_series(20, seed=42)
        assert a == b

    def test_different_seeds_differ(self):
        assert two_harmonics_series(20, seed=1) != two_harmonics_series(20, seed=2)

    def test_invalid_n_raises(self):
        with pytest.raises(ValueError):
            two_harmonics_series(0)

    def test_formula_matches_with_zero_noise(self):
        # без шума: x[i] = 3*sin(0.05*i) + 0.5*cos(0.3*i)
        # с seed=None uniform(-0.2, 0.2) — не ноль, поэтому проверяем с допуском
        data = two_harmonics_series(50, seed=0)
        for i, x in enumerate(data):
            base = 3.0 * math.sin(0.05 * i) + 0.5 * math.cos(0.3 * i)
            assert abs(x - base) <= 0.2 + 1e-9

    def test_bounds(self):
        data = two_harmonics_series(200, seed=0)
        # |3*sin + 0.5*cos| <= 3.5, шум <= 0.2 => |x| <= 3.7
        assert all(-3.7 - 1e-9 <= x <= 3.7 + 1e-9 for x in data)


class TestRandomSeries:
    def test_length(self):
        assert len(random_series(10, seed=1)) == 10

    def test_reproducible_with_seed(self):
        assert random_series(20, seed=42) == random_series(20, seed=42)

    def test_within_bounds(self):
        data = random_series(100, low=-5, high=5, seed=0)
        assert all(-5 <= x <= 5 for x in data)

    def test_low_ge_high_raises(self):
        with pytest.raises(ValueError, match="low должно быть меньше high"):
            random_series(5, low=10, high=5)


class TestSineSeries:
    def test_length(self):
        assert len(sine_series(30, seed=0)) == 30

    def test_amplitude_bounds_without_noise(self):
        data = sine_series(100, amplitude=2.0, noise=0.0)
        assert all(-2.0 - 1e-9 <= x <= 2.0 + 1e-9 for x in data)


class TestTrendSeries:
    def test_linear_without_noise(self):
        data = trend_series(5, start=0, step=2.0, noise=0.0)
        assert data == [0.0, 2.0, 4.0, 6.0, 8.0]

    def test_length(self):
        assert len(trend_series(15, seed=0)) == 15