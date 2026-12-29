"""Automated verification for the BeamSplat Stage 1 public pre-release repository."""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.verify_observability import verify_oblique_beam_observability, verify_optical_texture_decay
from scripts.run_lake_risk_screening import evaluate_screening


def check_hygiene() -> None:
    pat_leak = re.compile(r"\b(A50|ZED\w*|WaterLinked|BlueROV\w*)\b|[DE]:\\\\|C:\\\\Users|[\u4e00-\u9fff]", re.I)
    pat_auv = re.compile(r"\b(AUVs?|autonomous underwater vehicles?)\b", re.I)
    leaks = []
    auv_hits = []
    for p in ROOT.rglob("*"):
        if not p.is_file() or p.name == "verify_prerelease.py" or ".git" in p.parts:
            continue
        if p.suffix.lower() in {".py", ".md", ".txt", ".json", ".csv", ".yml", ".cff"}:
            txt = p.read_text(encoding="utf-8", errors="ignore")
            if m := pat_leak.search(txt):
                leaks.append((str(p.relative_to(ROOT)), m.group(0)))
            if m2 := pat_auv.search(txt):
                auv_hits.append((str(p.relative_to(ROOT)), m2.group(0)))
    assert not leaks, f"Sanitization leaks found: {leaks}"
    assert not auv_hits, f"Legacy AUV terminology found: {auv_hits}"
    print("[PASS] Hygiene & UUV-only terminology audit clean (0 leaks, 0 AUV occurrences)")


def check_syntax() -> None:
    files = sorted(p for p in ROOT.rglob("*.py") if "__pycache__" not in p.parts)
    for p in files:
        ast.parse(p.read_text(encoding="utf-8"), filename=str(p))
    print(f"[PASS] AST syntax verified for all {len(files)} Python files")


def check_observability() -> None:
    rows = verify_oblique_beam_observability(n_mc=200_000, seed=42)
    for r in rows:
        assert abs(r["vertical_analytic_m2"] - r["vertical_mc_m2"]) < 0.001, r
    opt = verify_optical_texture_decay()
    assert opt["Clear"]["exact_log_slope"] == -0.30
    assert opt["Moderate"]["exact_log_slope"] == -0.80
    assert opt["High"]["exact_log_slope"] == -1.60
    assert abs(opt["High"]["loss_at_2m_vs_05m_pct"] - 90.93) < 0.1
    print("[PASS] Section 3.3 observability (200k MC) & optical decay verified")


def check_table9() -> None:
    csv_path = ROOT / "benchmarks" / "lake_324_requests_benchmark.csv"
    res = evaluate_screening(csv_path, quotas=(147,))
    assert res["BaseMap"][147]["DVL Uncertainty"]["severe"] == 20
    assert res["BaseMap"][147]["BeamSplat-Rank"]["severe"] == 6
    assert res["GeometricGating"][147]["DVL Uncertainty"]["severe"] == 12
    assert res["GeometricGating"][147]["BeamSplat-Rank"]["severe"] == 5
    print("[PASS] Table 9 lake screening benchmark verified (BaseMap 20->6, GeometricGating 12->5)")


if __name__ == "__main__":
    check_hygiene()
    check_syntax()
    check_observability()
    check_table9()
    print("\nALL PRE-RELEASE CHECKS PASSED!")
