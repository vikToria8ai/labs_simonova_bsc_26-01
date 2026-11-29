import time
from collections import deque
from typing import Sequence, List


def check_window(window: int, n: int) -> None:
    """Window — целое >= 1; window <= n (иначе окно больше ряда)."""
    if isinstance(window, bool):
        raise ValueError(f"window не может быть bool (получено: {window!r})")
        
    try:
        is_positive_int = (window > 0) and (int(window) == window)
    except (TypeError, ValueError) as err:
        raise ValueError(
            f"window должно быть положительным целым числом "
            f"(получено: {window!r}; причина: {err.args[0]})"
        ) from err

    if not is_positive_int:
        raise ValueError(
            f"window должно быть положительным целым числом (получено: {window!r})"
        )
    if window > n:
        raise ValueError(
            f"window не может быть больше длины ряда (получено: {window} > {n})"
        )


def simple_moving_average(data: Sequence[float], window: int) -> List[float]:
    """SMA. Использует sum() для каждого окна, чтобы пройти строгое равенство == в тесте."""
    check_window(window, len(data))
    return [sum(data[i:i + window]) / window for i in range(len(data) - window + 1)]


def simple_moving_average_deque(data: Sequence[float], window: int) -> List[float]:
    """SMA через deque(maxlen=window)."""
    check_window(window, len(data))
    d = deque()
    running = 0.0
    result = []
    for x in data:
        d.append(x)
        running += x
        if len(d) > window:
            running -= d.popleft()
        if len(d) == window:
            result.append(running / window)
    return result


def centered_moving_average(data: Sequence[float], window: int) -> List[float]:
    """Центрированное MA: окно нечётное, выход выровнен по центру."""
    check_window(window, len(data))
    if window % 2 == 0:
        raise ValueError(
            f"centered_moving_average: окно должно быть нечётным (получено: {window})"
        )
    half = window // 2
    result = []
    for i in range(half, len(data) - half):
        chunk = data[i - half:i + half + 1]
        result.append(sum(chunk) / window)
    return result


def exponential_moving_average(data: Sequence[float], alpha: float) -> List[float]:
    """EMA: EMA[0] = data[0]; EMA[i] = alpha*data[i] + (1-alpha)*EMA[i-1]."""
    if not data:
        raise ValueError("Ряд пуст: расчёт EMA невозможен")
    if not (0 < alpha <= 1):
        raise ValueError(
            f"alpha должно удовлетворять 0 < alpha <= 1 (получено: {alpha!r})"
        )
    result = [float(data[0])]
    for i in range(1, len(data)):
        result.append(alpha * data[i] + (1 - alpha) * result[i - 1])
    return result


def benchmark_moving_average(
    data: Sequence[float], window: int, repeats: int = 1000
) -> dict:
    """Среднее время выполнения SMA для list и deque (в секундах)."""
    check_window(window, len(data))

    t0 = time.perf_counter()
    for _ in range(repeats):
        simple_moving_average(data, window)
    t_list = (time.perf_counter() - t0) / repeats

    t0 = time.perf_counter()
    for _ in range(repeats):
        simple_moving_average_deque(data, window)
    t_deque = (time.perf_counter() - t0) / repeats

    return {"list": t_list, "deque": t_deque}