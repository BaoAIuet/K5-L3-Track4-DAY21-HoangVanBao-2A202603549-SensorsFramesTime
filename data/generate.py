"""Sinh log mô phỏng robot giao hàng cho lab t4d21.

Mỗi học viên có một log riêng sinh từ MSHV. Log gồm camera 30 Hz, LiDAR 10 Hz (từng điểm có t_rel),
odometry 100 Hz, IMU 200 Hz, GNSS 10 Hz và một log phụ 30 s mất GNSS cho CP1.

Ba lỗi được gài vào dữ liệu (đây là thứ học viên phải tìm lại):
  * theta, d: ᴮT_L thật khác ᴮT_L khai báo trong calib.json một góc yaw theta và một đoạn dời ngang d;
  * tau: scan_stamp của LiDAR = thời điểm bắt đầu vòng quét thật + tau.

Quy ước sửa: ᴮT_L đã sửa = make_T(R_z(theta) @ R_khai_báo, t_khai_báo + (0, d, 0)).

Chạy:  python data/generate.py --mshv 20241234 --out data/my_log
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import zlib
from pathlib import Path

import numpy as np

GENERATOR_VERSION = "1.0.0"

# ---------------------------------------------------------------- cảnh (chung cho mọi biến thể)
POLES = [  # id, x, y trong {W} (m)
    (1, 6.0, -1.0),
    (2, 10.0, 1.2),
    (3, 20.0, -1.5),
    (4, 25.0, 2.0),
    (5, 30.0, -3.0),
    (6, 35.0, 0.5),
]
POLE_RADIUS = 0.10
POLE_HEIGHT = 1.7
WALL_Y, WALL_X0, WALL_X1, WALL_HEIGHT = 5.0, -10.0, 50.0, 2.0
REF_HEIGHT = 0.9  # điểm mốc trên cọc mà camera báo (u, v): trục cọc ở độ cao 0,9 m

K = np.array([[800.0, 0.0, 640.0], [0.0, 800.0, 360.0], [0.0, 0.0, 1.0]])
WIDTH, HEIGHT = 1280, 720
CAM_HEIGHT = 0.6
R_B_C = np.array([[0.0, 0.0, 1.0], [-1.0, 0.0, 0.0], [0.0, -1.0, 0.0]])  # cột: trục x, y, z của {C} viết trong {B}
T_B_C = np.eye(4)
T_B_C[:3, :3] = R_B_C
T_B_C[:3, 3] = (0.3, 0.0, CAM_HEIGHT)
T_B_L_DECLARED = np.eye(4)
T_B_L_DECLARED[:3, 3] = (0.0, 0.0, 0.9)

LIDAR_RATE = 10.0
LIDAR_AZ_STEPS = 1800            # 0,2°
LIDAR_ELEV_DEG = np.linspace(-15.0, 15.0, 32)  # giả định, không phải datasheet
LIDAR_MAX_RANGE = 100.0
WALL_KEEP_EVERY = 10             # tường chỉ giữ mỗi 2° và một nửa số tia để log nhỏ

V_FAST, V_SLOW = 1.5, 0.75
OMEGA = math.radians(90.0)       # giả định, như slide 46
CAM_RECV_DELAY = 0.030


def _segments(s3_duration: float) -> dict:
    t3 = 17.0
    return {
        "S0": [0.2, 4.8],
        "S1": [5.6, 10.7],
        "S2": [11.3, 16.4],
        "S3": [t3 + 0.35, t3 + s3_duration - 0.35],
    }


# ---------------------------------------------------------------- biến thể
def seed_from_mshv(mshv: str) -> int:
    return zlib.crc32(b"t4d21:" + mshv.encode("utf-8"))


def variant_from_seed(seed: int) -> dict:
    rng = np.random.default_rng(seed)
    s1, s2, s3 = rng.choice([-1.0, 1.0], size=3)
    return {
        "theta_deg": float(s1 * rng.uniform(0.6, 1.5)),
        "d_m": float(s2 * rng.uniform(0.02, 0.06)),
        "tau_s": float(rng.uniform(0.060, 0.140)),
        "gyro_bias": float(s3 * rng.uniform(0.005, 0.015)),
        "acc_bias": float(rng.uniform(0.03, 0.07)),
        "enc_scale": float(1.0 + rng.uniform(0.005, 0.015)),
        "s3_duration": 4.0,
    }


# ---------------------------------------------------------------- quỹ đạo
def _ramp(t, t0, t1, a, b):
    return a + (b - a) * np.clip((t - t0) / (t1 - t0), 0.0, 1.0)


def _profiles(t, s3_duration):
    v = np.zeros_like(t)
    v = np.where(t >= 5.0, _ramp(t, 5.0, 5.5, 0.0, V_FAST), v)
    v = np.where(t >= 10.75, _ramp(t, 10.75, 11.25, V_FAST, V_SLOW), v)
    v = np.where(t >= 16.5, _ramp(t, 16.5, 17.0, V_SLOW, 0.0), v)
    t3, t4 = 17.0, 17.0 + s3_duration
    w = np.where(t >= t3, _ramp(t, t3, t3 + 0.3, 0.0, OMEGA), 0.0)
    w = np.where(t >= t4 - 0.3, _ramp(t, t4 - 0.3, t4, OMEGA, 0.0), w)
    return v, w


class Truth:
    """Quỹ đạo thật tích phân ở 2 kHz; pose(t) nội suy tuyến tính."""

    def __init__(self, t_end, s3_duration):
        self.t = np.arange(0.0, t_end + 0.5, 0.0005)
        v, w = _profiles(self.t, s3_duration)
        dt = np.diff(self.t, prepend=self.t[0])
        yaw = np.cumsum(w * dt)
        self.x = np.cumsum(v * np.cos(yaw) * dt)
        self.y = np.cumsum(v * np.sin(yaw) * dt)
        self.yaw, self.v, self.w = yaw, v, w
        self.a = np.gradient(v, self.t)

    def pose(self, t):
        t = np.asarray(t, float)
        return (np.interp(t, self.t, self.x), np.interp(t, self.t, self.y), np.interp(t, self.t, self.yaw))

    def T_W_B(self, t):
        x, y, yaw = self.pose(t)
        x, y, yaw = np.atleast_1d(x), np.atleast_1d(y), np.atleast_1d(yaw)
        T = np.zeros((x.size, 4, 4))
        c, s = np.cos(yaw), np.sin(yaw)
        T[:, 0, 0], T[:, 0, 1], T[:, 1, 0], T[:, 1, 1] = c, -s, s, c
        T[:, 2, 2] = 1.0
        T[:, 3, 3] = 1.0
        T[:, 0, 3], T[:, 1, 3] = x, y
        return T


def _rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def true_T_B_L(var):
    T = np.eye(4)
    T[:3, :3] = _rz(math.radians(var["theta_deg"]))
    T[:3, 3] = (0.0, var["d_m"], 0.9)
    return T


# ---------------------------------------------------------------- cảm biến
def _camera(truth, t_end, rng):
    n = int((t_end - 0.05) * 30.0)
    t = 0.007 + np.arange(n) / 30.0 + rng.normal(0.0, 0.0002, n)
    drop = rng.choice(np.arange(60, n - 60), size=2, replace=False)
    t = np.delete(t, drop)
    T_W_C = truth.T_W_B(t) @ T_B_C
    rows = []
    for k, tk in enumerate(t):
        R, p = T_W_C[k, :3, :3], T_W_C[k, :3, 3]
        for pid, px, py in POLES:
            ref = R.T @ (np.array([px, py, REF_HEIGHT]) - p)
            foot = R.T @ (np.array([px, py, 0.0]) - p)
            if ref[2] < 1.0:
                continue
            u = K[0, 0] * ref[0] / ref[2] + K[0, 2]
            v = K[1, 1] * ref[1] / ref[2] + K[1, 2]
            if not (0.0 <= u < WIDTH and 0.0 <= v < HEIGHT):
                continue
            if _camera_occluded(p, np.array([px, py, REF_HEIGHT]), pid):
                continue
            vf = K[1, 1] * foot[1] / foot[2] + K[1, 2]
            vf = vf + rng.normal(0.0, 0.5) if 0.0 <= vf < HEIGHT else float("nan")
            rows.append((tk, tk + CAM_RECV_DELAY, pid, u + rng.normal(0.0, 0.5), v + rng.normal(0.0, 0.5), vf))
    return np.array(rows, float), np.column_stack([t, t + CAM_RECV_DELAY])


def _camera_occluded(origin, target, pid):
    d = target - origin
    for qid, qx, qy in POLES:
        if qid == pid:
            continue
        # khoảng cách từ trục cọc khác tới đoạn thẳng camera → mục tiêu, trong mặt phẳng xy
        a = np.array([qx, qy]) - origin[:2]
        dd = d[:2]
        s = float(np.clip(a @ dd / (dd @ dd), 0.0, 1.0))
        if s < 0.999 and np.linalg.norm(a - s * dd) < POLE_RADIUS:
            return True
    return False


def _lidar(truth, var, t_end, rng):
    T_B_L = true_T_B_L(var)
    az = -math.pi + (np.arange(LIDAR_AZ_STEPS) + 0.5) * (2 * math.pi / LIDAR_AZ_STEPS)
    el = np.radians(LIDAR_ELEV_DEG)
    t_rel = np.arange(LIDAR_AZ_STEPS) / LIDAR_AZ_STEPS / LIDAR_RATE
    dir_L = np.stack([np.cos(el)[None, :] * np.cos(az)[:, None],
                      np.cos(el)[None, :] * np.sin(az)[:, None],
                      np.broadcast_to(np.sin(el)[None, :], (az.size, el.size))], axis=-1)  # (A, E, 3)
    starts = []
    k = 0
    while 0.013 + k / LIDAR_RATE + 1.0 / LIDAR_RATE <= t_end:
        starts.append(0.013 + k / LIDAR_RATE)
        k += 1
    starts = np.array(starts)
    pts, lab, sid = [], [], []
    keep_wall = ((np.arange(LIDAR_AZ_STEPS) % WALL_KEEP_EVERY == 0)[:, None]
                 & (np.arange(LIDAR_ELEV_DEG.size) % 2 == 0)[None, :])
    for s_idx, t0 in enumerate(starts):
        T_W_L = truth.T_W_B(t0 + t_rel) @ T_B_L          # (A, 4, 4)
        o = T_W_L[:, :3, 3]                               # (A, 3)
        dW = np.einsum("aij,aej->aei", T_W_L[:, :3, :3], dir_L)  # (A, E, 3)
        best = np.full(dW.shape[:2], np.inf)
        label = np.full(dW.shape[:2], -1, dtype=np.int8)
        # tường y = WALL_Y
        with np.errstate(divide="ignore", invalid="ignore"):
            s = (WALL_Y - o[:, 1:2]) / dW[..., 1]
        z = o[:, 2:3] + s * dW[..., 2]
        x = o[:, 0:1] + s * dW[..., 0]
        ok = (s > 0.1) & (z >= 0.0) & (z <= WALL_HEIGHT) & (x >= WALL_X0) & (x <= WALL_X1)
        best = np.where(ok, s, best)
        label = np.where(ok, 0, label)
        # cọc: giao tia với hình trụ đứng
        for pid, px, py in POLES:
            ox = o[:, 0:1] - px
            oy = o[:, 1:2] - py
            a = dW[..., 0] ** 2 + dW[..., 1] ** 2
            b = 2 * (ox * dW[..., 0] + oy * dW[..., 1])
            c = ox ** 2 + oy ** 2 - POLE_RADIUS ** 2
            disc = b * b - 4 * a * c
            with np.errstate(invalid="ignore", divide="ignore"):
                s = (-b - np.sqrt(disc)) / (2 * a)
            z = o[:, 2:3] + s * dW[..., 2]
            ok = (disc > 0) & (s > 0.1) & (z >= 0.0) & (z <= POLE_HEIGHT) & (s < best)
            best = np.where(ok, s, best)
            label = np.where(ok, pid, label)
        hit = (label >= 0) & (best < LIDAR_MAX_RANGE) & ((label > 0) | keep_wall)
        ai, ei = np.nonzero(hit)
        r = best[ai, ei] + rng.normal(0.0, 0.02, ai.size)
        p = dir_L[ai, ei] * r[:, None]
        pts.append(np.column_stack([p, t_rel[ai]]))
        lab.append(label[ai, ei])
        sid.append(np.full(ai.size, s_idx, dtype=np.int16))
    stamps = starts + var["tau_s"] + rng.normal(0.0, 0.0001, starts.size)
    return (np.concatenate(pts).astype(np.float32), np.concatenate(lab).astype(np.int8),
            np.concatenate(sid).astype(np.int16), stamps)


def _odom(truth, t_end, rng):
    t = 0.004 + np.arange(int((t_end - 0.01) * 100)) / 100.0
    x, y, yaw = truth.pose(t)
    return np.column_stack([t, x + rng.normal(0, 0.002, t.size), y + rng.normal(0, 0.002, t.size),
                            yaw + rng.normal(0, 0.0005, t.size)])


def _imu(truth, var, t_end, rng):
    t = 0.002 + np.arange(int((t_end - 0.005) * 200)) / 200.0
    w = np.interp(t, truth.t, truth.w) + var["gyro_bias"] + rng.normal(0, 0.002, t.size)
    a = np.interp(t, truth.t, truth.a) + var["acc_bias"] + rng.normal(0, 0.02, t.size)
    return np.column_stack([t, w, a])


def _gnss(truth, t_end, rng):
    t = 0.05 + np.arange(int((t_end - 0.06) * 10)) / 10.0
    t = t[(t < 12.0) | (t > 15.0)]  # dưới mái che: mất GNSS 12–15 s
    x, y, _ = truth.pose(t)
    return np.column_stack([t, x + rng.normal(0, 1.5, t.size), y + rng.normal(0, 1.5, t.size)])


def _outage(var, rng):
    """30 s đi thẳng 1,5 m/s, GNSS mất từ t = 0. Vị trí và vận tốc lúc t = 0 đã biết."""
    t_imu = np.arange(0.0, 30.0 + 1e-9, 1 / 200.0)
    acc = var["acc_bias"] + rng.normal(0, 0.02, t_imu.size)
    t_enc = np.arange(0.0, 30.0 + 1e-9, 1 / 100.0)
    dist = V_FAST * t_enc * var["enc_scale"]
    return {"t_imu": t_imu, "acc_x": acc, "t_enc": t_enc, "enc_dist": dist,
            "v0": np.array(V_FAST), "p0": np.array(0.0), "gnss_last": np.array(0.0),
            "true_final": np.array(V_FAST * 30.0)}


# ---------------------------------------------------------------- ghi log
def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_csv(path, header, arr, fmt):
    np.savetxt(path, arr, delimiter=",", header=",".join(header), comments="", fmt=fmt)


def calib_dict():
    return {
        "K": K.tolist(), "dist": [0.0, 0.0, 0.0, 0.0, 0.0], "width": WIDTH, "height": HEIGHT,
        "T_B_L": T_B_L_DECLARED.tolist(), "T_B_C": T_B_C.tolist(), "cam_height": CAM_HEIGHT,
        "pole_radius": POLE_RADIUS, "ref_height": REF_HEIGHT,
    }


def generate(out: Path, var: dict, seed: int, mshv: str | None = None, write_truth: Path | None = None) -> dict:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed + 1)
    t_end = 17.0 + var["s3_duration"]
    truth = Truth(t_end, var["s3_duration"])

    cam, frames = _camera(truth, t_end, rng)
    pts, lab, sid, stamps = _lidar(truth, var, t_end, rng)
    odom = _odom(truth, t_end, rng)
    imu = _imu(truth, var, t_end, rng)
    gnss = _gnss(truth, t_end, rng)
    outage = _outage(var, rng)

    (out / "calib.json").write_text(json.dumps(calib_dict(), indent=2), encoding="utf-8")
    _write_csv(out / "camera.csv", ["t_meas", "t_recv", "pole_id", "u", "v", "v_foot"], cam,
               ["%.6f", "%.6f", "%d", "%.3f", "%.3f", "%.3f"])
    _write_csv(out / "camera_frames.csv", ["t_meas", "t_recv"], frames, "%.6f")
    np.savez_compressed(out / "lidar.npz", points=pts, label=lab, scan_id=sid, scan_stamp=stamps)
    _write_csv(out / "odom.csv", ["t", "x", "y", "yaw"], odom, "%.6f")
    _write_csv(out / "imu.csv", ["t", "gyro_z", "acc_x"], imu, "%.6f")
    _write_csv(out / "gnss.csv", ["t", "x", "y"], gnss, "%.4f")
    np.savez_compressed(out / "outage.npz", **outage)

    files = ["calib.json", "camera.csv", "camera_frames.csv", "lidar.npz", "odom.csv", "imu.csv", "gnss.csv", "outage.npz"]
    meta = {
        "lab": "t4d21", "generator_version": GENERATOR_VERSION, "mshv": mshv, "seed": seed,
        "segments": _segments(var["s3_duration"]),
        "poles": [{"id": i, "x": x, "y": y} for i, x, y in POLES],
        "wall_y": WALL_Y,
        "files": {f: _sha(out / f) for f in files},
    }
    (out / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    truth_out = {**var, "seed": seed, "T_B_L_true": true_T_B_L(var).tolist()}
    if write_truth is not None:
        Path(write_truth).write_text(json.dumps(truth_out, indent=2), encoding="utf-8")
    return truth_out


def read_mshv(path: Path) -> str:
    text = path.read_text(encoding="utf-8").strip() if path.exists() else ""
    return text


def valid_mshv(mshv: str) -> bool:
    return 4 <= len(mshv) <= 20 and mshv.isalnum()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Sinh log mô phỏng cho lab t4d21")
    ap.add_argument("--mshv", help="mã số học viên; bỏ trống thì đọc MSHV.txt")
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent / "my_log"))
    ap.add_argument("--params", help="(coach) JSON tham số biến thể thay cho MSHV")
    ap.add_argument("--write-truth", help="(coach) ghi đáp án ra tệp này")
    args = ap.parse_args(argv)
    if args.params:
        var = {**variant_from_seed(0), **json.loads(Path(args.params).read_text(encoding="utf-8"))}
        seed = int(var.pop("seed", 0))
        mshv = None
    else:
        mshv = args.mshv or read_mshv(Path(__file__).resolve().parents[1] / "MSHV.txt")
        if not valid_mshv(mshv):
            print("MSHV trống hoặc không hợp lệ (4–20 ký tự chữ/số). Ghi MSHV vào MSHV.txt hoặc dùng --mshv.",
                  file=sys.stderr)
            return 2
        seed = seed_from_mshv(mshv)
        var = variant_from_seed(seed)
    generate(Path(args.out), var, seed, mshv, Path(args.write_truth) if args.write_truth else None)
    print(f"Đã sinh log tại {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
