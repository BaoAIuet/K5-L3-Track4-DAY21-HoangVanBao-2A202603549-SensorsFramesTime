"""CP4 · Chẩn đoán lệch khi đứng yên (slide 37–39, 52).

Đứng yên thì độ trễ không gây lệch, nên mọi lệch giữa LiDAR và camera ở đoạn S0 đến từ hình học.
Quy ước sửa (README): chỉ ᶜT_L quan sát được; lab coi ᴮT_C đúng và sửa ᴮT_L:
    ᴮT_L_mới = make_T(rot_z(theta) @ R_cũ, t_cũ + (0, d, 0))
"""
from __future__ import annotations

import numpy as np

from lib.poles import scan_centers

from . import camera, frames


def pole_residuals(log, calib: dict, segment: str = "S0") -> dict:
    """Độ lệch pixel giữa tâm cọc từ LiDAR (chiếu lên ảnh) và phát hiện camera, trung bình theo từng cọc.

    Các bước: lấy tâm cọc trong {L} của các vòng quét có scan_stamp trong đoạn (lib.poles.scan_centers),
    trung bình theo cọc; lấy (u, v) camera có t_meas trong đoạn, trung bình theo cọc; đưa tâm LiDAR sang {C}
    bằng frames.lidar_to_camera_T(calib["T_B_L"], calib["T_B_C"]); chiếu bằng camera.project.
    Chỉ giữ cọc có ở cả hai nguồn.

    Trả dict các mảng (theo pole_id tăng dần): pole_id, Z (độ sâu trong {C}, m), du, dv (px, LiDAR − camera),
    c_L (n, 3) tâm trung bình trong {L}, uv_cam (n, 2).
    """
    raise NotImplementedError("TODO CP4: pole_residuals")


def classify_offset(Z, du, f: float) -> dict:
    """Phép thử slide 38: fit du = a + b/Z (bình phương tối thiểu).

    Lệch xoay θ cho Δu ≈ f·tanθ không đổi theo khoảng cách (số hạng a); lệch dời d cho Δu ≈ f·d/Z (số hạng b).
    Trả {"a_px", "b_px_m", "theta_deg" = degrees(atan(a/f)), "d_m" = b/f,
         "kind": "rotation" nếu |d| < 0,01 m, "translation" nếu |a| < 1 px, ngược lại "both"}.
    Cần ít nhất 2 khoảng cách khác nhau; ít hơn thì ném ValueError.
    """
    raise NotImplementedError("TODO CP4: classify_offset")


def refine_extrinsics(log, calib: dict, init: dict | None = None,
                      span_deg: float = 0.3, span_m: float = 0.03) -> tuple[dict, dict]:
    """Ước lượng (theta, d) bằng quét lưới, cực tiểu RMS pixel trên đoạn S0.

    init: kết quả classify_offset (dùng theta_deg, d_m làm tâm lưới); None thì tự gọi pole_residuals + classify_offset.
    Lưới thô: theta trong ±span_deg, d trong ±span_m, mỗi chiều 31 điểm; rồi lưới mịn 31×31 quanh điểm tốt nhất
    với bước bằng 1/10 bước thô.
    Trả (calib_mới, info) với calib_mới là bản sao calib có T_B_L đã sửa theo quy ước đầu tệp,
    info = {"theta_deg", "d_m", "rms_before_px", "rms_after_px"}.
    """
    raise NotImplementedError("TODO CP4: refine_extrinsics")
