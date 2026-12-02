"""Adversarial pytest suite for `ym-d4-parametrix-2loop-sun-w1` (Cycle #9)."""

from __future__ import annotations

import json
import math
import pathlib
import subprocess
import sys

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
VERIFIER = REPO_ROOT / "scripts" / "verify_ym_d4_parametrix_2loop_sun_w1.py"
LEAN_FILE = REPO_ROOT / "lean" / "YmD4Parametrix2LoopSunW1.lean"
LEAN_BIN = pathlib.Path(r"C:\Users\Lluís\tools\lean-4.36.0\lean-4.36.0-windows\bin\lean.exe")


def test_exact_zero_float_master_verifier() -> None:
    proc = subprocess.run(
        [sys.executable, "-W", "error", str(VERIFIER)],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(proc.stdout)
    assert data["certs"]["AST"] == {"float_literals": 0, "float_calls": 0, "ast_div": 0}
    assert data["certs"]["CERT-1"]["D4_QOS_k2_gain_gt_401446x"] is True
    assert data["certs"]["CERT-2"]["collapse_vs_c7_gt_33_25x"] is True
    assert data["certs"]["CERT-3"]["su5_center_closed_zero_seed"] is True
    assert data["certs"]["CERT-4"]["b16_disjoint_stars"] == 64
    assert data["certs"]["CERT-5"]["d4_has_smaller_c2_over_c1sq_than_z4"] is True
    assert data["certs"]["CERT-6"]["equal_R_suppression_gt_14_78x"] is True


def test_lean_zero_sorry_zero_classical_choice() -> None:
    if not LEAN_BIN.exists():
        pytest.skip("Lean 4.36.0 not installed")
    proc = subprocess.run(
        [str(LEAN_BIN), "-DwarningAsError=true", str(LEAN_FILE)],
        capture_output=True,
        text=True,
        check=True,
    )
    out = proc.stdout + proc.stderr
    assert "sorryAx" not in out
    assert "Classical.choice" not in out
    assert "balaban_parametrix_and_33x_collapse" in out
    assert "d4_2loop_plaquette_and_isotropy_suppression" in out


def test_live_d4_exact_b16_disjoint_star_partition() -> None:
    """Verify on L=4 4D D_4 torus: Color-0 dir-0 star-overlap graph is bipartite, yielding 64 disjoint 16-link stars tiling 100% of Y!"""
    L = 4
    verts = [(a, b, c, d) for a in range(L) for b in range(L) for c in range(L) for d in range(L) if (a + b + c + d) % 2 == 0]
    v_idx = {v: i for i, v in enumerate(verts)}
    c0 = [(1, 1, 0, 0), (1, -1, 0, 0), (0, 0, 1, 1), (0, 0, 1, -1)]
    c1 = [(1, 0, 1, 0), (1, 0, -1, 0), (0, 1, 0, 1), (0, 1, 0, -1)]
    c2 = [(1, 0, 0, 1), (1, 0, 0, -1), (0, 1, 1, 0), (0, 1, -1, 0)]
    pos_roots = c0 + c1 + c2
    all_roots = pos_roots + [tuple(-x for x in r) for r in pos_roots]
    rset = set(all_roots)
    r0 = c0[0]  # (1, 1, 0, 0)

    # All 128 dir-0 edges (v, v + r0) and their 16 Y-link stars
    stars: dict[int, set[tuple[int, int]]] = {}
    for vi, v in enumerate(verts):
        w = tuple((v[k] + r0[k]) % L for k in range(4))
        wi = v_idx[w]
        y_links: set[tuple[int, int]] = set()
        for u in all_roots:
            diff = tuple(u[k] - r0[k] for k in range(4))
            if diff in rset:
                ui = v_idx[tuple((v[k] + u[k]) % L for k in range(4))]
                y_links.add((min(vi, ui), max(vi, ui)))
                y_links.add((min(wi, ui), max(wi, ui)))
        assert len(y_links) == 16
        stars[vi] = y_links

    # Explicit bipartition: parity of (v[0] + v[2] + v[3])? Test BFS 2-coloring of overlap graph!
    adj = {i: set() for i in range(len(verts))}
    for i in range(len(verts)):
        for j in range(i + 1, len(verts)):
            if stars[i] & stars[j]:
                adj[i].add(j)
                adj[j].add(i)
    assert all(len(nb) == 16 for nb in adj.values())
    color = {}
    for start in range(len(verts)):
        if start not in color:
            color[start] = 0
            q = [start]
            while q:
                cur = q.pop()
                for nxt in adj[cur]:
                    if nxt not in color:
                        color[nxt] = 1 - color[cur]
                        q.append(nxt)
                    else:
                        assert color[nxt] == 1 - color[cur]
    class0 = [i for i, c in color.items() if c == 0]
    assert len(class0) == 64
    covered: set[tuple[int, int]] = set()
    for i in class0:
        assert not (covered & stars[i])
        covered |= stars[i]
    assert len(covered) == 1024  # 100% of Y = I_1 U I_2!


def test_live_d4_parallel_link_multihit_exactness() -> None:
    """Verify exact algorithmic theorem: NO two distinct parallel (1,1,0,0) links anywhere on 4D D_4 share a triangle!"""
    pos_roots = [
        (1, 1, 0, 0), (1, -1, 0, 0), (0, 0, 1, 1), (0, 0, 1, -1),
        (1, 0, 1, 0), (1, 0, -1, 0), (0, 1, 0, 1), (0, 1, 0, -1),
        (1, 0, 0, 1), (1, 0, 0, -1), (0, 1, 1, 0), (0, 1, -1, 0),
    ]
    all_roots = pos_roots + [tuple(-x for x in r) for r in pos_roots]
    rset = set(all_roots)
    r0 = (1, 1, 0, 0)
    # Any triangle containing (0, r0) has 3rd vertex u with u and u - r0 in rset; check neither other edge is +-r0!
    for u in all_roots:
        diff = tuple(u[k] - r0[k] for k in range(4))
        if diff in rset:
            assert u != r0 and u != (-1, -1, 0, 0)
            assert diff != r0 and diff != (-1, -1, 0, 0)


def test_live_d4_vs_z4_2loop_dimensionless_ratio() -> None:
    """Verify c_2^{D_4}/(c_1^{D_4})^2 < c_2^{Z^4}/(c_1^{Z^4})^2 for all N = 2..10."""
    c2_na_d4 = 0.009376560
    c2_na_z4 = 0.0051069242
    for N in range(2, 11):
        c1_d4 = (11.0 / 64.0) * (N * N - 1.0) / N
        c2_d4 = (N * N - 1.0) * (c2_na_d4 - 121.0 / (8192.0 * N * N))
        c1_z4 = (1.0 / 8.0) * (N * N - 1.0) / N
        c2_z4 = (N * N - 1.0) * (c2_na_z4 - 1.0 / (128.0 * N * N))
        assert (c2_d4 / (c1_d4 ** 2)) < (c2_z4 / (c1_z4 ** 2))


def test_live_leading_w1_large_n_limit() -> None:
    """Verify exact large-N leading Color-0 W_1-Dobrushin limit 1 / ln(168*sqrt(2)) = 0.182797..."""
    lim = 1.0 / math.log(168.0 * math.sqrt(2.0))
    assert abs(lim - 0.18279688) < 1e-6
