"""CP3 · Hệ toạ độ (slide 27–36)."""
import numpy as np
import pytest

from starter import frames

R_DECK = np.array([[0.0, 0.0, 1.0], [-1.0, 0.0, 0.0], [0.0, -1.0, 0.0]])


def T_B_C_deck():
    T = np.eye(4)
    T[:3, :3] = R_DECK
    T[:3, 3] = (0.3, 0.0, 0.6)
    return T


def T_B_L_deck():
    T = np.eye(4)
    T[:3, 3] = (0.0, 0.0, 0.9)
    return T


def test_rot_z_slide30():
    assert frames.rot_z(np.pi / 2) @ np.array([2.0, 0, 0]) == pytest.approx([0.0, 2.0, 0.0], abs=1e-12)


def test_make_T_slide32():
    T = frames.make_T(frames.rot_z(np.pi / 2), [10.0, 5.0, 0.0])
    assert T[3] == pytest.approx([0, 0, 0, 1])
    assert frames.transform(T, [[2.0, 0.0, 0.5]])[0] == pytest.approx([10.0, 7.0, 0.5]), "slide 32: (10; 7; 0,5)"


def test_inv_T_closed_form(monkeypatch):
    T = frames.make_T(frames.rot_z(0.7), [1.0, -2.0, 0.5])
    expected = np.linalg.inv(T)

    def forbidden(*a, **k):
        raise AssertionError("inv_T phải dùng dạng đóng [Rᵀ, −Rᵀt], không gọi np.linalg.inv")
    monkeypatch.setattr(np.linalg, "inv", forbidden)
    Ti = frames.inv_T(T)
    monkeypatch.undo()
    assert Ti == pytest.approx(expected)
    assert Ti @ T == pytest.approx(np.eye(4), abs=1e-12)


def test_inv_T_slide34():
    T_W_B = frames.make_T(frames.rot_z(np.pi / 2), [10.0, 5.0, 0.0])
    p_B = frames.transform(frames.inv_T(T_W_B), [[10.0, 7.0, 0.5]])[0]
    assert p_B == pytest.approx([2.0, 0.0, 0.5], abs=1e-12)


def test_chain_order_b2():
    A = frames.make_T(frames.rot_z(np.pi / 2), [1.0, 0.0, 0.0])
    B = frames.make_T(np.eye(3), [0.0, 2.0, 0.0])
    assert frames.chain(A, B) == pytest.approx(A @ B), \
        "chain(A, B) phải bằng A @ B: phép bên phải (B) được áp dụng trước (lỗi cài sẵn B2)"


def test_R_B_from_C_slide29_b3():
    p_B = frames.R_B_from_C() @ np.array([1.0, 0.5, 10.0])
    assert p_B == pytest.approx([10.0, -1.0, -0.5]), \
        "(1; 0,5; 10) trong {C} = (10; −1; −0,5) trong {B}: kiểm lại bảng đổi trục (lỗi cài sẵn B3)"
    assert np.linalg.det(frames.R_B_from_C()) == pytest.approx(1.0)


def test_lidar_to_camera_slide36():
    T_C_L = frames.lidar_to_camera_T(T_B_L_deck(), T_B_C_deck())
    p_C = frames.transform(T_C_L, [[6.0, -1.0, -0.6]])[0]
    assert p_C == pytest.approx([1.0, 0.3, 5.7], abs=1e-12), "slide 36: (6; −1; −0,6) → (1; 0,3; 5,7)"


def test_lidar_to_camera_random():
    rng = np.random.default_rng(0)
    A = frames.make_T(frames.rot_z(rng.uniform(-3, 3)), rng.uniform(-1, 1, 3))
    B = frames.make_T(frames.rot_z(rng.uniform(-3, 3)) @ R_DECK, rng.uniform(-1, 1, 3))
    assert frames.lidar_to_camera_T(A, B) == pytest.approx(np.linalg.inv(B) @ A)
