"""CP2 · Camera → pixel (slide 15–26)."""
import numpy as np
import pytest

from starter import camera


def test_project_slide19(K):
    uv, valid = camera.project(K, [[1.0, 0.5, 10.0]])
    assert valid[0]
    assert uv[0] == pytest.approx([720.0, 400.0]), "(1; 0,5; 10) m → (720; 400) px"


def test_project_slide17_table(K):
    uv, _ = camera.project(K, [[1.0, 0.5, 20.0], [1.0, 0.5, 10.0], [1.0, 0.5, 5.0]])
    assert uv == pytest.approx(np.array([[680, 380], [720, 400], [800, 440]]))


def test_project_behind_camera(K):
    uv, valid = camera.project(K, [[1.0, 0.5, -10.0], [0.0, 0.0, 0.0]])
    assert not valid.any(), "Z ≤ 0 không hợp lệ"
    assert np.isnan(uv).all(), "điểm không hợp lệ có uv = NaN"


def test_normalize_b1(K):
    xy = camera.normalize(K, [[720.0, 400.0]])
    assert xy[0] == pytest.approx([0.1, 0.05]), \
        "normalize sai với ảnh 1280×720: kiểm lại cx, cy lấy từ đâu trong K (lỗi cài sẵn B1)"


def test_backproject_roundtrip(K):
    P = camera.backproject(K, [[720.0, 400.0], [780.35087719, 402.10526316]], [10.0, 5.7])
    assert P == pytest.approx(np.array([[1.0, 0.5, 10.0], [1.0, 0.3, 5.7]]), abs=1e-6)


def test_ray_slide21(K):
    d = camera.ray(K, [[720.0, 400.0]])[0]
    assert np.linalg.norm(d) == pytest.approx(1.0)
    for P in ([1.0, 0.5, 10.0], [2.0, 1.0, 20.0]):
        assert np.cross(d, P) == pytest.approx(np.zeros(3), abs=1e-9), "mọi điểm 3D chiếu vào cùng một pixel phải nằm trên cùng một tia"


def test_depth_from_ground_slide22(K):
    Z = camera.depth_from_ground(K, [400.0, 440.0, 360.0, 300.0], 0.6)
    assert Z[:2] == pytest.approx([12.0, 6.0])
    assert np.isnan(Z[2:]).all(), "v ≤ cy: tia nhìn hướng lên trên đường chân trời, không cắt mặt đất phía trước"


def test_reprojection_rmse_slide25():
    uv = np.zeros((3, 2))
    uv_hat = np.array([[0.3, 0.0], [0.0, 0.4], [0.3, 0.4]])
    assert camera.reprojection_rmse(uv, uv_hat) == pytest.approx(np.sqrt((0.09 + 0.16 + 0.25) / 3))
    assert camera.reprojection_rmse(uv, np.vstack([uv_hat[:2], [np.nan, np.nan]])) == pytest.approx(
        np.sqrt((0.09 + 0.16) / 2)), "bỏ qua cặp có NaN"
