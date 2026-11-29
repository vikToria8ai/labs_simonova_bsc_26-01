"""Интеграционные тесты main.py (Вариант 11)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAIN = ROOT / "main.py"


def _run(args):
    return subprocess.run(
        [sys.executable, str(MAIN), *args],
        capture_output=True, text=True,
    )


class TestCliBasic:
    def test_default_ok(self):
        r = _run(["--n", "30", "--windows", "5"])
        assert r.returncode == 0
        assert "Число экстремумов" in r.stdout
        assert "SMA (window=5)" in r.stdout

    def test_multiple_windows(self):
        r = _run(["--n", "50", "--windows", "5", "7"])
        assert r.returncode == 0
        assert "SMA (window=5)" in r.stdout
        assert "SMA (window=7)" in r.stdout
        assert "EMA (window=5" in r.stdout
        assert "EMA (window=7" in r.stdout


class TestCliErrors:
    def test_window_too_big_warns_but_ok(self):
        r = _run(["--n", "10", "--windows", "20"])
        assert r.returncode == 0
        assert "ВНИМАНИЕ" in r.stdout

    def test_negative_n_fails(self):
        r = _run(["--n", "-5", "--windows", "3"])
        assert r.returncode == 1
        assert "Ошибка" in r.stderr


class TestCliSaveLoad:
    def test_save_then_load(self, tmp_path):
        out = tmp_path / "out.json"
        r1 = _run(["--n", "20", "--windows", "5", "--save", str(out), "--seed", "7"])
        assert r1.returncode == 0
        assert out.exists()

        r2 = _run(["--load", str(out), "--windows", "5"])
        assert r2.returncode == 0
        assert "Ряд: две гармоники" in r2.stdout


class TestCliBenchmark:
    def test_benchmark_flag(self):
        r = _run(["--n", "50", "--windows", "5", "--benchmark"])
        assert r.returncode == 0
        assert "Замер времени" in r.stdout
        assert "list" in r.stdout
        assert "deque" in r.stdout