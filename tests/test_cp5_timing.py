"""CP5 · Thời gian (slide 41–50). Fixture P1: τ = 100 ms (giống ví dụ trong slide)."""
import numpy as np
import pytest

from conftest import true_T_B_L
from starter import timing


def odom_line():
    t = np.arange(0.0, 3.0, 0.2)
    return {"t": t, "x": 1.0 + 1.5 * (t - 2.2), "y": np.zeros_like(t), "yaw": np.zeros_like(t)}


def test_interp_pose_slide45():
    x, y, yaw = timing.interp_pose(np.array([2.3]), odom_line())
    assert x[0] == pytest.approx(1.15), "x = 1,00 tại 2,20 s; 1,30 tại 2,40 s → 1,15 tại 2,30 s"
    with pytest.raises(timing.ExtrapolationError):
        timing.interp_pose(np.array([3.5]), odom_line())


def test_interp_pose_yaw_wrap():
    t = np.array([0.0, 0.1])
    odom = {"t": t, "x": np.zeros(2), "y": np.zeros(2), "yaw": np.array([3.1, -3.1])}
    _, _, yaw = timing.interp_pose(np.array([0.05]), odom)
    assert np.cos(yaw[0]) == pytest.approx(-1.0, abs=1e-3), "nội suy yaw qua ±π phải đi theo cung ngắn nhất (dùng np.unwrap)"


def test_camera_time_b4():
    cam = {"t_meas": np.array([1.0, 2.0]), "t_recv": np.array([1.03, 2.03])}
    assert timing.camera_time(cam) == pytest.approx([1.0, 2.0]), \
        "ghép theo thời điểm đo, không theo lúc nhận (lỗi cài sẵn B4)"


def _true_calib(log, truth):
    cal = dict(log.calib)
    cal["T_B_L"] = true_T_B_L(truth)
    return cal


def test_world_shift_ratio(p1, params):
    ws = timing.world_shift(p1, _true_calib(p1, params["P1"]), 0.0)
    assert ws["dx_S1_m"] == pytest.approx(0.15, abs=0.03), "τ = 100 ms ở 1,5 m/s → 0,15 m (slide 44)"
    assert ws["ratio"] == pytest.approx(2.0, abs=0.3), "giảm nửa vận tốc → giảm nửa độ dời (slide 52)"


@pytest.mark.parametrize("name", ["P1", "P2"])
def test_estimate_tau(name, p1, p2, params):
    log = {"P1": p1, "P2": p2}[name]
    tau, curves = timing.estimate_tau(log, _true_calib(log, params[name]))
    assert abs(tau - params[name]["tau_s"]) <= 0.010, f"τ lệch quá 10 ms trên {name}"
    for seg in ("S1", "S2", "S3", "total"):
        assert len(curves[seg]) == len(curves["grid_ms"])


def test_deskew(p1, params):
    cal = _true_calib(p1, params["P1"])
    r = timing.deskew_report(p1, cal, params["P1"]["tau_s"])
    assert r["n_scans"] > 10
    assert r["wall_rms_after_m"] <= 0.03, "sau deskew tường phải thẳng (RMS ≤ 3 cm)"
    assert r["wall_rms_before_m"] > 2 * r["wall_rms_after_m"]
