"""
Comparison of the computed values with the values printed in the manuscript.

Each row of REFS is a check, reported as PASS or FAIL: the computed value, rounded to
the number of digits printed in the manuscript, must equal the printed value. main.py
writes the report to outputs/verification_report.md.
"""


# (label, value as printed in the manuscript). (i)-(vii) are the items of Methods,
# Statistical analyses.
REFS = [
    # annual L1 distance: mean, minimum and maximum (Results)
    ("L1_mean", "0.0714"),
    ("L1_min", "0.0249"),
    ("L1_max", "0.1316"),
    # (i) linear regression of L1 on year; the interval uses t(0.975, 11) = 2.20099
    ("slope", "-0.00079"),
    ("slope_p", "0.767"),
    ("r2", "0.0083"),
    ("ci_low", "-0.0065"),
    ("ci_high", "0.0049"),
    # (ii) TOST of the slope, p_max
    ("tost_p", "0.067"),
    # (iii) Chow test at 2014/2015; largest Chow F over all split points, the last year
    # of the first regime at that split (2009 is the split 2009/2010), its p-value and
    # that p-value multiplied by the number of split points (Bonferroni)
    ("chow_F", "4.42"),
    ("chow_p", "0.046"),
    ("chow_scan_max_F", "7.22"),
    ("chow_scan_max_split_year", "2009"),
    ("chow_scan_max_p", "0.013"),
    ("chow_scan_max_p_bonferroni", "0.13"),
    # (iv) Shapiro-Wilk and Breusch-Pagan tests and Durbin-Watson statistic of the residuals
    ("shapiro_W", "0.972"),
    ("shapiro_p", "0.915"),
    ("bp_LM", "2.43"),
    ("bp_p", "0.119"),
    ("durbin_watson", "1.155"),
    # (iv) Newey-West HAC standard error of the slope, Bartlett kernel: bandwidth L = 2
    # with its ratio to the usual standard error and the 95% interval, then L = 1 and L = 3
    ("hac_slope_se", "0.00248"),
    ("hac_se_ratio", "0.953"),
    ("hac_ci_low", "-0.0063"),
    ("hac_ci_high", "0.0047"),
    ("hac_slope_se_L1", "0.00253"),
    ("hac_slope_se_L3", "0.00235"),
    # (vi) Welch t-tests between 2007-2014 (pre) and 2015-2019 (post): |t|, degrees of
    # freedom, p and the two means, for the female (f) and the male (m) believer ratio
    # and for the L1 distance
    ("welch_f_t", "11.68"),
    ("welch_f_df", "10.03"),
    ("welch_f_p", "3.67e-7"),
    ("welch_f_pre_mean", "0.397"),
    ("welch_f_post_mean", "0.759"),
    ("welch_m_t", "12.32"),
    ("welch_m_df", "9.30"),
    ("welch_m_p", "4.56e-7"),
    ("welch_m_pre_mean", "0.403"),
    ("welch_m_post_mean", "0.735"),
    ("welch_l1_t", "1.99"),
    ("welch_l1_df", "9.66"),
    ("welch_l1_p", "0.076"),
    ("welch_l1_pre_mean", "0.0828"),
    ("welch_l1_post_mean", "0.0531"),
    # cross-gender Pearson correlations of the yearly ratios (Abstract; Results)
    ("pearson_believer_r", "0.995"),
    ("pearson_believer_p", "3.52e-12"),
    ("pearson_denier_r", "0.957"),
    ("pearson_denier_p", "3.11e-7"),
    ("pearson_neutral_r", "0.990"),
    ("pearson_neutral_p", "9.93e-11"),
    # (vii) the same correlations of the year-to-year changes, with all 12 pairs and
    # without the pair 2014 -> 2015
    ("pearson_diff_believer_r", "0.979"),
    ("pearson_diff_believer_p", "3.3e-8"),
    ("pearson_diff_denier_r", "0.913"),
    ("pearson_diff_denier_p", "3.4e-5"),
    ("pearson_diff_neutral_r", "0.981"),
    ("pearson_diff_neutral_p", "1.7e-8"),
    ("pearson_diff_believer_r_excl_transition", "0.951"),
    ("pearson_diff_believer_p_excl_transition", "6.8e-6"),
    ("pearson_diff_denier_r_excl_transition", "0.766"),
    ("pearson_diff_denier_p_excl_transition", "0.006"),
    ("pearson_diff_neutral_r_excl_transition", "0.980"),
    ("pearson_diff_neutral_p_excl_transition", "1.4e-7"),
    # (vii) the same correlations within 2007-2014 (pre) and within 2015-2019 (post)
    ("pearson_period_believer_pre_r", "0.911"),
    ("pearson_period_denier_pre_r", "0.905"),
    ("pearson_period_neutral_pre_r", "0.897"),
    ("pearson_period_believer_post_r", "0.987"),
    ("pearson_period_neutral_post_r", "0.976"),
    ("pearson_period_denier_post_r", "0.60"),
    ("pearson_period_denier_post_p", "0.28"),
    # Limitations: HC3 Wald test of a break at 2014/2015, and the ratio of the residual
    # variances of 2007-2014 and 2015-2019 ("about five")
    ("hc3_wald_F", "6.06"),
    ("hc3_wald_p", "0.022"),
    ("resid_var_ratio", "5"),
    # Limitations: slope and p-value of the regression when the series starts in 2008,
    # 2009, 2010 or 2011 (for 2008 and 2009 the manuscript prints the p-value only)
    ("start_2008_slope_p", "0.84"),
    ("start_2009_slope_p", "0.32"),
    ("start_2010_slope", "-0.0074"),
    ("start_2010_slope_p", "0.023"),
    ("start_2011_slope", "-0.0097"),
    ("start_2011_slope_p", "0.012"),
    # Limitations, computed from the bootstrap: regression weighted by 1 / width^2 of the
    # bootstrap interval; bias of the annual L1 in 2007 and its mean in each window;
    # regression and Welch t-test of the bias-corrected series
    ("ivw_slope", "-0.0007"),
    ("ivw_slope_p", "0.71"),
    ("l1_bias_2007", "0.017"),
    ("l1_bias_mean_2007_2014", "0.0025"),
    ("l1_bias_mean_2015_2019", "0.0001"),
    ("bias_corrected_slope", "-0.0002"),
    ("bias_corrected_slope_p", "0.94"),
    ("bias_corrected_welch_l1_t", "1.79"),
    ("bias_corrected_welch_l1_p", "0.10"),
]


