"""Главный модуль CLI для анализа числовых рядов (Вариант 11)."""
import argparse
import sys
from num_series.generator import two_harmonics_series
from num_series.stats import summarize
from num_series.moving_average import (
    simple_moving_average,
    exponential_moving_average,
    benchmark_moving_average,
)
from num_series.io_json import save_series_json
from num_series.io_file import load_series_auto


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Анализ числового ряда: две гармоники (Вариант 11)"
    )
    parser.add_argument(
        "--n", type=int, default=1000,
        help="Длина генерируемого ряда (по умолчанию 1000)",
    )
    parser.add_argument(
        "--windows", type=int, nargs="+", default=[5, 25, 75],
        help="Окна для скользящих средних (по умолчанию 5 25 75)",
    )
    parser.add_argument(
        "--seed", type=int, default=None,
        help="Seed для генератора случайных чисел",
    )
    parser.add_argument(
        "--save", type=str, default=None,
        help="Сохранить ряд в JSON-файл",
    )
    parser.add_argument(
        "--load", type=str, default=None,
        help="Загрузить ряд из файла (JSON, TXT, CSV)",
    )
    parser.add_argument(
        "--benchmark", action="store_true",
        help="Замерить время выполнения SMA для list и deque",
    )
    parser.add_argument(
        "--plot", action="store_true",
        help="Построить графики SMA и EMA (требуется matplotlib)",
    )
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        # 1. Получение ряда
        if args.load:
            data = load_series_auto(args.load)
            print(f"Ряд: две гармоники (загружен из {args.load})")
        else:
            if args.n <= 0:
                raise ValueError(
                    f"n должно быть положительным целым (получено: {args.n})"
                )
            data = two_harmonics_series(args.n, seed=args.seed)
            print("Ряд: две гармоники")

        # 2. Статистика
        stats = summarize(data)
        print(f"Число экстремумов: {stats['extrema']}")
        print(f"Среднее: {stats['mean']:.4f}")
        print(f"Медиана: {stats['median']:.4f}")
        print(f"Размах: {stats['spread']:.4f}")
        print(f"Минимум: {stats['min']:.4f}")
        print(f"Максимум: {stats['max']:.4f}")

        # 3. Сохранение
        if args.save:
            save_series_json(
                data, args.save,
                meta={"source": "two_harmonics", "n": len(data), "seed": args.seed},
            )
            print(f"Ряд сохранён в {args.save}")

        # 4. Скользящие средние
        for w in args.windows:
            if w > len(data):
                print(
                    f"ВНИМАНИЕ: окно k={w} больше длины ряда ({len(data)}). "
                    f"Ряд сильно сглаживается, скользящая средняя не рассчитана."
                )
                continue

            sma = simple_moving_average(data, w)
            print(f"SMA (window={w}): {len(sma)} значений")

            alpha = 2.0 / (w + 1)
            ema = exponential_moving_average(data, alpha)
            print(f"EMA (window={w}, alpha={alpha:.4f}): {len(ema)} значений")

        # 5. Бенчмарк
        if args.benchmark:
            print("Замер времени выполнения SMA:")
            w = args.windows[0]
            if w <= len(data):
                res = benchmark_moving_average(data, w, repeats=100)
                print(f"  window={w}, repeats=100")
                print(f"  list:  {res['list']:.6f} сек/вызов")
                print(f"  deque: {res['deque']:.6f} сек/вызов")
            else:
                print("  ВНИМАНИЕ: окно больше длины ряда, замер невозможен")

        # 6. Графики (опционально)
        if args.plot:
            try:
                import matplotlib.pyplot as plt
                fig, axes = plt.subplots(len(args.windows), 1, figsize=(10, 4 * len(args.windows)))
                if len(args.windows) == 1:
                    axes = [axes]
                for ax, w in zip(axes, args.windows):
                    if w > len(data):
                        continue
                    sma = simple_moving_average(data, w)
                    alpha = 2.0 / (w + 1)
                    ema = exponential_moving_average(data, alpha)
                    ax.plot(data, label="Исходный ряд", alpha=0.4, color="gray")
                    ax.plot(range(w - 1, len(data)), sma, label=f"SMA (k={w})", color="blue")
                    ax.plot(range(len(data)), ema, label=f"EMA (k={w})", color="red")
                    ax.legend()
                    ax.set_title(f"Сглаживание (k={w})")
                plt.tight_layout()
                plt.savefig("plots.png")
                print("Графики сохранены в plots.png")
            except ImportError:
                print("Ошибка: для --plot требуется matplotlib", file=sys.stderr)

        return 0

    except Exception as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())