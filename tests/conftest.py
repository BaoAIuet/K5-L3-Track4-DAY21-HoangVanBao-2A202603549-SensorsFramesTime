"""Cấu hình test: không mạng, không key, nạp log fixture một lần."""
from __future__ import annotations

import json
import math
import os
import socket
import sys
from pathlib import Path

import numpy as np
import pytest

LAB = Path(__file__).resolve().parents[1]
if str(LAB) not in sys.path:
    sys.path.insert(0, str(LAB))
FIX = LAB / "tests" / "fixtures"

for _k in ("OPENROUTER_API_KEY", "LLM_API_KEY"):
    os.environ.pop(_k, None)


@pytest.fixture(autouse=True)
def _no_network(monkeypatch):
    def guard(*a, **k):
        raise RuntimeError("Test không được dùng mạng")
    monkeypatch.setattr(socket.socket, "connect", guard)


@pytest.fixture(scope="session")
def params():
    return json.loads((FIX / "params_public.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def p1():
    from lib.io import load_log
    return load_log(FIX / "P1")


@pytest.fixture(scope="session")
def p2():
    from lib.io import load_log
    return load_log(FIX / "P2")


def true_T_B_L(truth) -> np.ndarray:
    th = math.radians(truth["theta_deg"])
    T = np.eye(4)
    T[:3, :3] = [[math.cos(th), -math.sin(th), 0], [math.sin(th), math.cos(th), 0], [0, 0, 1]]
    T[:3, 3] = (0.0, truth["d_m"], 0.9)
    return T


@pytest.fixture
def K():
    return np.array([[800.0, 0.0, 640.0], [0.0, 800.0, 360.0], [0.0, 0.0, 1.0]])
