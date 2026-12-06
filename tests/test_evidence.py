"""Bằng chứng trong results/: chỉ chạy khi đã có results/cp5_time.json (sau `python run.py all`)."""
import json

import pytest

from conftest import LAB

RES = LAB / "results"
NEED = {
    "cp1_sensors.json": ["streams", "outage", "drift"],
    "cp2_camera.json": ["deck_examples"],
    "cp3_frames.json": ["deck_examples"],
    "cp4_extrinsics.json": ["residuals", "classify", "refine"],
    "cp5_time.json": ["tau_ms", "tau_initial_calib_ms", "tau_delta_initial_minus_corrected_ms",
                      "s0_curve_n_pairs", "curves", "world_shift_tau0", "world_shift_tau_est", "calib_used"],
    "cp5_deskew.json": ["wall_rms_before_m", "wall_rms_after_m"],
}


@pytest.mark.skipif(not (RES / "cp5_time.json").exists(), reason="chưa chạy python run.py all")
def test_results_schema():
    for name, keys in NEED.items():
        p = RES / name
        assert p.exists(), f"thiếu results/{name}"
        data = json.loads(p.read_text(encoding="utf-8"))
        missing = [k for k in keys if k not in data]
        assert not missing, f"results/{name} thiếu khoá {missing}"
    timing = json.loads((RES / "cp5_time.json").read_text(encoding="utf-8"))
    assert len(timing["curves"]["S0"]) == len(timing["curves"]["grid_ms"])