def _computed(inputs):
    """Computed values, with the labels of REFS as keys."""
    l1_df = inputs["l1_df"]
    years = l1_df["Year"].to_numpy()
    lr = inputs["lr"]
    chow = inputs["chow"]
    scan = inputs["chow_scan"]
    hac = inputs["hac"]
    bias = inputs["l1_bias"]
    values = {
        "L1_mean": l1_df["L1"].mean(),
        "L1_min": l1_df["L1"].min(),
        "L1_max": l1_df["L1"].max(),
        "slope": lr["slope"],
        "slope_p": lr["pvalue"],
        "r2": lr["r2"],
        "ci_low": lr["ci_low"],
        "ci_high": lr["ci_high"],
        "tost_p": inputs["tost"]["p_max"],
        "chow_F": chow["F"],
        "chow_p": chow["p"],
        "chow_scan_max_F": scan["max_F"],
        "chow_scan_max_split_year": years[scan["max_split_idx"] - 1],   # last year of the first regime
        "chow_scan_max_p": scan["max_p"],
        "chow_scan_max_p_bonferroni": min(1.0, scan["max_p"] * scan["n_splits"]),
        "shapiro_W": inputs["sh"]["W"],
        "shapiro_p": inputs["sh"]["p"],
        "bp_LM": inputs["bp"]["LM"],
        "bp_p": inputs["bp"]["p"],
        "durbin_watson": inputs["dw"]["DW"],
        "hac_slope_se": hac["se_hac"],
        "hac_se_ratio": hac["ratio"],
        "hac_ci_low": hac["ci_low"],
        "hac_ci_high": hac["ci_high"],
        "hac_slope_se_L1": hac["se_hac_L1"],
        "hac_slope_se_L3": hac["se_hac_L3"],
        "hc3_wald_F": inputs["hc3"]["F"],
        "hc3_wald_p": inputs["hc3"]["p"],
        "resid_var_ratio": chow["resid_var_ratio"],
        "ivw_slope": inputs["ivw"]["slope"],
        "ivw_slope_p": inputs["ivw"]["pvalue"],
        "l1_bias_2007": bias[years == 2007][0],
        "l1_bias_mean_2007_2014": bias[years <= 2014].mean(),
        "l1_bias_mean_2015_2019": bias[years >= 2015].mean(),
        "bias_corrected_slope": inputs["lr_bc"]["slope"],
        "bias_corrected_slope_p": inputs["lr_bc"]["pvalue"],
        "bias_corrected_welch_l1_t": abs(inputs["welch_bc"]["t"]),
        "bias_corrected_welch_l1_p": inputs["welch_bc"]["p"],
    }
    for start, fit in inputs["lr_start"].items():
        values[f"start_{start}_slope"] = fit["slope"]
        values[f"start_{start}_slope_p"] = fit["pvalue"]
    for name in ["welch_f", "welch_m", "welch_l1"]:
        w = inputs[name]
        values[f"{name}_t"] = abs(w["t"])                # the manuscript reports |t|
        values[f"{name}_df"] = w["df"]
        values[f"{name}_p"] = w["p"]
        values[f"{name}_pre_mean"] = w["pre_mean"]
        values[f"{name}_post_mean"] = w["post_mean"]
    for stance in ["believer", "denier", "neutral"]:
        level = inputs["pear"][stance]
        diff = inputs["pear_diff"][stance]
        period = inputs["pear_period"][stance]
        values[f"pearson_{stance}_r"] = level["r"]
        values[f"pearson_{stance}_p"] = level["p"]
        values[f"pearson_diff_{stance}_r"] = diff["r"]
        values[f"pearson_diff_{stance}_p"] = diff["p"]
        values[f"pearson_diff_{stance}_r_excl_transition"] = diff["r_excl_transition"]
        values[f"pearson_diff_{stance}_p_excl_transition"] = diff["p_excl_transition"]
        values[f"pearson_period_{stance}_pre_r"] = period["r_pre"]
        values[f"pearson_period_{stance}_post_r"] = period["r_post"]
        values[f"pearson_period_{stance}_post_p"] = period["p_post"]
    return values


