"""Môi trường: Python, phiên bản ghim, dữ liệu fixture đúng hash."""
import re
import sys

from conftest import FIX, LAB


def test_python_version():
    assert (3, 11) <= sys.version_info[:2] < (3, 14), f"Cần Python 3.11–3.13, đang dùng {sys.version.split()[0]}"


def test_pinned_versions():
    import matplotlib
    import numpy
    text = (LAB / "pyproject.toml").read_text(encoding="utf-8")
    pins = dict(re.findall(r'"([A-Za-z0-9_-]+)==([^"]+)"', text))
    assert numpy.__version__ == pins["numpy"], f"numpy {numpy.__version__} khác bản ghim {pins['numpy']}: chạy make setup"
    assert matplotlib.__version__ == pins["matplotlib"], "matplotlib khác bản ghim: chạy make setup"


def test_fixture_hashes():
    from lib.io import check_hashes
    for name in ("P1", "P2"):
        bad = check_hashes(FIX / name)
        assert not bad, f"Fixture {name} bị sửa: {bad}"
