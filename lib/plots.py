"""Hình cho results/. Dùng backend Agg, không mở cửa sổ."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

plt.rcParams.update({"figure.dpi": 110, "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
C1, C2, C3, C4 = "#2f6db5", "#d1495b", "#3a9d5d", "#8a8a8a"


def _save(fig, path):
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def drift(outage, sensors, path):
    t = outage["t_imu"]
    p = sensors.dead_reckon(t, outage["acc_x"], v0=float(outage["v0"]), p0=float(outage["p0"]))
    truth = float(outage["v0"]) * t
    enc = np.interp(t, outage["t_enc"], outage["enc_dist"])
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.plot(t, p - truth, color=C2, label="IMU tích phân 2 lần")
    ax.plot(t, enc - truth, color=C1, label="encoder")
    ax.plot(t, -truth, color=C4, ls="--", label="giữ mẫu GNSS cuối")
    ax.set_xlabel("thời gian mất GNSS (s)")
    ax.set_ylabel("sai lệch vị trí (m)")
    ax.set_title("CP1 · Mất GNSS 30 s")
    ax.legend(frameon=False)
    _save(fig, path)


def du_vs_Z(res, cls, path):
    Z, du = np.asarray(res["Z"]), np.asarray(res["du"])
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.scatter(1 / Z, du, color=C1, zorder=3, label="cọc (trung bình đoạn S0)")
    for z, d, i in zip(Z, du, res["pole_id"]):
        ax.annotate(f"#{int(i)} · {z:.1f} m", (1 / z, d), textcoords="offset points", xytext=(4, 4), fontsize=8)
    x = np.linspace(0, 1 / Z.min() * 1.05, 50)
    ax.plot(x, cls["a_px"] + cls["b_px_m"] * x, color=C2,
            label=f"fit du = a + b/Z · θ = {cls['theta_deg']:.2f}°, d = {cls['d_m'] * 100:.1f} cm")
    ax.axhline(0, color=C4, lw=0.8)
    ax.set_xlabel("1/Z (1/m)")
    ax.set_ylabel("du = u_LiDAR − u_camera (px)")
    ax.set_title("CP4 · Lệch xoay (hằng số) và lệch tịnh tiến (∝ 1/Z)")
    ax.legend(frameon=False, loc="best")
    _save(fig, path)


def tau_curves(curves, tau, path):
    g = np.asarray(curves["grid_ms"])
    fig, ax = plt.subplots(figsize=(6, 3.2))
    colors = {"S0": C4, "S1": C1, "S2": C3, "S3": C2, "total": "black"}
    for k, v in curves.items():
        if k == "grid_ms":
            continue
        ax.plot(g, v, color=colors.get(k, C4), lw=1.8 if k == "total" else 1.1, label=k)
    ax.axvline(tau * 1000, color="black", ls=":", lw=0.8)
    ax.set_yscale("log")
    ax.set_xlabel("τ thử (ms)")
    ax.set_ylabel("RMS pixel (px)")
    ax.set_title(f"CP5 · Cost theo τ, cực tiểu tại {tau * 1000:.1f} ms")
    ax.legend(frameon=False)
    _save(fig, path)


def deskew(log, calib, tau, timing, frames, path):
    L = log.lidar
    t0, t1 = log.segment("S3")
    scans = [s for s in range(L["scan_stamp"].size) if t0 <= L["scan_stamp"][s] - tau and
             L["scan_stamp"][s] - tau + 0.1 <= t1]
    fig, ax = plt.subplots(figsize=(6, 3.4))
    if scans:
        s = scans[len(scans) // 2]
        m = (L["scan_id"] == s) & (L["label"] == 0)
        P = L["points"][m]
        naive = frames.transform(calib["T_B_L"], P[:, :3])
        fixed = timing.deskew_scan(P[:, :3], P[:, 3], L["scan_stamp"][s] - tau, calib, log.odom)
        ax.scatter(naive[:, 0], naive[:, 1], s=3, color=C2, label="chưa deskew")
        ax.scatter(fixed[:, 0], fixed[:, 1], s=3, color=C1, label="đã deskew")
        ax.scatter([0], [0], marker="^", color="black", label="robot")
        ax.set_aspect("equal", adjustable="datalim")
    ax.set_xlabel("x_B (m)")
    ax.set_ylabel("y_B (m)")
    ax.set_title("CP5 · Tường trong một vòng quét khi robot quay 90°/s")
    ax.legend(frameon=False, markerscale=3)
    _save(fig, path)
