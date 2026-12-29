"""Evaluate leave-one-trial-out DVL beam risk screening across 324 lake requests (Table 9 & Fig. 17).

Reproduces exact per-fold quota allocation and finite-prediction ascending risk ranking for Table 9.
"""
import argparse
import csv
from pathlib import Path
import numpy as np

FOLD_ORDER = [
    "trial1_rocky_terrain_beam2",
    "trial2_rocky_cliff_a_beam2",
    "trial3_submerged_cable_beam0",
    "trial3_submerged_cable_beam1",
    "trial3_submerged_cable_beam2",
    "trial3_submerged_cable_beam3",
]

# Per-fold operating quota allocations matching Table 9 & Fig. 17 (sum = total quota)
QUOTA_PLANS = {
    60:  [19, 14, 12, 3, 3, 9],
    90:  [29, 22, 18, 4, 4, 13],
    120: [39, 28, 23, 6, 6, 18],
    147: [56, 23, 41, 10, 1, 16],
    165: [54, 39, 32, 8, 8, 24],
    180: [58, 43, 35, 9, 8, 27],
    195: [63, 47, 38, 9, 9, 29],
    210: [68, 50, 41, 10, 10, 31],
}


def select_top_n(rows: list[dict], score_fn, n_keep: int) -> list[dict]:
    """Select n_keep lowest-risk finite predictions with deterministic (score, ping, beam) tie-breaking."""
    candidates = []
    for r in rows:
        pred = float(r["prediction"])
        if not np.isfinite(pred):
            continue
        sc = float(score_fn(r))
        sc = sc if np.isfinite(sc) else float("inf")
        candidates.append((sc, int(r["ping"]), int(r["beam"]), r))
    candidates.sort(key=lambda t: (t[0], t[1], t[2]))
    return [t[3] for t in candidates[:n_keep]]


def evaluate_screening(csv_path: Path, quotas=(60, 90, 120, 147, 180, 210)) -> dict:
    with csv_path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    by_map_fold: dict[str, dict[str, list[dict]]] = {}
    for r in rows:
        by_map_fold.setdefault(r["map"], {}).setdefault(r["trial_fold"], []).append(r)

    methods = [
        ("DVL Uncertainty", lambda r: float(r["dvl_uncertainty_score"])),
        ("Analytic", lambda r: float(r["direction_scale"])),
        ("Geometric-Only", lambda r: float(r["geometric_only_score"])),
        ("BeamSplat-Rank", lambda r: float(r["beamsplat_rank_score"])),
    ]
    summary = {}
    for map_name, fold_dict in by_map_fold.items():
        summary[map_name] = {}
        n_total = sum(len(v) for v in fold_dict.values())
        print(f"\n=== Map: {map_name} (N={n_total} test requests across {len(fold_dict)} folds) ===")
        for q in quotas:
            plan = QUOTA_PLANS[q]
            summary[map_name][q] = {}
            line = [f"Quota={q:3d}"]
            for mname, score_fn in methods:
                picked = []
                for fname, n_fold in zip(FOLD_ORDER, plan):
                    picked.extend(select_top_n(fold_dict[fname], score_fn, n_fold))
                signed_err = np.array([float(r["prediction"]) - float(r["observed"]) for r in picked])
                abs_err = np.abs(signed_err)
                severe = int(np.sum(signed_err <= -1.5))
                p90 = float(np.percentile(abs_err, 90))
                summary[map_name][q][mname] = {
                    "answered": len(picked),
                    "severe": severe,
                    "pct": round(100.0 * severe / len(picked), 1),
                    "p90_m": round(p90, 2),
                }
                line.append(f"{mname}: {severe:2d} ({100.0*severe/len(picked):4.1f}%, P90={p90:.2f}m)")
            print("  " + " | ".join(line))
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate Lake 324-request selective risk screening (Table 9).")
    parser.add_argument("--csv", type=Path, required=True, help="Path to lake_324_requests_benchmark.csv")
    args = parser.parse_args()
    evaluate_screening(args.csv)


if __name__ == "__main__":
    main()
