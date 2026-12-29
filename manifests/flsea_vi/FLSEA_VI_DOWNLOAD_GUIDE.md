# FLSea-VI Open-Sea Benchmark Manifests (Flatiron A & B)

## Licensing Notice
The **FLSea-VI** open-sea dataset is an external third-party benchmark published by:
> Y. Randall, O. Lifschitz, T. Treibitz, "FLSea: underwater visual-inertial and stereovision forward-looking data sets," *Journal of Field Robotics*, vol. 43, no. 8, pp. 5260-5275, 2026.

To strictly respect third-party licensing under IEEE DataPort's CC-BY 4.0 terms, raw FLSea-VI imagery and depth maps are **not** redistributed here. Instead, this archive provides:
- Exact 82-fitting / 10-test view split manifests (`flatiron_A_split.json`, `flatiron_B_split.json`);
- Independent camera pose verification audits (`pose_audit.json`, `held_reprojection_px.json`: 0.155 px and 0.186 px reprojection error);
- Verified camera pose trajectories (`sealed_poses.npz`).

## Reproduction Steps
1. Download the official `Flatiron` sequences from the FLSea dataset portal.
2. Run `python scripts/prepare_flsea_vi.py` from `BeamSplat_Code` using the manifests in this archive to generate exact `484 x 304` inputs matching Table 7 and Fig. 13.
