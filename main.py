"""
Reproduction pipeline of "Temporal Stability of Gender Differences in Climate Change
Discourse on Twitter (2007-2019)".

The per-year gender x stance aggregates in data/ are read, and the annual L1 distance
between the male and the female stance proportions, the statistical analyses (i)-(vii) of
Methods and the additional checks of Limitations are computed. Tables 1 and 2,
Figures 1-5 and the intermediate series are written to outputs/, together with
verification_report.md, which compares the computed values with the values printed in the
manuscript, and manifest.json, which lists the output files with their SHA-256 hashes.

The aggregates in data/ are sufficient to run this script; preprocess.py regenerates them
from the raw corpus.
"""

from pathlib import Path
import hashlib
import json

from scipy import stats as sps

import config as cfg
from repro import bootstrap, io_data, l1_metric, stats_tests, tables, verify
from repro.fig1_l1_trend import make_figure as make_fig1
from repro.fig2_dual_axis import make_figure as make_fig2
from repro.fig3_heatmap_3row import make_figure as make_fig3
from repro.fig4_diff_heatmap import make_figure as make_fig4
from repro.fig5_correlation_panel import make_figure as make_fig5


def sha256(p: Path) -> str:
    """SHA-256 hash of the file p."""
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    cfg.OUT_DIR.mkdir(parents=True, exist_ok=True)
    cfg.FIG_DIR.mkdir(parents=True, exist_ok=True)
    cfg.TABLE_DIR.mkdir(parents=True, exist_ok=True)
    cfg.INTER_DIR.mkdir(parents=True, exist_ok=True)

    # Stance proportions of each gender and the annual L1 distance (Methods, L1 distance metric)
    df = io_data.load_yearly_stance(2007, 2019, cfg.DATA_DIR)
    male_r, female_r = io_data.pivot_ratios(df)    # one row per year; columns believer, denier, neutral

    ratio_rows = df[
        ["Year", "Gender", "Believer_Ratio", "Denier_Ratio", "Neutral_Ratio"]
    ].sort_values(["Year", "Gender"])
    ratio_rows.to_csv(cfg.INTER_DIR / "gender_stance_ratios.csv", index=False)

    l1_df = l1_metric.compute_annual_l1(male_r, female_r)
    l1_df.to_csv(cfg.INTER_DIR / "annual_l1.csv", index=False)

    # (v) Bootstrap 95% intervals of the annual L1
    ci_df = bootstrap.bootstrap_l1_ci(df, B=cfg.B_BOOTSTRAP, seed=cfg.SEED)
    ci_df[["Year", "L1_lo", "L1_hi"]].to_csv(cfg.INTER_DIR / "bootstrap_ci.csv", index=False)

    # (i) Linear regression of L1 on year, (ii) TOST of the slope, (iii) Chow test at 2014/2015
    lr = stats_tests.linreg_l1_vs_year(l1_df.Year, l1_df.L1)
    tost = stats_tests.tost_slope(
        lr["slope"], lr["slope_se"], lr["df"], delta=cfg.TOST_DELTA
    )
    chow = stats_tests.chow_test(lr["x"], lr["y"], split_idx=cfg.CHOW_SPLIT_INDEX)

    # (iv) Normality and heteroscedasticity of the residuals
    sh = stats_tests.shapiro_residuals(lr["residuals"])
    bp = stats_tests.breusch_pagan_nR2(lr["x"], lr["residuals"])

    # (vi) Welch t-tests of the believer ratio between 2007-2014 and 2015-2019, for each gender
    welch_f = stats_tests.welch_t_period(
        female_r.index.values,
        female_r.believer.values,
        pre_window=cfg.PRE_WINDOW,
        post_window=cfg.POST_WINDOW,
    )
    welch_m = stats_tests.welch_t_period(
        male_r.index.values,
        male_r.believer.values,
        pre_window=cfg.PRE_WINDOW,
        post_window=cfg.POST_WINDOW,
    )

    # Cross-gender Pearson correlations of the ratios (Results), of their year-to-year
    # changes and within each window (vii)
    pear = stats_tests.cross_gender_pearson(male_r, female_r)
    pear_diff = stats_tests.cross_gender_diff_pearson(male_r, female_r, exclude_transition_year=2014)
    pear_period = stats_tests.cross_gender_period_pearson(
        male_r, female_r, pre_window=cfg.PRE_WINDOW, post_window=cfg.POST_WINDOW
    )

    # (iv) Durbin-Watson statistic of the residuals
    dw = stats_tests.durbin_watson(lr["residuals"])

    # (vi) Welch t-test of the L1 distance between the two windows
    welch_l1 = stats_tests.welch_t_l1_pre_post(
        l1_df.Year.values,
        l1_df.L1.values,
        pre_window=cfg.PRE_WINDOW,
        post_window=cfg.POST_WINDOW,
    )

    # (iv) Newey-West HAC standard error of the slope with bandwidth L = 2, the 95%
    # confidence interval slope +/- t(0.975, n - 2) * SE_HAC, and the standard errors with
    # L = 1 and L = 3
    hac = stats_tests.newey_west_slope_se(lr["x"], lr["residuals"], max_lag=2)
    t_crit = sps.t.ppf(0.975, lr["df"])
    hac["ci_low"] = lr["slope"] - t_crit * hac["se_hac"]
    hac["ci_high"] = lr["slope"] + t_crit * hac["se_hac"]
    hac["se_hac_L1"] = stats_tests.newey_west_slope_se(
        lr["x"], lr["residuals"], max_lag=1
    )["se_hac"]
    hac["se_hac_L3"] = stats_tests.newey_west_slope_se(
        lr["x"], lr["residuals"], max_lag=3
    )["se_hac"]

    # Largest Chow F over all split points (iii), and the test of a break at 2014/2015
    # that does not assume equal error variances (Limitations)
    chow_scan = stats_tests.chow_scan(lr["x"], lr["y"])
    hc3 = stats_tests.hc3_segmented_wald(lr["x"], lr["y"], split_idx=cfg.CHOW_SPLIT_INDEX)

    # Linear regression repeated on the series that starts in a later year (Limitations)
    lr_start = {}
    for start in cfg.START_YEARS:
        later = l1_df[l1_df.Year >= start]
        lr_start[start] = stats_tests.linreg_l1_vs_year(later.Year, later.L1)

    # The checks below (Limitations) use the bootstrap, so their last digits depend on the
    # random draws; they are reproduced with the seed cfg.SEED. They use a separate run
    # with cfg.B_BIAS resamples (see config.py), which takes a few seconds.
    boot = bootstrap.bootstrap_l1_ci(df, B=cfg.B_BIAS, seed=cfg.SEED)
    boot = boot.set_index("Year").loc[l1_df.Year]     # rows in the year order of l1_df
    observed_l1 = l1_df.L1.values

    # Regression weighted by 1 / width^2 of the bootstrap interval, so that the years
    # with a wide interval (few tweets) count less.
    interval_width = boot.L1_hi.values - boot.L1_lo.values
    ivw = stats_tests.weighted_slope(lr["x"], lr["y"], 1.0 / interval_width**2)

    # Bias of the annual L1, bias = mean of the resampled L1 - observed L1, and the
    # bias-corrected series observed L1 - bias.
    l1_bias = boot.L1_boot_mean.values - observed_l1
    l1_corrected = observed_l1 - l1_bias

    # Linear regression and Welch t-test repeated on the bias-corrected series
    lr_bc = stats_tests.linreg_l1_vs_year(l1_df.Year, l1_corrected)
    welch_bc = stats_tests.welch_t_l1_pre_post(
        l1_df.Year.values,
        l1_corrected,
        pre_window=cfg.PRE_WINDOW,
        post_window=cfg.POST_WINDOW,
    )

    # Tables 1 and 2
    t1 = tables.build_table1(df)
    t2 = tables.build_table2({"lr": lr, "tost": tost, "chow": chow, "sh": sh, "bp": bp, "dw": dw, "welch_l1": welch_l1, "hac": hac})
    tables.to_csv_md(t1, cfg.TABLE_DIR / "table1.csv", cfg.TABLE_DIR / "table1.md")
    tables.to_csv_md(t2, cfg.TABLE_DIR / "table2.csv", cfg.TABLE_DIR / "table2.md")

    # Figures 1-5
    fig_paths = [
        make_fig1(l1_df, ci_df, lr),
        make_fig2(l1_df, male_r, female_r),
        make_fig3(male_r, female_r),
        make_fig4(male_r, female_r),
        make_fig5(male_r, female_r, l1_df, lr),
    ]

    # Comparison with the values printed in the manuscript
    pass_n, total_n, report = verify.run_checks(
        {
            "l1_df": l1_df,
            "lr": lr,
            "tost": tost,
            "chow": chow,
            "sh": sh,
            "bp": bp,
            "welch_f": welch_f,
            "welch_m": welch_m,
            "pear": pear,
            "ci_df": ci_df,
            "dw": dw,
            "welch_l1": welch_l1,
            "hac": hac,
            "pear_diff": pear_diff,
            "pear_period": pear_period,
            "chow_scan": chow_scan,
            "hc3": hc3,
            "lr_start": lr_start,
            "ivw": ivw,
            "l1_bias": l1_bias,
            "lr_bc": lr_bc,
            "welch_bc": welch_bc,
        }
    )
    (cfg.OUT_DIR / "verification_report.md").write_text(report, encoding="utf-8")

    # List of the output files: path relative to the repository root, SHA-256 hash, size
    manifest_paths = [
        cfg.INTER_DIR / "annual_l1.csv",
        cfg.INTER_DIR / "gender_stance_ratios.csv",
        cfg.INTER_DIR / "bootstrap_ci.csv",
        cfg.TABLE_DIR / "table1.csv",
        cfg.TABLE_DIR / "table1.md",
        cfg.TABLE_DIR / "table2.csv",
        cfg.TABLE_DIR / "table2.md",
        cfg.OUT_DIR / "verification_report.md",
        *fig_paths,
    ]
    manifest = []
    for p in manifest_paths:
        if p.exists():
            manifest.append(
                {
                    "path": p.relative_to(cfg.ROOT).as_posix(),
                    "sha256": sha256(p),
                    "size": p.stat().st_size,
                }
            )
    (cfg.OUT_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )

    print(f"Summary: {pass_n}/{total_n} checks PASS")


if __name__ == "__main__":
    main()
