"""Chỉ số dùng chung."""
from __future__ import annotations

import numpy as np


def line_rms(xy: np.ndarray) -> float:
    """RMS khoảng cách vuông góc từ các điểm (N, 2) tới đường thẳng fit tốt nhất (PCA)."""
    xy = np.asarray(xy, float)
    d = xy - xy.mean(axis=0)
    _, s, _ = np.linalg.svd(d, full_matrices=False)
    return float(s[-1] / np.sqrt(len(xy)))


def wrap_angle(a):
    return (np.asarray(a, float) + np.pi) % (2 * np.pi) - np.pi
