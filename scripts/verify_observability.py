"""Verify Section 3.3 analytical observability and optical texture decay laws (Fig. 4).

1. Oblique-beam directional observability: analytic rank-1 posterior variance vs 200,000-sample
   Monte Carlo verification across incidence angles 0, 25, 45, 65, 75 deg.
2. Exponential optical texture Fisher information decay: log-slopes -0.30, -0.80, -1.60 and
   90.9% relative loss at 2.0 m vs 0.5 m under high turbidity (beta_D = 0.80 m^-1).
"""
import numpy as np


def verify_oblique_beam_observability(n_mc: int = 200_000, seed: int = 42) -> list[dict]:
    rng = np.random.default_rng(seed)
    sigma_z0 = 0.30  # m vertical prior std -> prior var = 0.09 m^2
    sigma_r = 0.22   # m slant-range measurement noise std
    c_prior = sigma_z0 ** 2
    tau2 = sigma_r ** 2
    rows = []
    for deg in (0, 25, 45, 65, 75):
        cos_th = float(np.cos(np.deg2rad(deg)))
        # Measurement equation: r = z / cos(theta) + eps  =>  h = 1 / cos(theta)
        h = 1.0 / cos_th
        # Analytic rank-1 covariance update (Eq. 8)
        c_post_analytic = c_prior - (c_prior * h) ** 2 / (tau2 + (h ** 2) * c_prior)
        slant_var = (sigma_r / cos_th) ** 2
        # Monte Carlo verification via importance-free Gaussian posterior sampling
        z_prior = rng.normal(0.0, sigma_z0, size=n_mc)
        r_obs = h * z_prior + rng.normal(0.0, sigma_r, size=n_mc)
        gain = (c_prior * h) / (tau2 + (h ** 2) * c_prior)
        z_err = z_prior - gain * r_obs
        c_post_mc = float(np.var(z_err))
        rows.append({
            "incidence_deg": deg,
            "vertical_prior_m2": round(c_prior, 5),
            "vertical_analytic_m2": round(c_post_analytic, 5),
            "vertical_mc_m2": round(c_post_mc, 5),
            "slant_var_m2": round(slant_var, 5),
        })
    return rows


def verify_optical_texture_decay() -> dict:
    betas = {"Clear": 0.15, "Moderate": 0.40, "High": 0.80}
    out = {}
    for name, b in betas.items():
        log_slope = -2.0 * b
        ratio_2m_vs_05m = float(np.exp(-2.0 * b * (2.0 - 0.5)))
        out[name] = {
            "beta_D": b,
            "exact_log_slope": round(log_slope, 4),
            "remaining_at_2m_vs_05m_pct": round(100.0 * ratio_2m_vs_05m, 2),
            "loss_at_2m_vs_05m_pct": round(100.0 * (1.0 - ratio_2m_vs_05m), 2),
        }
    return out


def main() -> None:
    print("=== Section 3.3.1-3.3.2 Oblique-Beam Observability (200k Monte Carlo) ===")
    for row in verify_oblique_beam_observability():
        print(f"  theta={row['incidence_deg']:2d} deg | analytic={row['vertical_analytic_m2']:.5f} m^2 | "
              f"MC={row['vertical_mc_m2']:.5f} m^2 | slant_var={row['slant_var_m2']:.5f} m^2")
    print("\n=== Section 3.3.3 Optical Texture Fisher Information Decay ===")
    for name, val in verify_optical_texture_decay().items():
        print(f"  {name:8s} (beta_D={val['beta_D']:.2f} m^-1): log-slope={val['exact_log_slope']:.2f}, "
              f"2.0 m vs 0.5 m remaining={val['remaining_at_2m_vs_05m_pct']:.1f}% (loss={val['loss_at_2m_vs_05m_pct']:.1f}%)")


if __name__ == "__main__":
    main()
