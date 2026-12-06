"""CLI duy nhất của lab t4d21.

    python run.py preflight [--json]     kiểm tra Python, các gói, MSHV, dữ liệu
    python run.py gen-data [--mshv X]    sinh log riêng vào data/my_log/
    python run.py check CP<n>            chạy test của một checkpoint
    python run.py test                   chạy toàn bộ test công khai
    python run.py all                    chạy CP1–CP5 trên log riêng, ghi results/
    python run.py hint CP<n>             in gợi ý của checkpoint (GUIDE.md)
    python run.py init-report            chép mẫu báo cáo sang submission/
    python run.py submit-check           kiểm tra trước khi nộp
    python run.py clean                  xoá tệp tạm (không xoá results/, submission/)

Mã thoát: 0 OK · 1 chưa đạt/thiếu điều kiện · 2 lỗi dùng lệnh.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import traceback
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB))

RES = LAB / "results"
SUB = LAB / "submission"
MY_LOG = LAB / "data" / "my_log"
CP_TESTS = {
    "CP1": ["tests/test_cp1_sensors.py"], "CP2": ["tests/test_cp2_camera.py"], "CP3": ["tests/test_cp3_frames.py"],
    "CP4": ["tests/test_cp4_extrinsics.py"], "CP5": ["tests/test_cp5_timing.py"],
}
PIPELINE_CPS = tuple(CP_TESTS)
EVIDENCE_FILES = (
    "cp1_sensors.json", "cp2_camera.json", "cp3_frames.json", "cp4_extrinsics.json",
    "calib_corrected.json", "cp5_time.json", "cp5_deskew.json",
    "fig_cp1_drift.png", "fig_cp4_du_vs_Z.png", "fig_cp5_cost.png", "fig_cp5_deskew.png",
)
SECRET = re.compile(r"(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY)")


def read_mshv() -> str:
    p = LAB / "MSHV.txt"
    return p.read_text(encoding="utf-8").strip() if p.exists() else ""


def valid_mshv(m: str) -> bool:
    return 4 <= len(m) <= 20 and m.isalnum()


# ---------------------------------------------------------------- preflight
def cmd_preflight(args) -> int:
    checks = []

    def add(name, ok, hint=""):
        checks.append({"check": name, "ok": bool(ok), "hint": "" if ok else hint})

    add("python", (3, 11) <= sys.version_info[:2] < (3, 14), "Cần Python 3.11–3.13 (khuyến nghị 3.12)")
    pins = dict(re.findall(r'"([A-Za-z0-9_-]+)==([^"]+)"', (LAB / "pyproject.toml").read_text(encoding="utf-8")))
    for pkg in ("numpy", "matplotlib", "pytest"):
        try:
            mod = __import__(pkg)
            add(f"{pkg}=={pins[pkg]}", mod.__version__ == pins[pkg], f"đang có {mod.__version__}: chạy make setup")
        except ImportError:
            add(f"{pkg}=={pins[pkg]}", False, "chưa cài: chạy make setup")
    m = read_mshv()
    add("MSHV.txt", valid_mshv(m), "ghi mã số học viên (4–20 ký tự chữ/số) vào MSHV.txt")
    if (MY_LOG / "meta.json").exists():
        from lib.io import check_hashes
        meta = json.loads((MY_LOG / "meta.json").read_text(encoding="utf-8"))
        add("data/my_log hash", not check_hashes(MY_LOG), "log đã bị thay đổi: chạy lại python run.py gen-data")
        add("data/my_log khớp MSHV", meta.get("mshv") == m, "log sinh từ MSHV khác: chạy lại python run.py gen-data")
    else:
        add("data/my_log", False, "chưa có log: chạy python run.py gen-data")
    try:
        RES.mkdir(exist_ok=True)
        (RES / ".write_test").write_text("x")
        (RES / ".write_test").unlink()
        add("ghi results/", True)
    except OSError:
        add("ghi results/", False, "không ghi được results/")
    ok = all(c["ok"] for c in checks)
    (RES / "preflight.json").write_text(json.dumps({"ok": ok, "checks": checks}, indent=2, ensure_ascii=False),
                                        encoding="utf-8")
    if args.json:
        print(json.dumps({"ok": ok, "checks": checks}, ensure_ascii=False, indent=2))
    else:
        for c in checks:
            print(f"{'ĐẠT     ' if c['ok'] else 'CHƯA ĐẠT'} {c['check']}" + (f"  → {c['hint']}" if c["hint"] else ""))
    return 0 if ok else 1


# ---------------------------------------------------------------- dữ liệu
def cmd_gen_data(args) -> int:
    mshv = args.mshv or read_mshv()
    if not valid_mshv(mshv):
        print("MSHV trống hoặc không hợp lệ: ghi vào MSHV.txt hoặc dùng --mshv", file=sys.stderr)
        return 2
    if args.mshv and args.mshv != read_mshv():
        (LAB / "MSHV.txt").write_text(args.mshv + "\n", encoding="utf-8")
    sys.path.insert(0, str(LAB / "data"))
    import generate
    if MY_LOG.exists():
        shutil.rmtree(MY_LOG)
    seed = generate.seed_from_mshv(mshv)
    generate.generate(MY_LOG, generate.variant_from_seed(seed), seed, mshv)
    print(f"Đã sinh log cho MSHV {mshv} tại data/my_log/")
    return 0


# ---------------------------------------------------------------- test
def pytest_run(paths, extra=()) -> int:
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rfE", *extra, *paths]
    return subprocess.run(cmd, cwd=LAB).returncode


def cmd_check(args) -> int:
    cp = args.cp.upper()
    if cp == "CP0":
        rc = cmd_preflight(argparse.Namespace(json=False))
        rep = SUB / "REPORT.md"
        pred = rep.is_file() and predictions_complete(rep.read_text(encoding="utf-8"))
        print(f"{'ĐẠT     ' if pred else 'CHƯA ĐẠT'} mục Dự đoán trong submission/REPORT.md"
              + ("" if pred else "  → chạy python run.py init-report rồi điền 6 dự đoán"))
        return 0 if rc == 0 and pred else 1
    if cp == "CP6":
        return cmd_submit_check(args)
    if cp not in CP_TESTS:
        print(f"Không có checkpoint {args.cp}. Dùng CP0–CP6.", file=sys.stderr)
        return 2
    rc = pytest_run(CP_TESTS[cp])
    print(f"\n{cp}: {'ĐẠT' if rc == 0 else 'CHƯA ĐẠT'}" + ("" if rc == 0 else f"  → python run.py hint {cp}"))
    return 0 if rc == 0 else 1


def cmd_test(args) -> int:
    return pytest_run(["tests"])


def section(text: str, title: str) -> str:
    m = re.search(rf"^##+ {re.escape(title)}.*?$(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


def predictions_complete(text: str) -> bool:
    rows = re.findall(r"^\s*\|\s*([1-6])\s*\|[^|\n]*\|([^\n]*)$", section(text, "1. Dự đoán"), re.M)
    return (sorted(i for i, _ in rows) == list("123456")
            and all(answer.strip().rstrip("|").strip() and "_(điền)_" not in answer for _, answer in rows))


def cmd_hint(args) -> int:
    text = (LAB / "GUIDE.md").read_text(encoding="utf-8")
    s = section(text, args.cp.upper())
    if not s:
        print(f"Không có gợi ý cho {args.cp}", file=sys.stderr)
        return 2
    print(s.strip())
    return 0


# ---------------------------------------------------------------- pipeline
def step(name, fn, status):
    try:
        fn()
        status[name] = "ok"
        print(f"ĐẠT      {name}")
    except NotImplementedError as exc:
        status[name] = f"todo: {exc}"
        print(f"CHƯA LÀM {name}: {exc}")
    except Exception as exc:
        status[name] = f"error: {type(exc).__name__}: {exc}"
        print(f"LỖI      {name}: {type(exc).__name__}: {exc}")
        traceback.print_exc(limit=3)


def starter_hashes() -> dict[str, str]:
    # Match the LF normalization in .gitattributes when the submission is cloned.
    files = sorted((LAB / "starter").glob("*.py"))
    return {p.name: hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in files}


def evidence_hash(path: Path) -> str:
    payload = path.read_bytes()
    if path.suffix == ".json":
        # Git may normalize text line endings when a submission is cloned.
        payload = payload.replace(b"\r\n", b"\n")
        if not isinstance(json.loads(payload), dict):
            raise ValueError("JSON phải chứa một object")
    elif not payload.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("không đọc được chữ ký PNG")
    return hashlib.sha256(payload).hexdigest()


def s0_cost_curve(log, calib, grid_ms, timing):
    """Hold the same S0 matches throughout the sweep and stay within the odometry window."""
    import numpy as np

    grid = np.asarray(grid_ms, float) / 1000
    pairs = timing.pair_frames(log, calib, "S0")
    raw, cam = pairs["t_point_raw"], pairs["t_cam"]
    first, last = log.odom["t"][[0, -1]]
    keep = ((raw - grid.max() >= first) & (raw - grid.min() <= last)
            & (cam >= first) & (cam <= last))
    count = int(keep.sum())
    if not count:
        return [None] * len(grid), 0

    c_l, raw, cam, actual = (pairs[key][keep] for key in ("c_L", "t_point_raw", "t_cam", "uv_cam"))
    values = []
    for tau in grid:
        uv = timing.project_center_at_camera_time(c_l, raw - tau, cam, calib, log.odom)
        sq_error = np.sum((uv - actual) ** 2, axis=1)
        finite = sq_error[np.isfinite(sq_error)]
        values.append(float(np.sqrt(finite.mean())) if finite.size else None)
    return values, count


def cmd_all(args) -> int:
    RES.mkdir(exist_ok=True)
    status_path = RES / "run_status.json"
    status = dict.fromkeys(PIPELINE_CPS, "pending")
    summary = {"mshv": read_mshv(), "status": status, "starter_sha256": starter_hashes()}
    # Invalidate old evidence before loading the log or computing any new output.
    status_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    import numpy as np

    from lib import plots
    from lib.io import load_calib, load_log, save_calib, write_json
    from starter import camera, extrinsics, frames, sensors, timing

    log = load_log(Path(args.log) if args.log else MY_LOG)
    summary["log"] = str(log.path.relative_to(LAB)) if log.path.is_relative_to(LAB) else str(log.path)
    summary["mshv"] = log.meta.get("mshv")

    def cp1():
        streams = {
            "camera": sensors.stream_stats(log.camera_frames["t_meas"]),
            "lidar": sensors.stream_stats(log.lidar["scan_stamp"]),
            "odom": sensors.stream_stats(log.odom["t"]),
            "imu": sensors.stream_stats(log.imu["t"]),
            "gnss": sensors.stream_stats(log.gnss["t"]),
        }
        tc = log.camera_frames["t_meas"]
        age = {k: float(np.nanpercentile(sensors.sample_age(t, tc), 95)) * 1000 for k, t in
               (("lidar", log.lidar["scan_stamp"]), ("odom", log.odom["t"]), ("gnss", log.gnss["t"]))}
        out = {"streams": streams, "age_at_camera_p95_ms": age, "outage": sensors.outage_report(log.outage),
               "drift": sensors.drift_report(log.imu, *log.segment("S0"))}
        write_json(RES / "cp1_sensors.json", out)
        plots.drift(log.outage, sensors, RES / "fig_cp1_drift.png")

    def cp2():
        K = log.calib["K"]
        uv, _ = camera.project(K, [[1.0, 0.5, 10.0], [1.0, 0.5, 20.0], [1.0, 0.5, 5.0]])
        out = {"deck_examples": {
            "project_1_0.5_10": uv[0], "project_Z_20_10_5": uv,
            "depth_from_ground_v400_v440_m": camera.depth_from_ground(K, [400.0, 440.0], log.calib["cam_height"]),
            "height_px_1.7m_at_10_20": camera.height_px(K[0, 0], 1.7, np.array([10.0, 20.0])),
            "reprojection_rmse_0.3_0.4_0.5": camera.reprojection_rmse(
                np.zeros((3, 2)), [[0.3, 0.0], [0.0, 0.4], [0.3, 0.4]]),
            "ray_720_400": camera.ray(K, [[720.0, 400.0]])[0],
        }}
        write_json(RES / "cp2_camera.json", out)

    def cp3():
        T_W_B = frames.make_T(frames.rot_z(np.pi / 2), [10.0, 5.0, 0.0])
        T_C_L = frames.lidar_to_camera_T(log.calib["T_B_L"], log.calib["T_B_C"])
        p_C = frames.transform(T_C_L, [[6.0, -1.0, -0.6]])
        out = {"deck_examples": {
            "slide32_W_p": frames.transform(T_W_B, [[2.0, 0.0, 0.5]])[0],
            "slide34_B_p": frames.transform(frames.inv_T(T_W_B), [[10.0, 7.0, 0.5]])[0],
            "slide29_C_to_B": frames.R_B_from_C() @ np.array([1.0, 0.5, 10.0]),
            "slide36_C_p": p_C[0], "slide36_uv": camera.project(log.calib["K"], p_C)[0][0],
            "T_C_L": T_C_L}}
        write_json(RES / "cp3_frames.json", out)

    def cp4():
        r = extrinsics.pole_residuals(log, log.calib)
        c = extrinsics.classify_offset(r["Z"], r["du"], log.calib["K"][0, 0])
        new, info = extrinsics.refine_extrinsics(log, log.calib, init=c)
        write_json(RES / "cp4_extrinsics.json", {
            "residuals": {k: r[k] for k in ("pole_id", "Z", "du", "dv")}, "classify": c, "refine": info})
        save_calib(new, RES / "calib_corrected.json")
        plots.du_vs_Z(r, c, RES / "fig_cp4_du_vs_Z.png")

    def cp5():
        corrected = RES / "calib_corrected.json"
        if status.get("CP4") == "ok" and corrected.exists():
            cal, used = load_calib(corrected), "results/calib_corrected.json"
        else:
            cal, used = log.calib, "calib.json (ban đầu, chưa sửa vì CP4 chưa xong: τ sẽ lệch)"
        tau, curves = timing.estimate_tau(log, cal)
        tau_initial = timing.estimate_tau(log, log.calib)[0] if status["CP4"] == "ok" else tau
        s0, s0_count = s0_cost_curve(log, cal, curves["grid_ms"], timing)
        curves = dict(curves, S0=s0)
        delta = (tau_initial - tau) * 1000 if status["CP4"] == "ok" else None
        out = {"tau_ms": tau * 1000, "tau_initial_calib_ms": tau_initial * 1000,
               "tau_delta_initial_minus_corrected_ms": delta, "s0_curve_n_pairs": s0_count,
               "calib_used": used, "curves": curves,
               "world_shift_tau0": timing.world_shift(log, cal, 0.0),
               "world_shift_tau_est": timing.world_shift(log, cal, tau),
               "rms_px_by_segment_tau0": {s: timing.tau_cost(log, cal, 0.0, s)[0] for s in ("S0", "S1", "S2", "S3")},
               "rms_px_by_segment_tau_est": {s: timing.tau_cost(log, cal, tau, s)[0] for s in ("S0", "S1", "S2", "S3")}}
        write_json(RES / "cp5_time.json", out)
        plots.tau_curves(curves, tau, RES / "fig_cp5_cost.png")
        ds = timing.deskew_report(log, cal, tau)
        write_json(RES / "cp5_deskew.json", ds)
        plots.deskew(log, cal, tau, timing, frames, RES / "fig_cp5_deskew.png")

    for name, fn in (("CP1", cp1), ("CP2", cp2), ("CP3", cp3), ("CP4", cp4), ("CP5", cp5)):
        step(name, fn, status)
    complete = all(v == "ok" for v in status.values())
    if complete:
        digests = {}
        for name in EVIDENCE_FILES:
            try:
                digests[name] = evidence_hash(RES / name)
            except (OSError, ValueError) as exc:
                complete = False
                print(f"LỖI      results/{name}: {exc}")
        if complete:
            summary["evidence_sha256"] = digests
    write_json(status_path, summary)
    return 0 if complete else 1


# ---------------------------------------------------------------- báo cáo, nộp
def cmd_init_report(args) -> int:
    SUB.mkdir(exist_ok=True)
    for src, dst in (("REPORT_TEMPLATE.md", "REPORT.md"), ("REFLECTION_TEMPLATE.md", "REFLECTION.md")):
        d = SUB / dst
        if d.exists() and not args.force:
            print(f"Đã có submission/{dst} (giữ nguyên; dùng --force để ghi đè)")
            continue
        shutil.copyfile(LAB / src, d)
        print(f"Đã tạo submission/{dst}")
    return 0


def frozen_bad() -> list[str]:
    bad = []
    for line in (LAB / "FROZEN.sha256").read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, rel = line.split(maxsplit=1)
            p = LAB / rel.strip()
            if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
                bad.append(rel.strip())
    return bad


def cmd_submit_check(args) -> int:
    problems = []
    if not valid_mshv(read_mshv()):
        problems.append("MSHV.txt trống hoặc sai định dạng")
    problems += [f"tệp frozen bị sửa: {p}" for p in frozen_bad()]
    problems += [f"thiếu results/{name}: chạy python run.py all"
                 for name in (*EVIDENCE_FILES, "run_status.json") if not (RES / name).is_file()]
    status_path = RES / "run_status.json"
    if status_path.is_file():
        try:
            st = json.loads(status_path.read_text(encoding="utf-8"))
            statuses = st["status"]
            if not isinstance(statuses, dict):
                raise ValueError("status phải là object")
        except (OSError, ValueError, KeyError, TypeError):
            problems.append("không đọc được results/run_status.json: chạy lại python run.py all")
        else:
            if st.get("mshv") != read_mshv():
                problems.append("results/ được sinh từ log của MSHV khác: chạy lại gen-data và all")
            incomplete = [cp for cp in PIPELINE_CPS if statuses.get(cp) != "ok"]
            if incomplete:
                problems.append(f"lượt chạy gần nhất chưa hoàn tất {', '.join(incomplete)}: chạy lại python run.py all")
            if st.get("starter_sha256") != starter_hashes():
                problems.append("mã starter/ đã đổi hoặc kết quả dùng định dạng cũ: chạy lại python run.py all")
            if not incomplete:
                expected = st.get("evidence_sha256")
                if not isinstance(expected, dict):
                    problems.append("thiếu dấu vân tay kết quả: chạy lại python run.py all")
                else:
                    for name in EVIDENCE_FILES:
                        path = RES / name
                        if not path.is_file():
                            continue
                        try:
                            digest = evidence_hash(path)
                        except (OSError, ValueError) as exc:
                            problems.append(f"results/{name} bị hỏng ({exc}): chạy lại python run.py all")
                        else:
                            if digest != expected.get(name):
                                problems.append(f"results/{name} đã đổi sau lượt chạy: chạy lại python run.py all")
    for f in ("REPORT.md", "REFLECTION.md"):
        p = SUB / f
        if not p.is_file():
            problems.append(f"thiếu submission/{f}: chạy python run.py init-report")
            continue
        try:
            body = p.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError):
            problems.append(f"không đọc được submission/{f}: lưu tệp ở định dạng UTF-8")
            continue
        if not body.strip():
            problems.append(f"submission/{f} còn trống")
        else:
            n = body.count("_(điền)_")
            if n:
                problems.append(f"submission/{f} còn {n} ô _(điền)_")
    for p in list(SUB.rglob("*")) + list(RES.glob("*.json")) + [LAB / "MSHV.txt"]:
        if p.is_file() and p.suffix in (".md", ".json", ".txt") and SECRET.search(p.read_text(encoding="utf-8",
                                                                                               errors="ignore")):
            problems.append(f"có chuỗi giống khoá bí mật (API key, token) trong {p.relative_to(LAB)}")
    for p in problems:
        print(f"CHƯA ĐẠT {p}")
    if problems:
        return 1
    print("SẴN SÀNG NỘP (lệnh này chỉ kiểm tra hồ sơ, không chấm điểm)")
    return 0


def cmd_clean(args) -> int:
    for d in (".work", "runs", ".cache", ".pytest_cache"):
        shutil.rmtree(LAB / d, ignore_errors=True)
    for p in LAB.rglob("__pycache__"):
        if ".venv" not in p.parts:
            shutil.rmtree(p, ignore_errors=True)
    print("Đã xoá tệp tạm (giữ results/, submission/, data/my_log/)")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="run.py", description="Lab t4d21: cảm biến, hệ toạ độ và thời gian")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("preflight")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("gen-data")
    p.add_argument("--mshv")
    p = sub.add_parser("check")
    p.add_argument("cp")
    sub.add_parser("test")
    p = sub.add_parser("all")
    p.add_argument("--log", help="thư mục log khác data/my_log (ví dụ tests/fixtures/P1)")
    p = sub.add_parser("hint")
    p.add_argument("cp")
    p = sub.add_parser("init-report")
    p.add_argument("--force", action="store_true")
    sub.add_parser("submit-check")
    sub.add_parser("clean")
    args = ap.parse_args(argv)
    fn = {"preflight": cmd_preflight, "gen-data": cmd_gen_data, "check": cmd_check, "test": cmd_test,
          "all": cmd_all, "hint": cmd_hint, "init-report": cmd_init_report, "submit-check": cmd_submit_check,
          "clean": cmd_clean}[args.cmd]
    return fn(args)


if __name__ == "__main__":
    sys.exit(main())
