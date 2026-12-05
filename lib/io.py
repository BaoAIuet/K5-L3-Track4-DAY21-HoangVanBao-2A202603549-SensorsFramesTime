"""Đọc log và calib. Mọi mảng trả về là numpy float64 (trừ nhãn, chỉ số)."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

LAB = Path(__file__).resolve().parents[1]
DEFAULT_LOG = LAB / "data" / "my_log"


@dataclass
class Log:
    path: Path
    meta: dict
    calib: dict
    camera: dict
    camera_frames: dict
    lidar: dict
    odom: dict
    imu: dict
    gnss: dict
    outage: dict
    cache: dict = field(default_factory=dict)

    def segment(self, name: str) -> tuple[float, float]:
        t0, t1 = self.meta["segments"][name]
        return float(t0), float(t1)


def calib_from_json(d: dict) -> dict:
    out = dict(d)
    for k in ("K", "T_B_L", "T_B_C"):
        out[k] = np.array(d[k], float)
    out["dist"] = np.array(d.get("dist", [0.0] * 5), float)
    return out


def calib_to_json(calib: dict) -> dict:
    return {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in calib.items()}


def load_calib(path) -> dict:
    return calib_from_json(json.loads(Path(path).read_text(encoding="utf-8")))


def save_calib(calib: dict, path) -> None:
    Path(path).write_text(json.dumps(calib_to_json(calib), indent=2), encoding="utf-8")


def _csv(path: Path) -> dict:
    arr = np.genfromtxt(path, delimiter=",", names=True)
    return {name: np.asarray(arr[name], float) for name in arr.dtype.names}


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_hashes(path) -> list[str]:
    """Trả danh sách tệp sai hash so với meta.json (rỗng là khớp)."""
    path = Path(path)
    meta = json.loads((path / "meta.json").read_text(encoding="utf-8"))
    return [f for f, h in meta["files"].items() if not (path / f).exists() or sha256(path / f) != h]


def load_log(path=DEFAULT_LOG) -> Log:
    path = Path(path)
    if not (path / "meta.json").exists():
        raise FileNotFoundError(f"Không thấy log ở {path}. Chạy: python run.py gen-data")
    meta = json.loads((path / "meta.json").read_text(encoding="utf-8"))
    cam = _csv(path / "camera.csv")
    cam["pole_id"] = cam["pole_id"].astype(int)
    lz = np.load(path / "lidar.npz")
    lidar = {"points": lz["points"].astype(float), "label": lz["label"].astype(int),
             "scan_id": lz["scan_id"].astype(int), "scan_stamp": lz["scan_stamp"].astype(float)}
    oz = np.load(path / "outage.npz")
    outage = {k: (oz[k].astype(float) if oz[k].ndim else float(oz[k])) for k in oz.files}
    return Log(path=path, meta=meta, calib=load_calib(path / "calib.json"), camera=cam,
               camera_frames=_csv(path / "camera_frames.csv"), lidar=lidar,
               odom=_csv(path / "odom.csv"), imu=_csv(path / "imu.csv"), gnss=_csv(path / "gnss.csv"),
               outage=outage)


def write_json(path, obj) -> None:
    def conv(o):
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, (np.floating, np.integer)):
            return o.item()
        raise TypeError(type(o))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=conv), encoding="utf-8")
