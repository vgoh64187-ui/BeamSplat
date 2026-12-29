"""Inspect any BeamSplat NPZ benchmark file and report summary statistics."""
import argparse
from pathlib import Path
import numpy as np


def summarize_npz(path: Path) -> dict:
    with np.load(path, allow_pickle=False) as z:
        info = {"file": str(path), "keys": sorted(z.files)}
        if "rgb" in z:
            rgb = z["rgb"]
            info["views"] = int(rgb.shape[0])
            info["resolution_hw"] = [int(rgb.shape[1]), int(rgb.shape[2])]
        if "view_test" in z:
            vt = z["view_test"].astype(bool)
            info["fit_views"] = int((~vt).sum())
            info["test_views"] = int(vt.sum())
        if "stereo_depth" in z:
            sd = z["stereo_depth"]
            if "side" in z:
                left_mask = z["side"] == 0
                sd_left = sd[left_mask]
            else:
                sd_left = sd
            valid_frac = float(np.mean(sd_left > 0.0))
            info["left_stereo_valid_pct"] = round(100.0 * valid_frac, 2)
            info["left_stereo_blind_pct"] = round(100.0 * (1.0 - valid_frac), 2)
        if "distance" in z:
            info["acoustic_beams"] = int(len(z["distance"]))
        if "acoustic_role" in z:
            role = z["acoustic_role"]
            info["acoustic_train"] = int((role == 0).sum())
            info["acoustic_test"] = int((role == 2).sum())
    return info


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect BeamSplat NPZ benchmark files.")
    parser.add_argument("paths", type=Path, nargs="+", help="One or more .npz files or directories")
    args = parser.parse_args()
    files = []
    for p in args.paths:
        if p.is_dir():
            files.extend(sorted(p.rglob("*.npz")))
        else:
            files.append(p)
    for f in files:
        info = summarize_npz(f)
        print(f"=== {f.name} ===")
        for k, v in info.items():
            if k != "file":
                print(f"  {k:24s}: {v}")


if __name__ == "__main__":
    main()
