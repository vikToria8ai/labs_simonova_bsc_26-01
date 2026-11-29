from os import PathLike
from pathlib import Path
from typing import List


def _parse_numbers(text: str, sep: str = ",") -> List[float]:
    cleaned = text.replace(sep, " ").replace(";", " ").replace(",", " ")
    tokens = cleaned.split()
    if not tokens:
        raise ValueError("Не найдено ни одного числа")
    result: List[float] = []
    for i, tok in enumerate(tokens):
        try:
            result.append(float(tok))
        except ValueError as err:
            raise ValueError(
                f"Элемент {i} = {tok!r} не является числом"
            ) from err
    return result


def load_series_txt(path: PathLike) -> List[float]:
    """TXT: по одному числу на строку; '#' — комментарий; пустые строки пропускаются."""
    file_path = Path(path)
    if not file_path.exists():
        raise ValueError(f"Файл не найден: {file_path}")
    result: List[float] = []
    try:
        with file_path.open("r", encoding="utf-8") as f:
            for lineno, line in enumerate(f, start=1):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                try:
                    result.append(float(line))
                except ValueError as err:
                    raise ValueError(
                        f"Файл {file_path}:{lineno}: {line!r} не является числом"
                    ) from err
    except OSError as err:
        raise ValueError(f"Не удалось прочитать файл {file_path}: {err}") from err
    if not result:
        raise ValueError(f"Файл {file_path} не содержит чисел")
    return result


def load_series_csv(path: PathLike, sep: str = ",") -> List[float]:
    """CSV: числа через sep; первая нечисловая строка считается заголовком."""
    file_path = Path(path)
    if not file_path.exists():
        raise ValueError(f"Файл не найден: {file_path}")
    try:
        lines = file_path.read_text(encoding="utf-8").splitlines()
    except OSError as err:
        raise ValueError(f"Не удалось прочитать файл {file_path}: {err}") from err

    # пропускаем пустые строки и комментарии
    cleaned_lines = [ln for ln in lines if ln.strip() and not ln.strip().startswith("#")]
    if not cleaned_lines:
        raise ValueError(f"Файл {file_path} не содержит чисел")

    # если первая строка содержит нечисловые токены — считаем её заголовком
    def _all_numeric(line: str) -> bool:
        toks = line.replace(";", " ").replace(",", " ").split()
        if not toks:
            return False
        for t in toks:
            try:
                float(t)
            except ValueError:
                return False
        return True

    if not _all_numeric(cleaned_lines[0]):
        cleaned_lines = cleaned_lines[1:]
        if not cleaned_lines:
            raise ValueError(f"Файл {file_path} не содержит чисел")

    text = "\n".join(cleaned_lines)
    return _parse_numbers(text, sep=sep)


def load_series_auto(path: PathLike) -> List[float]:
    """Автовыбор парсера по расширению: .json / .txt / .csv."""
    lower = str(path).lower()
    if lower.endswith(".json"):
        from .io_json import load_series_json
        return load_series_json(path)
    if lower.endswith(".txt"):
        return load_series_txt(path)
    if lower.endswith(".csv"):
        return load_series_csv(path)
    raise ValueError(
        f"Неизвестное расширение файла {path!r}: ожидается .json, .txt или .csv"
    )
    