def _rounded_as(value, printed):
    """value as text with the number of digits of printed, e.g. "0.0714" or "3.67e-7"."""
    mantissa = printed.split("e")[0]
    digits = len(mantissa.split(".")[1]) if "." in mantissa else 0   # digits after the point
    if "e" in printed:
        return f"{value:.{digits}e}"
    return f"{value:.{digits}f}"


def run_checks(inputs):
    """Check the computed values against REFS and write the text of the report.

    Parameters
    ----------
    inputs : dict
        Results of the analyses, as collected in main.py.

    Returns
    -------
    pass_n : int
        Number of checks passed.
    total_n : int
        Number of checks.
    report : str
        Text of the verification report.
    """
    values = _computed(inputs)
    lines = [
        "# Verification Report",
        "",
        "Each row compares a computed value, rounded to the number of digits printed in the manuscript, with the printed value.",
        "The values computed from the bootstrap (ivw_*, l1_bias_*, bias_corrected_*) use the seed of config.py; with another seed or another version of NumPy their last printed digit can differ.",
        "",
    ]
    fail_labels = []
    for label, printed in REFS:
        value = float(values[label])
        ok = float(_rounded_as(value, printed)) == float(printed)
        if not ok:
            fail_labels.append(label)
        status = "PASS" if ok else "FAIL"
        lines.append(f"[STATS] {status} {label} = {value:.8g} (manuscript {printed})")

    total_n = len(REFS)
    pass_n = total_n - len(fail_labels)
    lines.extend(["", f"Summary: {pass_n}/{total_n} checks PASS"])
    if fail_labels:
        lines.extend(["", "Not matched: " + ", ".join(fail_labels) + "."])
    return pass_n, total_n, "\n".join(lines) + "\n"
