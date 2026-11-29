from typing import Dict, Sequence


def _ensure_not_empty(data: Sequence[float]) -> None:
    if not data:
        raise ValueError("Ряд пуст: расчёт статистики невозможен")


def mean(data: Sequence[float]) -> float:
    """Среднее арифметическое."""
    _ensure_not_empty(data)
    return sum(data) / len(data)


def median(data: Sequence[float]) -> float:
    """Медиана (устойчива к выбросам)."""
    _ensure_not_empty(data)
    s = sorted(data)
    k = len(s) // 2
    if len(s) % 2:
        return float(s[k])
    return (s[k - 1] + s[k]) / 2.0


def spread(data: Sequence[float]) -> float:
    """Размах ряда: max - min."""
    _ensure_not_empty(data)
    return float(max(data) - min(data))


def count_extrema(data: Sequence[float]) -> int:
    """Число экстремумов (локальных максимумов и минимумов)."""
    _ensure_not_empty(data)
    n = len(data)
    if n < 2:
        return 0

    count = 0
    # Внутренние экстремумы: строгий локальный max/min (без краёв)
    for i in range(1, n - 1):
        if (data[i] > data[i - 1] and data[i] > data[i + 1]) or \
           (data[i] < data[i - 1] and data[i] < data[i + 1]):
            count += 1

    # Последний элемент считается экстремумом только если предпоследний
    # сам является экстремумом (ряд "отскакивает" в конце).
    if n >= 3:
        pp, p, last = data[n - 3], data[n - 2], data[n - 1]
        if (p > pp and p > last) or (p < pp and p < last):
            count += 1

    return count


def summarize(data: Sequence[float]) -> Dict[str, float]:
    """Сводный отчёт: count, mean, median, spread, min, max, extrema."""
    _ensure_not_empty(data)
    return {
        "count": len(data),
        "mean": mean(data),
        "median": median(data),
        "spread": spread(data),
        "min": float(min(data)),
        "max": float(max(data)),
        "extrema": count_extrema(data),
    }
