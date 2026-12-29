"""Reconstruct the four ready-to-run whole-beam cross-validation NPZ folds for Lake Trial 3.

To avoid storing four duplicate copies of the same 182 stereo images (640x360), the IEEE DataPort
archive stores `trial3_submerged_cable_base.npz` once together with four lightweight acoustic split
sidecars in `splits/trial3_fold_{0,1,2,3}_acoustic.npz`. This script losslessly reassembles them.
"""
import argparse
from pathlib import Path
import numpy as np


def unpack_trial3_folds(lake_dir: Path, out_dir: Path) -> list[Path]:
    base_path = lake_dir / "trial3_submerged_cable_base.npz"
    splits_dir = lake_dir / "splits"
    if not base_path.exists():
        raise FileNotFoundError(f"Base Trial 3 archive not found: {base_path}")
    out_dir.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []
    with np.load(base_path) as base_z:
        base_dict = {k: base_z[k] for k in base_z.files}
    for fold in range(4):
        ac_path = splits_dir / f"trial3_fold_{fold}_acoustic.npz"
        if not ac_path.exists():
            raise FileNotFoundError(f"Missing fold acoustic sidecar: {ac_path}")
        merged = dict(base_dict)
        with np.load(ac_path) as ac_z:
            for k in ac_z.files:
                merged[k] = ac_z[k]
        dst = out_dir / f"trial3_submerged_cable_beam{fold}.npz"
        np.savez_compressed(dst, **merged)
        outputs.append(dst)
        print(f"[OK] Wrote {dst} ({dst.stat().st_size / 1048576:.2f} MB)")
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description="Unpack deduplicated Lake Trial 3 four-fold NPZ files.")
    parser.add_argument("--lake-dir", type=Path, required=True, help="Extracted 01_xuyi_lake_field_trials folder")
    parser.add_argument("--out-dir", type=Path, default=None, help="Output directory (defaults to <lake-dir>/unpacked_folds)")
    args = parser.parse_args()
    out_dir = args.out_dir or (args.lake_dir / "unpacked_folds")
    unpack_trial3_folds(args.lake_dir, out_dir)


if __name__ == "__main__":
    main()
