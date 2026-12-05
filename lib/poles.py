"""Tâm cọc từ điểm LiDAR.

LiDAR trong log đã được phân đoạn sẵn: mỗi điểm có `label` (0 = tường, k > 0 = cọc số k).
Mỗi cọc là hình trụ đứng bán kính r đã biết; tâm được fit bằng bình phương tối thiểu trên mặt phẳng xy
của {L}. Điểm mốc của cọc là trục ở z = 0 trong {L}, tức độ cao của LiDAR (0,9 m), trùng điểm mốc camera báo.
"""
from __future__ import annotations

import numpy as np


def fit_center(xy: np.ndarray, r: float, iters: int = 20) -> tuple[np.ndarray, float]:
    """Tâm (2,) của đường tròn bán kính r đi qua các điểm xy (N, 2) và RMS dư (m).

    Khởi tạo: trung bình các điểm đẩy ra xa cảm biến một đoạn r (điểm nằm ở mặt quay về cảm biến).
    """
    xy = np.asarray(xy, float)
    m = xy.mean(axis=0)
    c = m + r * m / max(np.linalg.norm(m), 1e-9)
    for _ in range(iters):
        d = xy - c
        n = np.linalg.norm(d, axis=1)
        n = np.where(n < 1e-9, 1e-9, n)
        res = n - r
        J = -d / n[:, None]
        step, *_ = np.linalg.lstsq(J, -res, rcond=None)
        c = c + step
        if np.linalg.norm(step) < 1e-7:
            break
    res = np.linalg.norm(xy - c, axis=1) - r
    return c, float(np.sqrt(np.mean(res ** 2)))


def scan_centers(lidar: dict, radius: float, min_points: int = 6) -> dict:
    """Tâm mọi cọc trong mọi vòng quét.

    Trả dict các mảng cùng độ dài M:
      scan_id, pole_id, c_L (M, 3) với z = 0, t_rel (thời điểm trung bình của các điểm, tính từ đầu vòng),
      n (số điểm), rms (m).
    Kết quả được cache trong lidar["_centers"].
    """
    key = ("_centers", radius, min_points)
    if key in lidar:
        return lidar[key]
    P, lab, sid = lidar["points"], lidar["label"], lidar["scan_id"]
    m = lab > 0
    P, lab, sid = P[m], lab[m], sid[m]
    order = np.lexsort((lab, sid))
    P, lab, sid = P[order], lab[order], sid[order]
    keys = sid * 100 + lab
    bounds = np.flatnonzero(np.diff(keys)) + 1
    out = {"scan_id": [], "pole_id": [], "c_L": [], "t_rel": [], "n": [], "rms": []}
    for chunk in np.split(np.arange(keys.size), bounds):
        if chunk.size < min_points:
            continue
        c, rms = fit_center(P[chunk, :2], radius)
        out["scan_id"].append(int(sid[chunk[0]]))
        out["pole_id"].append(int(lab[chunk[0]]))
        out["c_L"].append([c[0], c[1], 0.0])
        out["t_rel"].append(float(P[chunk, 3].mean()))
        out["n"].append(int(chunk.size))
        out["rms"].append(rms)
    res = {k: np.asarray(v, float if k in ("c_L", "t_rel", "rms") else int) for k, v in out.items()}
    lidar[key] = res
    return res
