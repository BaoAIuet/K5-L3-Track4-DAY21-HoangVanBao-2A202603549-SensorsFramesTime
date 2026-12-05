"""Stretch: chỉ kiểm định dạng của results/stretch_*.json khi có (marker stretch)."""
import json

import pytest

from conftest import LAB

pytestmark = pytest.mark.stretch


@pytest.mark.parametrize("sid", ["S1", "S2", "S3"])
def test_stretch_json(sid):
    p = LAB / "results" / f"stretch_{sid}.json"
    if not p.exists():
        pytest.skip(f"chưa làm {sid}")
    data = json.loads(p.read_text(encoding="utf-8"))
    assert isinstance(data, dict) and data, f"results/stretch_{sid}.json rỗng"
