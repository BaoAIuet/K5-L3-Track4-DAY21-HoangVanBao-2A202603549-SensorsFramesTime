"""CP1 · Cảm biến: tần số lấy mẫu, độ cũ của mẫu, trôi của IMU (slide 7–14)."""
import numpy as np
import pytest

from starter import sensors


def test_stream_stats_example():
    s = sensors.stream_stats([0.0, 0.1, 0.2, 0.5, 0.6])
    assert s["n"] == 5
    assert s["rate_hz"] == pytest.approx(10.0), "rate_hz = 1 / chu kỳ trung vị"
    assert s["period_ms_median"] == pytest.approx(100.0)
    assert len(s["gaps"]) == 1 and s["gaps"][0] == pytest.approx([0.2, 0.3]), "khoảng mất mẫu là chỗ dt > 1,5 lần chu kỳ trung vị"


def test_stream_stats_camera_drops(p1):
    s = sensors.stream_stats(p1.camera_frames["t_meas"])
    assert s["rate_hz"] == pytest.approx(30.0, rel=0.01)
    assert len(s["gaps"]) == 2, "log camera có đúng 2 khoảng mất khung ảnh"
    with pytest.raises(ValueError):
        sensors.stream_stats([1.0])


def test_sample_age_example():
    age = sensors.sample_age([0.0, 0.1, 0.2], [-0.05, 0.1, 0.27])
    assert np.isnan(age[0]), "chưa có mẫu trước t_query thì trả NaN"
    assert age[1:] == pytest.approx([0.0, 0.07])


def test_integrate_gyro_slide12():
    t = np.linspace(0, 60, 601)
    psi = sensors.integrate_gyro(t, np.full_like(t, 0.01))
    assert psi[0] == 0.0
    assert psi[-1] == pytest.approx(0.6), "0,01 rad/s × 60 s = 0,6 rad"


def test_dead_reckon_slide13():
    t = np.linspace(0, 60, 6001)
    p = sensors.dead_reckon(t, np.full_like(t, 0.05))
    assert p[1000] == pytest.approx(2.5, rel=1e-3), "Δp(10 s) = ½·0,05·10² = 2,5 m"
    assert p[3000] == pytest.approx(22.5, rel=1e-3)
    assert p[6000] / p[3000] == pytest.approx(4.0, rel=1e-3), "gấp đôi thời gian → gấp 4 sai lệch"
    assert sensors.dead_reckon(t, np.zeros_like(t), v0=1.5, p0=2.0)[-1] == pytest.approx(92.0)


def test_outage_encoder_best(p1):
    r = sensors.outage_report(p1.outage)
    assert r["err_encoder_m"] < r["err_imu_m"] < r["err_gnss_hold_m"], \
        "khi mất GNSS 30 s: encoder sai ít nhất, IMU trôi theo t², giữ mẫu GNSS cuối sai cả quãng đường"
