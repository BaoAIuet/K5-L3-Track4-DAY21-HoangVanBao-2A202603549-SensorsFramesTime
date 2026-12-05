"""CP4 · Chẩn đoán lệch khi đứng yên (slide 37–39). Fixture P1: θ = 1°, d = 5 cm (giống ví dụ trong slide)."""
import numpy as np
import pytest

from starter import extrinsics


def test_classify_rotation_vs_translation():
    Z = np.array([6.0, 10.0, 20.0, 30.0])
    rot = extrinsics.classify_offset(Z, np.full(4, 800 * np.tan(np.radians(1.0))), 800.0)
    assert rot["theta_deg"] == pytest.approx(1.0, abs=1e-6) and abs(rot["d_m"]) < 1e-9
    assert rot["kind"] == "rotation", "Δu không đổi theo khoảng cách → lệch xoay"
    tr = extrinsics.classify_offset(Z, 800 * 0.05 / Z, 800.0)
    assert tr["d_m"] == pytest.approx(0.05) and tr["kind"] == "translation", "Δu giảm theo 1/Z → lệch tịnh tiến"
    both = extrinsics.classify_offset(Z, 800 * np.tan(np.radians(-0.8)) + 800 * 0.04 / Z, 800.0)
    assert both["kind"] == "both"
    with pytest.raises(ValueError):
        extrinsics.classify_offset([10.0, 10.0], [1.0, 1.0], 800.0)


def test_pole_residuals_static_p1(p1):
    r = extrinsics.pole_residuals(p1, p1.calib)
    assert len(r["pole_id"]) >= 4, "cần ít nhất 4 cọc có ở cả LiDAR và camera trong S0"
    assert np.all(np.diff(r["Z"]) > 0), "cọc xếp theo pole_id tăng dần, xa dần"
    assert np.all(r["du"] > 12) and np.all(r["du"] < 25), "θ = 1° gây Δu ≈ 14 px, cộng thêm phần d/Z rõ ở các cọc gần"
    assert np.all(np.abs(r["dv"]) < 1.0), "lệch yaw không làm lệch theo v"


def test_classify_on_p1(p1, params):
    r = extrinsics.pole_residuals(p1, p1.calib)
    c = extrinsics.classify_offset(r["Z"], r["du"], p1.calib["K"][0, 0])
    assert c["theta_deg"] == pytest.approx(params["P1"]["theta_deg"], abs=0.1)
    assert c["kind"] == "both"


@pytest.mark.parametrize("name", ["P1", "P2"])
def test_refine_extrinsics(name, p1, p2, params):
    log = {"P1": p1, "P2": p2}[name]
    new, info = extrinsics.refine_extrinsics(log, log.calib)
    assert abs(info["theta_deg"] - params[name]["theta_deg"]) <= 0.1, f"θ lệch quá 0,1° trên {name}"
    assert abs(info["d_m"] - params[name]["d_m"]) <= 0.01, f"d lệch quá 1 cm trên {name}"
    assert info["rms_after_px"] < 1.0 < info["rms_before_px"]
    assert new["T_B_L"] is not log.calib["T_B_L"] and log.calib["T_B_L"][0, 1] == 0.0, "không được sửa trực tiếp calib gốc: phải trả về một bản sao đã sửa"
