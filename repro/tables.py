"""
Tables 1 and 2 of the manuscript, written to outputs/tables as CSV and Markdown.
"""

import pandas as pd

from .stats_tests import DW_DL, DW_DU


COUNT_COLS = ["Believer_Freq", "Denier_Freq", "Neutral_Freq"]
STANCE_NAMES = ["Believer", "Denier", "Neutral"]


def build_table1(df) -> pd.DataFrame:
    """Table 1: number and proportion of tweets of each stance, 2007-2019, for the male-
    attributed, the female-attributed and all tweets."""
    rows = []
    for gender in ["Male", "Female"]:
        g = df[df["Gender"] == gender]
        counts = g[COUNT_COLS].sum()
        total = int(counts.sum())
        row = {"Gender": gender}
        for stance, col in zip(STANCE_NAMES, COUNT_COLS):
            count = int(counts[col])
            row[f"{stance}_Count"] = count
            row[f"{stance}_Proportion"] = count / total if total else 0.0
        row["Total"] = total
        rows.append(row)

    counts = df[COUNT_COLS].sum()
    total = int(counts.sum())
    row = {"Gender": "Total"}
    for stance, col in zip(STANCE_NAMES, COUNT_COLS):
        count = int(counts[col])
        row[f"{stance}_Count"] = count
        row[f"{stance}_Proportion"] = count / total if total else 0.0
    row["Total"] = total
    rows.append(row)

    return pd.DataFrame(rows)


def build_table2(stats_dict) -> pd.DataFrame:
    """Table 2: statistical summary of the yearly L1 distance.

    The column Value is computed by the pipeline. The column Interpretation is the
    wording of Table 2 of the manuscript for the deposited data; it is not recomputed if
    the data change.

    Parameters
    ----------
    stats_dict : dict
        Results of stats_tests with the keys lr, tost, chow, sh, bp, dw, welch_l1 and hac.
    """
    lr = stats_dict["lr"]
    tost = stats_dict["tost"]
    chow = stats_dict["chow"]
    sh = stats_dict["sh"]
    bp = stats_dict["bp"]
    dw = stats_dict["dw"]
    welch_l1 = stats_dict["welch_l1"]
    hac = stats_dict["hac"]
    rows = [
        {
            "Statistical Measure": "Slope (per year)",
            "Value": f"{lr['slope']:.5f}",
            "Interpretation": "Negligible drift; near zero",
        },
        {
            "Statistical Measure": "Slope 95% CI (per year)",
            "Value": f"[{lr['ci_low']:.4f}, {lr['ci_high']:.4f}]",
            "Interpretation": "Centered near zero; bounds any drift to within about 0.0065 L₁ units per year (≈0.078 cumulative over the 12 year-steps, comparable to the mean L₁ of 0.0714)",
        },
        {
            "Statistical Measure": "P-value (slope ≠ 0)",
            "Value": f"{lr['pvalue']:.3f}",
            "Interpretation": "Not statistically significant",
        },
        {
            "Statistical Measure": "R²",
            "Value": f"{lr['r2']:.4f}",
            "Interpretation": "Year explains <1% of L₁ variance",
        },
        {
            "Statistical Measure": "TOST p (Δ = 0.005/yr)",
            "Value": f"{tost['p_max']:.3f}",
            "Interpretation": "Cannot formally claim equivalence at α = 0.05 (p_max < α required)",
        },
        {
            "Statistical Measure": "Chow F (split 2014/2015)",
            "Value": f"F({chow['df1']}, {chow['df2']}) = {chow['F']:.2f} (p = {chow['p']:.3f})",
            "Interpretation": "Nominal corroboration of the believer-series shift at 2014-2015; not the strongest break in the L₁ series (non-significant after Bonferroni for nine primary substantive tests)",
        },
        {
            "Statistical Measure": "Shapiro–Wilk (residuals)",
            "Value": f"W = {sh['W']:.3f} (p = {sh['p']:.3f})",
            "Interpretation": "No normality violation detected; low power at n = 13",
        },
        {
            "Statistical Measure": "Breusch–Pagan",
            "Value": f"LM = {bp['LM']:.2f} (p = {bp['p']:.3f})",
            "Interpretation": "No evidence of heteroscedasticity",
        },
        {
            # "|t|" is written as in the manuscript; to_csv_md replaces it by "abs(t)" in
            # the Markdown file, where "|" separates the columns.
            "Statistical Measure": "Welch's t on L1 (2007–2014 vs 2015–2019)",
            "Value": f"|t| = {abs(welch_l1['t']):.2f} (df = {welch_l1['df']:.2f}; p = {welch_l1['p']:.3f})",
            "Interpretation": "Borderline drop in L1 between regimes; pre 0.0828, post 0.0531; consistent with step-convergence at 2014–2015",
        },
        {
            "Statistical Measure": "Durbin–Watson (residual autocorrelation)",
            "Value": f"DW = {dw['DW']:.3f}",
            "Interpretation": f"Inconclusive at α = 0.05 (dL = {DW_DL:.3f}, dU = {DW_DU:.3f}); leans toward positive autocorrelation",
        },
        {
            "Statistical Measure": f"Newey-West HAC slope SE (Bartlett, L = {hac['max_lag']})",
            "Value": f"SE_HAC = {hac['se_hac']:.5f} (ratio to naive {hac['ratio']:.3f}); HAC 95% CI [{hac['ci_low']:.4f}, {hac['ci_high']:.4f}]",
            "Interpretation": "Slope conclusion (indistinguishable from zero) unchanged under HAC; robust across bandwidths L = 1∼3",
        },
    ]
    return pd.DataFrame(rows)


def to_csv_md(df, csv_path, md_path):
    """Write df to csv_path and, as a Markdown table, to md_path."""
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(csv_path, index=False)
    md_df = df.replace(r"\|t\|", "abs(t)", regex=True)    # "|" separates the columns in Markdown
    md_path.write_text(md_df.to_markdown(index=False), encoding="utf-8")
