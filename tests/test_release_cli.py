
"""Regressions for the release CLI and public score, independent of student TODOs."""
from argparse import Namespace
import base64
import hashlib
import json
from types import SimpleNamespace

import numpy as np
import pytest

import evaluate
import run
from starter import timing


def test_cp0_requires_all_six_predictions(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "SUB", tmp_path)
    monkeypatch.setattr(run, "cmd_preflight", lambda args: 0)
    report = tmp_path / "REPORT.md"
    report.write_text("## 2. Cảm biến\nMột đoạn không phải bảng dự đoán.\n", encoding="utf-8")
    assert run.cmd_check(Namespace(cp="CP0")) == 1

    rows = [f"| {i} | Câu hỏi | Giả thuyết {i} |" for i in range(1, 7)]
    header = "## 1. Dự đoán\n\n| # | Câu hỏi | Dự đoán |\n|---|---|---|\n"
    report.write_text(header + "\n".join(rows[:-1]), encoding="utf-8")
    assert run.cmd_check(Namespace(cp="CP0")) == 1
    report.write_text(header + "\n".join(rows), encoding="utf-8")
    assert run.cmd_check(Namespace(cp="CP0")) == 0


@pytest.fixture
def completed_submission(tmp_path, monkeypatch):
    results = tmp_path / "results"
    reports = tmp_path / "submission"
    for folder in (results, reports, tmp_path / "starter"):
        folder.mkdir()
    monkeypatch.setattr(run, "LAB", tmp_path)
    monkeypatch.setattr(run, "RES", results)
    monkeypatch.setattr(run, "SUB", reports)
    for file in ("FROZEN.sha256", "starter/__init__.py"):
        (tmp_path / file).touch()
    (tmp_path / "MSHV.txt").write_text("QA2110\n", encoding="utf-8")
    for file in ("REPORT.md", "REFLECTION.md"):
        (reports / file).write_text("# Báo cáo đã điền\n", encoding="utf-8")
    for file in ("cp1_sensors", "cp2_camera", "cp3_frames", "cp4_extrinsics",
                 "calib_corrected", "cp5_time", "cp5_deskew"):
        (results / f"{file}.json").write_text("{}", encoding="utf-8")
    pixel = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jJ20AAAAASUVORK5CYII=")
    for file in ("cp1_drift", "cp4_du_vs_Z", "cp5_cost", "cp5_deskew"):
        (results / f"fig_{file}.png").write_bytes(pixel)
    sha = hashlib.sha256(b"").hexdigest()
    status = {"mshv": "QA2110", "status": {f"CP{i}": "ok" for i in range(1, 6)},
              "starter_sha256": {"__init__.py": sha},
              "evidence_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in results.iterdir()}}
    status_path = results / "run_status.json"
    status_path.write_text(json.dumps(status), encoding="utf-8")
    return results, status_path, status


def test_submit_check_rejects_missing_required_figure(completed_submission, capsys):
    results, _, _ = completed_submission
    assert run.cmd_submit_check(Namespace()) == 0
    (results / "fig_cp1_drift.png").unlink()
    assert run.cmd_submit_check(Namespace()) == 1
    assert "fig_cp1_drift.png" in capsys.readouterr().out


@pytest.mark.parametrize(("name", "contents"), [
    ("cp5_time.json", b"{"),
    ("cp5_time.json", b'{"replaced_after_run": true}'),
    ("fig_cp1_drift.png", b""),
])
def test_submit_check_rejects_broken_or_replaced_result(completed_submission, capsys, name, contents):
    results, _, _ = completed_submission
    assert run.cmd_submit_check(Namespace()) == 0
    (results / name).write_bytes(contents)
    assert run.cmd_submit_check(Namespace()) == 1
    assert name in capsys.readouterr().out


@pytest.mark.parametrize("name", ["REPORT.md", "REFLECTION.md"])
def test_submit_check_rejects_blank_report(completed_submission, capsys, name):
    assert run.cmd_submit_check(Namespace()) == 0
    (run.SUB / name).write_text(" \n", encoding="utf-8")
    assert run.cmd_submit_check(Namespace()) == 1
    assert name in capsys.readouterr().out


def test_submit_check_rejects_old_outputs_after_failed_run(completed_submission, capsys):
    _, status_path, status = completed_submission
    status["status"]["CP5"] = "todo: chưa hoàn tất thời gian"
    status_path.write_text(json.dumps(status), encoding="utf-8")
    assert run.cmd_submit_check(Namespace()) == 1
    assert "CP5" in capsys.readouterr().out


def test_submit_check_rejects_changed_starter(completed_submission, capsys):
    (run.LAB / "starter/__init__.py").write_text("# edited since all ran\n", encoding="utf-8")
    assert run.cmd_submit_check(Namespace()) == 1
    assert "starter/" in capsys.readouterr().out


def test_submit_check_accepts_line_endings_normalized_by_git(completed_submission):
    _, status_path, status = completed_submission
    starter = run.LAB / "starter/__init__.py"
    normalized = b"# same source after cloning\n"
    starter.write_bytes(normalized.replace(b"\n", b"\r\n"))
    status["starter_sha256"]["__init__.py"] = hashlib.sha256(normalized).hexdigest()
    status_path.write_text(json.dumps(status), encoding="utf-8")
    assert run.cmd_submit_check(Namespace()) == 0


def test_s0_curve_compares_same_pairs_with_supported_poses(monkeypatch):
    log = SimpleNamespace(odom={"t": np.array([0.0, 1.0])})
    pairs = {"c_L": np.array([[0, 0, 1], [1, 1, 1], [2, 2, 1.0]]),
             "t_point_raw": np.array([0.1, 0.5, 0.99]),
             "t_cam": np.array([0.1, 0.5, 0.99]),
             "uv_cam": np.array([[0, 0], [1, 1], [2, 2.0]])}
    monkeypatch.setattr(timing, "pair_frames", lambda *args: pairs)

    def project(points, t_point, t_cam, calib, odom):
        assert 0 <= t_point.min() <= t_point.max() <= 1
        assert points[:, 0].tolist() == [1.0]
        return points[:, :2]

    monkeypatch.setattr(timing, "project_center_at_camera_time", project)
    curve, count = run.s0_cost_curve(log, {}, [-50.0, 0.0, 250.0], timing)
    assert curve == pytest.approx([0, 0, 0])
    assert count == 1


@pytest.mark.parametrize(("fails_to_run", "expected", "exit_code"), [(False, "fail", 0), (True, "error", 1)])
def test_public_score_distinguishes_wrong_number_and_exception(tmp_path, monkeypatch, fails_to_run, expected, exit_code):
    (tmp_path / "starter").mkdir()
    (tmp_path / "FROZEN.sha256").touch()
    out = tmp_path / "grade.json"

    def project():
        if fails_to_run:
            raise RuntimeError("calculation broke")
        return 801

    criterion = "R2.project"
    cases = {criterion: [{"fn": "camera.project", "expect": 800}]}
    monkeypatch.setattr(evaluate, "public_inputs", lambda: (cases, []))
    monkeypatch.setattr(evaluate, "load_starter", lambda path: {"camera": SimpleNamespace(project=project)})
    monkeypatch.setattr(evaluate, "CRITERIA", [(criterion, "R2", 2.0)])
    monkeypatch.setattr(evaluate, "eval_logs", lambda *args: None)
    assert evaluate.main(["--submission", str(tmp_path), "--out", str(out)]) == exit_code
    score = json.loads(out.read_text(encoding="utf-8"))
    assert score["checks"][0]["status"] == expected
