"""Chấm công khai lab t4d21 (CONVENTIONS mục 6.1).

Chạy lại hàm của học viên trên dữ liệu mới, không đọc results/ có sẵn.

    python evaluate.py [--submission .] [--out results/score_public.json] [--profile core|full]

Mã thoát: 0 chạy xong (dù điểm thấp) · 1 có tiêu chí lỗi thực thi · 2 lỗi môi trường hoặc tham số.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import subprocess
import sys
import time
import traceback
from pathlib import Path

LAB = Path(__file__).resolve().parent
if str(LAB) not in sys.path:
    sys.path.insert(0, str(LAB))

import numpy as np  # noqa: E402

LAB_ID, VERSION = "t4d21", "1.0.0"
FIX_NAMES = {"B1": ("camera", "normalize"), "B2": ("frames", "chain"),
             "B3": ("frames", "R_B_from_C"), "B4": ("timing", "camera_time")}
MODULES = ("sensors", "camera", "frames", "extrinsics", "timing")

# id, dòng rubric, điểm
CRITERIA = [
    ("R1.stream_stats", "R1", 3.0), ("R1.sample_age", "R1", 2.0),
    ("R1.integrate_gyro", "R1", 2.5), ("R1.dead_reckon", "R1", 2.5),
    ("R2.project", "R2", 2.0), ("R2.backproject", "R2", 2.0), ("R2.ray", "R2", 2.0),
    ("R2.depth_from_ground", "R2", 2.0), ("R2.reprojection_rmse", "R2", 2.0),
    ("R3.make_T_rot_z", "R3", 2.0), ("R3.inv_T", "R3", 3.0), ("R3.lidar_to_camera_T", "R3", 3.0),
    ("R3.deck_examples", "R3", 2.0),
    ("R4.B1", "R4", 2.0), ("R4.B2", "R4", 2.0), ("R4.B3", "R4", 2.0), ("R4.B4", "R4", 2.0),
    ("R5.theta", "R5", 9.0), ("R5.d", "R5", 5.0),
    ("R6.tau", "R6", 9.0), ("R6.interp_pose", "R6", 2.0), ("R6.world_shift", "R6", 2.0),
    ("R7.deskew", "R7", 5.0),
]
D_MAX = sum(p for _, _, p in CRITERIA)
TOL = {"theta_deg": 0.10, "d_m": 0.010, "tau_s": 0.010, "deskew_m": 0.03}


# ---------------------------------------------------------------- nạp mã học viên
def load_starter(starter_dir: Path):
    """Nạp package `starter` từ một thư mục bất kỳ (bài nộp hoặc reference). `lib` luôn lấy từ LAB."""
    for name in list(sys.modules):
        if name == "starter" or name.startswith("starter."):
            del sys.modules[name]
    spec = importlib.util.spec_from_file_location("starter", starter_dir / "__init__.py",
                                                  submodule_search_locations=[str(starter_dir)])
    pkg = importlib.util.module_from_spec(spec)
    sys.modules["starter"] = pkg
    spec.loader.exec_module(pkg)
    mods = {}
    for m in MODULES:
        try:
            mods[m] = importlib.import_module(f"starter.{m}")
        except Exception as exc:  # lỗi cú pháp, import
            mods[m] = exc
    return mods


def load_given(starter_dir: Path) -> dict:
    """(grader) Bản đúng của bốn hàm cho sẵn, để cô lập lỗi B1–B4 khỏi các dòng rubric khác."""
    saved = {k: v for k, v in sys.modules.items() if k == "starter" or k.startswith("starter.")}
    ref = load_starter(starter_dir)
    given = {b: getattr(ref[m], fn) for b, (m, fn) in FIX_NAMES.items()}
    given["interp_pose"] = ref["timing"].interp_pose  # cô lập R7 khỏi R6
    for name in list(sys.modules):
        if name == "starter" or name.startswith("starter."):
            del sys.modules[name]
    sys.modules.update(saved)
    return given


# ---------------------------------------------------------------- so sánh
def to_arr(x):
    if isinstance(x, dict):
        return {k: to_arr(v) for k, v in x.items()}
    if isinstance(x, list):
        try:
            a = np.array(x, dtype=float)
            return a
        except (ValueError, TypeError):
            return [to_arr(v) for v in x]
    return x


def to_py(x):
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, (np.floating, np.integer, np.bool_)):
        return x.item()
    if isinstance(x, (list, tuple)):
        return [to_py(v) for v in x]
    if isinstance(x, dict):
        return {k: to_py(v) for k, v in x.items()}
    return x


def close(got, exp, tol) -> bool:
    if isinstance(exp, dict):
        return isinstance(got, dict) and all(k in got and close(got[k], v, tol) for k, v in exp.items())
    if isinstance(exp, list):
        try:
            a, b = np.array(got, dtype=float), np.array(exp, dtype=float)
        except (ValueError, TypeError):
            return isinstance(got, (list, tuple)) and len(got) == len(exp) and all(
                close(g, e, tol) for g, e in zip(got, exp))
        if a.shape != b.shape:
            return False
        return bool(np.all((np.isnan(a) & np.isnan(b)) | (np.abs(a - b) <= tol * (1 + np.abs(b)))))
    if isinstance(exp, bool):
        return bool(got) == exp
    if isinstance(exp, (int, float)):
        try:
            g = float(got)
        except (TypeError, ValueError):
            return False
        if math.isnan(exp):
            return math.isnan(g)
        return abs(g - exp) <= tol * (1 + abs(exp))
    return got == exp


class _ExecutionError(str):
    """A runtime or import failure, kept distinct from a numeric mismatch."""


class _NoInv:
    """Chặn np.linalg.inv/pinv/solve trong lúc gọi inv_T."""

    def __enter__(self):
        self.saved = (np.linalg.inv, np.linalg.pinv, np.linalg.solve)

        def boom(*a, **k):
            raise AssertionError("inv_T phải dùng dạng đóng [Rᵀ, −Rᵀt], không gọi np.linalg.inv/pinv/solve")
        np.linalg.inv = np.linalg.pinv = np.linalg.solve = boom
        return self

    def __exit__(self, *exc):
        np.linalg.inv, np.linalg.pinv, np.linalg.solve = self.saved


def run_case(mods, case) -> tuple[bool, str]:
    mod, fn = case["fn"].split(".")
    m = mods[mod]
    if isinstance(m, Exception):
        return False, _ExecutionError(f"không import được starter.{mod}: {m}")
    args = [to_arr(a) for a in case.get("args", [])]
    kwargs = {k: to_arr(v) for k, v in case.get("kwargs", {}).items()}
    try:
        f = getattr(m, fn)
        if case.get("forbid_linalg_inv"):
            with _NoInv():
                got = f(*args, **kwargs)
        else:
            got = f(*args, **kwargs)
    except NotImplementedError as exc:
        return False, f"chưa làm: {exc}"
    except Exception as exc:
        if case.get("raises") and type(exc).__name__ in (case["raises"], "ExtrapolationError"):
            return True, "ném lỗi đúng"
        return False, _err(exc)
    if case.get("raises"):
        return False, f"cần ném {case['raises']} nhưng hàm trả kết quả"
    got = to_py(got)
    if case.get("pick") is not None:
        try:
            got = got[case["pick"]]
        except (IndexError, KeyError, TypeError):
            return False, f"{case['fn']}: cấu trúc kết quả không khớp"
    ok = close(got, case["expect"], case.get("tol", 1e-6))
    return ok, "" if ok else f"{case['fn']}{tuple(case.get('label', ''))}: nhận {str(got)[:160]}"


# ---------------------------------------------------------------- tiêu chí trên log
def T_B_L_from(truth) -> np.ndarray:
    th = math.radians(truth["theta_deg"])
    T = np.eye(4)
    T[:3, :3] = [[math.cos(th), -math.sin(th), 0], [math.sin(th), math.cos(th), 0], [0, 0, 1]]
    T[:3, 3] = (0.0, truth["d_m"], 0.9)
    return T


def frac_points(npass: int, n: int) -> float:
    r = npass / n if n else 0.0
    return 1.0 if r >= 1 else 0.75 if r >= 0.8 else 0.5 if r >= 0.5 else 0.0


def eval_logs(mods, datasets, results, given=None):
    from lib.io import load_log
    from lib.metrics import line_rms

    ext, tim = mods["extrinsics"], mods["timing"]
    th_ok = d_ok = tau_ok = 0
    th_meas, tau_meas, desk_meas = [], [], []
    desk_ok, desk_n = 0, 0
    errors = {"R5": None, "R6": None, "R7": None}
    for name, path, truth in datasets:
        log = load_log(path)
        # R5
        try:
            if isinstance(ext, Exception):
                raise ext
            _, info = ext.refine_extrinsics(log, log.calib)
            et, ed = info["theta_deg"] - truth["theta_deg"], info["d_m"] - truth["d_m"]
            th_ok += abs(et) <= TOL["theta_deg"]
            d_ok += abs(ed) <= TOL["d_m"]
            th_meas.append(f"{name}: Δθ={et:+.3f}°, Δd={ed * 100:+.2f} cm")
        except Exception as exc:
            errors["R5"] = errors["R5"] or _err(exc)
            th_meas.append(f"{name}: lỗi")
        # R6 (calib đúng để tách khỏi CP4)
        cal = dict(log.calib)
        cal["T_B_L"] = T_B_L_from(truth)
        try:
            if isinstance(tim, Exception):
                raise tim
            tau, _ = tim.estimate_tau(log, cal)
            e = float(tau) - truth["tau_s"]
            tau_ok += abs(e) <= TOL["tau_s"]
            tau_meas.append(f"{name}: Δτ={e * 1000:+.1f} ms")
        except Exception as exc:
            errors["R6"] = errors["R6"] or _err(exc)
            tau_meas.append(f"{name}: lỗi")
        # R7: đo độ thẳng của tường bằng mã chấm, không dùng deskew_report của học viên
        try:
            if isinstance(tim, Exception):
                raise tim
            L = log.lidar
            t0, t1 = log.segment("S3")
            scans = [s for s in range(L["scan_stamp"].size)
                     if L["scan_stamp"][s] - truth["tau_s"] >= t0 and L["scan_stamp"][s] - truth["tau_s"] + 0.1 <= t1]
            vals = []
            for s in scans[:: max(1, len(scans) // 6)][:6]:
                m = (L["scan_id"] == s) & (L["label"] == 0)
                if m.sum() < 20:
                    continue
                P = L["points"][m]
                saved = tim.interp_pose
                if given and "interp_pose" in given:
                    tim.interp_pose = given["interp_pose"]
                try:
                    out = np.asarray(tim.deskew_scan(P[:, :3], P[:, 3], L["scan_stamp"][s] - truth["tau_s"], cal,
                                                     log.odom))
                finally:
                    tim.interp_pose = saved
                vals.append(line_rms(out[:, :2]))
            med = float(np.median(vals))
            desk_n += 1
            desk_ok += med <= TOL["deskew_m"]
            desk_meas.append(f"{name}: {med * 100:.1f} cm")
        except Exception as exc:
            errors["R7"] = errors["R7"] or _err(exc)
            desk_n += 1
            desk_meas.append(f"{name}: lỗi")
    n = len(datasets)
    results["R5.theta"] = (frac_points(th_ok, n), "; ".join(th_meas), f"|Δθ| ≤ {TOL['theta_deg']}° trên {n} log",
                           errors["R5"])
    results["R5.d"] = (frac_points(d_ok, n), "; ".join(th_meas), f"|Δd| ≤ {TOL['d_m'] * 100:.0f} cm trên {n} log",
                       errors["R5"])
    results["R6.tau"] = (frac_points(tau_ok, n), "; ".join(tau_meas), f"|Δτ| ≤ {TOL['tau_s'] * 1000:.0f} ms trên {n} log",
                         errors["R6"])
    results["R7.deskew"] = (frac_points(desk_ok, desk_n), "; ".join(desk_meas),
                            f"RMS tường sau deskew ≤ {TOL['deskew_m'] * 100:.0f} cm", errors["R7"])
    # R6.world_shift trên log đầu tiên, tau = 0
    name, path, truth = datasets[0]
    try:
        log = load_log(path)
        cal = dict(log.calib)
        cal["T_B_L"] = T_B_L_from(truth)
        ws = tim.world_shift(log, cal, 0.0)
        ok = 1.7 <= ws["ratio"] <= 2.3 and abs(ws["tau_S1_ms"] - truth["tau_s"] * 1000) <= 15
        results["R6.world_shift"] = (1.0 if ok else 0.0,
                                     f"{name}: ratio={ws['ratio']:.2f}, tau_S1={ws['tau_S1_ms']:.1f} ms",
                                     "ratio trong [1,7; 2,3], tau_S1 lệch ≤ 15 ms", None)
    except Exception as exc:
        results["R6.world_shift"] = (0.0, "lỗi", "ratio ≈ 2", _err(exc))


def _err(exc) -> str:
    if isinstance(exc, NotImplementedError):
        return f"chưa làm: {exc}"
    return _ExecutionError(f"{type(exc).__name__}: {exc}")


# ---------------------------------------------------------------- chạy
def first_failure(messages: list[str]) -> str | None:
    return next((m for m in messages if isinstance(m, _ExecutionError)), messages[0] if messages else None)


def evaluate(submission: Path, cases: dict, datasets, given=None) -> list[dict]:
    mods = load_starter(submission / "starter")
    results = {}
    # R4: kiểm hàm cho sẵn của học viên, trước khi vá
    for b in ("B1", "B2", "B3", "B4"):
        oks = [run_case(mods, c) for c in cases.get(f"R4.{b}", [])]
        bad = [m for ok, m in oks if not ok]
        results[f"R4.{b}"] = (1.0 if oks and not bad else 0.0, f"{len(oks) - len(bad)}/{len(oks)} ca",
                              "mọi ca đạt", first_failure(bad))
    if given:  # cô lập: thay 4 hàm cho sẵn bằng bản đúng cho các dòng còn lại
        for b, (m, fn) in FIX_NAMES.items():
            if not isinstance(mods[m], Exception):
                setattr(mods[m], fn, given[b])
    for cid, row, _ in CRITERIA:
        if row in ("R4", "R5", "R7") or cid in ("R6.tau", "R6.world_shift"):
            continue
        oks = [run_case(mods, c) for c in cases.get(cid, [])]
        bad = [m for ok, m in oks if not ok]
        results[cid] = (1.0 if oks and not bad else 0.0, f"{len(oks) - len(bad)}/{len(oks)} ca", "mọi ca đạt",
                        first_failure(bad))
    eval_logs(mods, datasets, results, given)
    checks = []
    for cid, row, pts in CRITERIA:
        frac, measured, expected, err = results.get(cid, (0.0, "", "", "không chạy"))
        status = "pass" if frac >= 1 else ("error" if isinstance(err, _ExecutionError) else "fail")
        checks.append({"id": cid, "rubric_row": row, "status": status, "points": round(pts * frac, 2),
                       "max_points": pts, "measured": measured, "expected": expected,
                       "reason": "" if frac >= 1 else (err or "chưa đạt ngưỡng")})
    return checks


def frozen_violations(submission: Path) -> list[str]:
    f = submission / "FROZEN.sha256"
    if not f.exists():
        return ["thiếu FROZEN.sha256"]
    bad = []
    for line in f.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, rel = line.split(maxsplit=1)
        p = submission / rel.strip()
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            bad.append(f"tệp frozen bị sửa hoặc thiếu: {rel.strip()}")
    return bad


def git_commit(path: Path) -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=path, capture_output=True, text=True,
                              timeout=10).stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def public_inputs():
    fx = LAB / "tests" / "fixtures"
    params = json.loads((fx / "params_public.json").read_text(encoding="utf-8"))
    cases = json.loads((fx / "expected" / "unit_public.json").read_text(encoding="utf-8"))
    datasets = [(n, fx / n, params[n]) for n in ("P1", "P2")]
    return cases, datasets


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Chấm công khai t4d21")
    ap.add_argument("--submission", default=str(LAB))
    ap.add_argument("--out", default=None)
    ap.add_argument("--profile", choices=["core", "full"], default="core")
    args = ap.parse_args(argv)
    sub = Path(args.submission).resolve()
    if not (sub / "starter").is_dir():
        print(f"Không thấy starter/ trong {sub}", file=sys.stderr)
        return 2
    try:
        cases, datasets = public_inputs()
    except FileNotFoundError as exc:
        print(f"Thiếu dữ liệu chấm công khai: {exc}", file=sys.stderr)
        return 2
    t = time.monotonic()
    try:
        checks = evaluate(sub, cases, datasets)
    except Exception:
        traceback.print_exc()
        return 1
    score = {"lab": LAB_ID, "version": VERSION, "commit": git_commit(sub), "mode": "public", "llm_mode": "none",
             "profile": args.profile, "checks": checks, "rule_violations": frozen_violations(sub),
             "d_points": round(sum(c["points"] for c in checks), 2), "d_max": D_MAX,
             "seconds": round(time.monotonic() - t, 1)}
    out = Path(args.out) if args.out else sub / "results" / "score_public.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(score, indent=2, ensure_ascii=False), encoding="utf-8")
    for c in checks:
        mark = "ĐẠT     " if c["status"] == "pass" else "CHƯA ĐẠT"
        print(f"{mark} {c['id']:<24} {c['points']:>5}/{c['max_points']:<4} {c['measured'][:70]}")
        if c["reason"] and c["status"] != "pass":
            print(f"         └ {c['reason'][:150]}")
    print(f"\nĐiểm D công khai: {score['d_points']}/{D_MAX} (không phải điểm chính thức)")
    for v in score["rule_violations"]:
        print(f"VI PHẠM: {v}")
    print(f"Ghi {out}")
    return 1 if any(c["status"] == "error" for c in checks) else 0


if __name__ == "__main__":
    sys.exit(main())
