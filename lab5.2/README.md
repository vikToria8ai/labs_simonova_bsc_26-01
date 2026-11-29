## Тестирование (ЛР 5.2, Вариант 11)

### Структура тестов

- `tests/test_generator.py` — `_validate_n`, `two_harmonics_series`, границы
- `tests/test_stats.py` — `mean`, `median`, `spread`, `summarize`, `count_extrema`
- `tests/test_moving_average.py` — SMA, CMA, EMA, `benchmark_moving_average`
- `tests/test_deque_average.py` — эквивалентность list и deque
- `tests/test_io_json.py` — сохранение/загрузка JSON
- `tests/test_io_file.py` — TXT, CSV, auto
- `tests/test_cli.py` — интеграционные тесты `main.py`

### Запуск

```bash
pytest
# или без pytest:
python run_self_tests.py