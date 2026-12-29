# BeamSplat: Acoustic-Optical 3D Gaussian Mapping for Underwater Vehicles in Turbid Environments

> **Pre-Release Repository (Under Peer Review)**  
> Authors: *Anonymous Authors* (to be updated upon publication)  
> Target Journal: *Journal of Ocean Engineering and Science*

![BeamSplat Dataset Preview](assets/dataset_preview.png)

## 1. Overview

**BeamSplat** is a two-stage acoustic-optical 3D Gaussian mapping and depth uncertainty estimation method for an inspection unmanned underwater vehicle (UUV) equipped with a standard stereo camera and a four-beam bottom-tracking Doppler Velocity Log (DVL) in turbid underwater environments:

- **Stage I (Acoustic-Optical Mapping & Observability Analysis):** Fuses physical underwater imaging, stereo depth supervision, local tangent-plane oblique DVL cone constraints, and a visual foreground mask to recover blind-zone 3D geometry.
- **Stage II (Fixed-Map Depth Uncertainty, 3D Occupancy Filtering & Active View Planning):** Quantifies depth uncertainty on the fixed Stage I map without re-optimization via Gauss-Newton block covariances and two-step perturbed re-rendering to guide 10 cm 3D occupancy filtering and closed-loop active view planning.

## 2. Release Roadmap

To support transparency during peer review while protecting unpublished core training components prior to acceptance, this repository follows a staged release schedule:

- [x] **Section 3.3 Theoretical Verification (`scripts/verify_observability.py`)**: Analytic rank-1 oblique-beam observability vs. 200,000-sample Monte Carlo verification and exponential optical texture information decay.
- [x] **Section 4.4.2 Lake Field Trial Benchmark (`benchmarks/lake_324_requests_benchmark.csv` & `scripts/run_lake_risk_screening.py`)**: Exact cross-trial DVL risk screening across all 324 lake test requests and operating quotas (Table 9).
- [x] **FLSea-VI Evaluation Manifests (`manifests/flsea_vi/`)**: Verified pose audits, reprojection statistics, and fitting-and-test splits for `Flatiron A` and `Flatiron B` (third-party raw imagery is not redistributed).
- [x] **Dataset Utilities (`scripts/inspect_dataset.py`, `scripts/unpack_lake_folds.py`)**: NPZ schema inspection and lossless 4-fold Lake Trial 3 reassembly tools.
- [ ] **Full Stage I Acoustic-Optical 3DGS Training Pipeline** *(to be released upon publication)*.
- [ ] **Full Stage II Fixed-Map Uncertainty, 3D Occupancy Filtering & Active View Planning** *(to be released upon publication)*.
- [ ] **Full HoloOcean & Lake UUV Field Trial Benchmark Dataset (IEEE DataPort DOI)** *(to be released upon publication)*.

## 3. Quick Start (CPU Only, < 5 Seconds)

```bash
pip install -r requirements.txt

# 1. Verify Section 3.3 oblique-beam observability (200k Monte Carlo) and optical texture decay (Fig. 4)
python scripts/verify_observability.py

# 2. Reproduce Section 4.4.2 lake cross-trial DVL risk screening across 324 test requests (Table 9)
python scripts/run_lake_risk_screening.py --csv benchmarks/lake_324_requests_benchmark.csv

# 3. Run automated pre-release verification suite
python -B tests/verify_prerelease.py
```

### Expected Lake Risk Screening Summary (Operating Quota = 147 / 324)

| Map Configuration | DVL Uncertainty | Analytic | Geometric-Only | BeamSplat-Rank |
| --- | --- | --- | --- | --- |
| **BaseMap** | 20 severe (13.6%, P90 = 2.19 m) | 19 severe (12.9%, P90 = 2.09 m) | 6 severe (4.1%, P90 = 1.46 m) | **6 severe (4.1%, P90 = 1.46 m)** |
| **GeometricGating** | 12 severe (8.2%, P90 = 1.60 m) | 11 severe (7.5%, P90 = 1.57 m) | 6 severe (4.1%, P90 = 1.46 m) | **5 severe (3.4%, P90 = 1.45 m)** |

## 4. Repository Structure

```text
BeamSplat/
├── assets/            # Dataset preview figure
├── benchmarks/        # Lake field trial 324-request selective risk screening benchmark (CSV)
├── manifests/         # FLSea-VI Flatiron A & B verified split and pose manifests
├── scripts/           # Standalone verification, Table 9 reproduction, and dataset utilities
├── tests/             # Automated pre-release verification tests
├── CITATION.cff
├── LICENSE
├── environment.yml
├── requirements.txt
└── README.md
```

## 5. License

This repository is released under the [MIT License](LICENSE). Third-party FLSea-VI imagery remains subject to its original license (see `manifests/flsea_vi/FLSEA_VI_DOWNLOAD_GUIDE.md`).
