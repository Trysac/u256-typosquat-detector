"""Tests for the standalone script shipped with the agent skill (skill/typosquat-detector)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

from typosquat_detector import check

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skill"
    / "typosquat-detector"
    / "scripts"
    / "typosquat_detector.py"
)


def _load_script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("skill_typosquat_detector", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    ("name", "ecosystem"),
    [
        ("reqeusts", "pypi"),
        ("pyrequests", "pypi"),
        ("dj4ngo", "pypi"),
        ("lodahs", "npm"),
        ("express-js", "npm"),
        ("flask", "pypi"),
    ],
)
def test_script_matches_package(
    name: str, ecosystem: str, capsys: pytest.CaptureFixture[str]
) -> None:
    code = _load_script().main([name, "--ecosystem", ecosystem])
    expected = [f"{name}: {f.rule} -> {f.target}" for f in check(name, ecosystem=ecosystem)]
    assert capsys.readouterr().out.splitlines() == expected
    assert code == (1 if expected else 0)


def test_script_popular_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    popular = tmp_path / "popular.txt"
    popular.write_text("internal-sdk\n\n", encoding="utf-8")
    assert _load_script().main(["internal-sdl", "--popular", str(popular)]) == 1
    assert capsys.readouterr().out.strip() == "internal-sdl: distance -> internal-sdk"


def test_script_usage_and_invalid_input(tmp_path: Path) -> None:
    script = _load_script()
    assert script.main([]) == 2
    assert script.main(["bad name!"]) == 2
    assert script.main(["x", "--popular", str(tmp_path / "missing.txt")]) == 2
