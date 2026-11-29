"""Тесты модуля num_series.stats (Вариант 11: + count_extrema)."""
import pytest
from num_series.stats import mean, median, spread, summarize, count_extrema


class TestMean:
    @pytest.mark.parametrize("data,expected", [
        ([1], 1.0),
        ([1, 2, 3], 2.0),
        ([1, 2, 3, 4], 2.5),
        ([-5, 5], 0.0),
        ([0, 0, 0], 0.0),
    ])
    def test_basic(self, data, expected):
        assert mean(data) == pytest.approx(expected)

    def test_empty_raises(self):
        with pytest.raises(ValueError, match="пуст"):
            mean([])

    def test_floats(self):
        assert mean([0.1, 0.2, 0.3]) == pytest.approx(0.2)


class TestMedian:
    @pytest.mark.parametrize("data,expected", [
        ([1], 1),
        ([1, 2, 3], 2),
        ([3, 1, 2], 2),
        ([1, 2, 3, 4], 2.5),
        ([4, 1, 3, 2], 2.5),
        ([-3, -1, -2], -2),
        ([0, 0, 0, 0], 0),
    ])
    def test_basic(self, data, expected):
        assert median(data) == pytest.approx(expected)

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            median([])

    def test_resistant_to_outlier(self):
        clean = [1, 2, 3, 4, 5]
        with_outlier = [1, 2, 3, 4, 1000]
        assert median(clean) == 3
        assert median(with_outlier) == 3


class TestSpread:
    @pytest.mark.parametrize("data,expected", [
        ([5], 0),
        ([1, 2, 3], 2),
        ([0, 0, 0], 0),
    ])
    def test_basic(self, data, expected):
        assert spread(data) == expected

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            spread([])


class TestCountExtrema:
    def test_empty_raises(self):
        with pytest.raises(ValueError):
            count_extrema([])

    def test_short_series(self):
        assert count_extrema([1]) == 0
        assert count_extrema([1, 2]) == 0

    def test_no_extrema_monotonic(self):
        assert count_extrema([1, 2, 3, 4, 5]) == 0
        assert count_extrema([5, 4, 3, 2, 1]) == 0

    def test_one_max(self):
        assert count_extrema([1, 2, 3, 2, 1]) == 1

    def test_one_min(self):
        assert count_extrema([3, 2, 1, 2, 3]) == 1

    def test_multiple(self):
        # 1 3 1 3 1 -> max в 1 и 3, min в 2 и 4
        assert count_extrema([1, 3, 1, 3, 1]) == 4

    def test_constant_series(self):
        assert count_extrema([2, 2, 2, 2]) == 0

    def test_two_harmonics_has_extrema(self):
        from num_series.generator import two_harmonics_series
        data = two_harmonics_series(500, seed=42)
        assert count_extrema(data) > 0


class TestSummarize:
    def test_keys(self):
        s = summarize([1, 2, 3, 4, 5])
        assert set(s) == {"count", "mean", "median", "spread", "min", "max", "extrema"}

    def test_values(self):
        s = summarize([1, 2, 3, 4, 5])
        assert s["count"] == 5
        assert s["mean"] == pytest.approx(3.0)
        assert s["median"] == 3
        assert s["spread"] == 4
        assert s["min"] == 1
        assert s["max"] == 5
        assert s["extrema"] == 0

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            summarize([])