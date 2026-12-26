"""
Statistical analyses of the yearly L1 distance and of the yearly stance ratios (Methods,
Statistical analyses (i)-(vii); Limitations).

The series have n = 13 yearly observations, 2007-2019, and the regressions use the
predictor x = year - 2007. Each function returns a dict of numbers; main.py collects the
results and verify.py compares them with the values printed in the manuscript.
"""

import numpy as np
from scipy import stats as sps


# ---------------------------------------------------------------------------
# Trend of the L1 distance: (i) linear regression, (ii) equivalence test
# ---------------------------------------------------------------------------
def linreg_l1_vs_year(years, l1):
    """Linear regression L1 = b0 + b1 x, x = year - 2007 (i).

    Returns the slope b1 with its standard error, the two-sided p-value of b1 = 0, R^2,
    the 95% confidence interval slope +/- t(0.975, n - 2) * SE (ci_low, ci_high), the
    same interval with the normal quantile (ci_low_normal, ci_high_normal), the fitted
    values and the residuals.
    """
    x = np.asarray(years, dtype=float) - 2007      # x = 0, 1, ..., 12 for 2007-2019
    y = np.asarray(l1, dtype=float)
    res = sps.linregress(x, y)
    n = len(x)
    df = n - 2
    t_crit = sps.t.ppf(0.975, df)                  # 2.201 for df = 11
    z_crit = sps.norm.ppf(0.975)
    ci_low = res.slope - t_crit * res.stderr
    ci_high = res.slope + t_crit * res.stderr
    ci_low_normal = res.slope - z_crit * res.stderr
    ci_high_normal = res.slope + z_crit * res.stderr
    fitted = res.intercept + res.slope * x
    residuals = y - fitted
    return {
        "slope": float(res.slope),
        "intercept": float(res.intercept),
        "r2": float(res.rvalue**2),
        "pvalue": float(res.pvalue),
        "slope_se": float(res.stderr),
        "ci_low": float(ci_low),
        "ci_high": float(ci_high),
        "ci_low_normal": float(ci_low_normal),
        "ci_high_normal": float(ci_high_normal),
        "df": int(df),
        "fitted": fitted,
        "residuals": residuals,
        "n": int(n),
        "x": x,
        "y": y,
    }


def tost_slope(slope, slope_se, df, delta=0.005):
    """Two one-sided t-tests of equivalence of the slope b1 to zero within +/- delta (ii).

    The null hypotheses are b1 <= -delta and b1 >= +delta, with one-sided p-values
    p_lower and p_upper. Equivalence is claimed only if p_max = max(p_lower, p_upper) is
    below the level of the test.
    """
    t_lower = (slope - (-delta)) / slope_se        # tests b1 <= -delta
    t_upper = ((+delta) - slope) / slope_se        # tests b1 >= +delta
    p_lower = 1 - sps.t.cdf(t_lower, df)
    p_upper = 1 - sps.t.cdf(t_upper, df)
    return {
        "t_lower": float(t_lower),
        "t_upper": float(t_upper),
        "p_lower": float(p_lower),
        "p_upper": float(p_upper),
        "p_max": float(max(p_lower, p_upper)),
    }


# ---------------------------------------------------------------------------
# Structural break: (iii) Chow test; Limitations
# ---------------------------------------------------------------------------
def chow_test(x, y, split_idx=8):
    """Chow test of a break after the first split_idx observations (iii).

    The regression line of all observations is compared with two lines fitted separately
    to the observations before and after the split:

        F = ((SSR_pooled - SSR_1 - SSR_2) / k) / ((SSR_1 + SSR_2) / (n - 2k)),   k = 2,

    with (k, n - 2k) degrees of freedom, where SSR is a sum of squared residuals.

    resid_var_ratio is the ratio s_1^2 / s_2^2 of the residual variances
    s_j^2 = SSR_j / (n_j - k) of the two lines, which the F-test assumes to be equal
    (Limitations). It is nan if a regime has only k observations or the second line
    fits exactly.

    Raises
    ------
    ValueError
        If a regime has fewer than k observations or n <= 2k.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(x)
    k = 2                                          # parameters of a regression line
    if split_idx < k or (n - split_idx) < k:
        raise ValueError(
            f"chow_test: each regime needs at least {k} points; got "
            f"split_idx={split_idx}, n={n}."
        )
    if n - 2 * k <= 0:
        raise ValueError(
            f"chow_test: F denominator df = n - 2k = {n - 2 * k} must be > 0."
        )

    def _ssr(xv, yv):
        """Sum of squared residuals of the regression line of yv on xv."""
        slope, intercept, *_ = sps.linregress(xv, yv)
        return float(np.sum((yv - (intercept + slope * xv)) ** 2))

    ssr_p = _ssr(x, y)                             # all observations
    ssr_1 = _ssr(x[:split_idx], y[:split_idx])     # first regime
    ssr_2 = _ssr(x[split_idx:], y[split_idx:])     # second regime
    ssr_u = ssr_1 + ssr_2
    df1, df2 = k, n - 2 * k
    F = ((ssr_p - ssr_u) / k) / (ssr_u / df2)
    p = 1 - sps.f.cdf(F, df1, df2)

    n_1 = split_idx                                # observations in the first regime
    n_2 = n - split_idx                            # observations in the second regime
    if n_1 > k and n_2 > k and ssr_2 > 0:
        resid_var_ratio = (ssr_1 / (n_1 - k)) / (ssr_2 / (n_2 - k))   # s_1^2 / s_2^2
    else:
        resid_var_ratio = float("nan")
    return {
        "F": float(F),
        "p": float(p),
        "k": k,
        "df1": df1,
        "df2": df2,
        "ssr_pooled": float(ssr_p),
        "ssr_unrestricted": float(ssr_u),
        "resid_var_ratio": float(resid_var_ratio),
    }


def chow_scan(x, y):
    """Largest Chow F over all split points (iii).

    The split 2014/2015 used in chow_test was chosen by eye. Here the Chow test is
    repeated at every split that leaves at least two observations in each regime,
    split_idx = 2, ..., n - 2. The largest F, its split_idx, its p-value max_p at that
    split taken alone, and the number n_splits of splits are returned; max_p * n_splits
    is the Bonferroni-corrected p-value of the largest F.
    """
    n = len(x)
    splits = range(2, n - 1)
    max_F = None
    for split_idx in splits:
        res = chow_test(x, y, split_idx=split_idx)
        if max_F is None or res["F"] > max_F:
            max_F = res["F"]
            max_p = res["p"]
            max_split_idx = split_idx
    return {
        "max_F": float(max_F),
        "max_p": float(max_p),
        "max_split_idx": int(max_split_idx),
        "n_splits": len(splits),
    }


def hc3_segmented_wald(x, y, split_idx=8):
    """Wald test of a break after the first split_idx observations with the HC3
    covariance matrix, which does not assume equal error variances (Limitations).

    Model: y_t = a + b x_t + c D_t + d D_t x_t + e_t, where D_t = 0 in the first regime
    and D_t = 1 in the second, so that c and d are the changes of the intercept and of
    the slope. The null hypothesis is c = d = 0. The covariance matrix of the
    least-squares coefficients is estimated by

        V = (X'X)^(-1) [sum_t u_t^2 x_t x_t'] (X'X)^(-1),   u_t = e_t / (1 - h_t),

    where x_t is row t of the design matrix X and h_t its leverage, the t-th diagonal
    entry of X (X'X)^(-1) X'. The Wald statistic W = [c, d] V_cd^(-1) [c, d]', with V_cd
    the block of V for c and d, is reported as F = W / 2 and referred to the F
    distribution with (2, n - 4) degrees of freedom, the degrees of freedom of the Chow
    test; with the HC3 covariance this distribution is an approximation.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(x)

    D = np.zeros(n)                                # D_t = 1 in the second regime
    D[split_idx:] = 1.0
    X = np.column_stack([np.ones(n), x, D, D * x])    # columns 1, x, D, D x

    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ X.T @ y                       # least-squares estimates of (a, b, c, d)
    resid = y - X @ beta                           # e_t

    hat_matrix = X @ XtX_inv @ X.T
    leverage = np.diag(hat_matrix)                 # h_t
    u = resid / (1.0 - leverage)                   # u_t = e_t / (1 - h_t)

    middle = np.zeros((4, 4))                      # sum_t u_t^2 x_t x_t'
    for t in range(n):
        middle = middle + u[t] ** 2 * np.outer(X[t], X[t])
    cov = XtX_inv @ middle @ XtX_inv               # V

    break_coefs = beta[2:4]                        # (c, d)
    break_cov = cov[2:4, 2:4]                      # V_cd
    wald = break_coefs @ np.linalg.inv(break_cov) @ break_coefs
    df1 = 2
    df2 = n - 4
    F = wald / df1
    p = sps.f.sf(F, df1, df2)
    return {"F": float(F), "p": float(p), "df1": df1, "df2": df2}


# ---------------------------------------------------------------------------
# Residual diagnostics of the linear regression (iv)
# ---------------------------------------------------------------------------
def shapiro_residuals(residuals):
    """Shapiro-Wilk test of normality of the residuals (iv)."""
    W, p = sps.shapiro(residuals)
    return {"W": float(W), "p": float(p)}


def breusch_pagan_nR2(x, residuals):
    """Breusch-Pagan test of heteroscedasticity in Koenker's form (iv).

    LM = n R^2, where R^2 is that of the regression of the squared residuals on x; the
    p-value is from the chi-square distribution with 1 degree of freedom.
    """
    x = np.asarray(x, dtype=float)
    aux_y = np.asarray(residuals, dtype=float) ** 2
    res = sps.linregress(x, aux_y)
    n = len(x)
    LM = n * (res.rvalue**2)
    p = 1 - sps.chi2.cdf(LM, df=1)
    return {"LM": float(LM), "p": float(p)}


DW_DL = 1.010    # lower 5% bound of Savin and White (1977) for n = 13 and one regressor
DW_DU = 1.340    # upper 5% bound


def durbin_watson(residuals):
    """Durbin-Watson statistic DW = sum_t (e_t - e_(t-1))^2 / sum_t e_t^2 (iv).

    DW near 2 indicates no first-order autocorrelation of the residuals, DW below 2
    positive and DW above 2 negative autocorrelation. The verdict uses the 5% bounds
    dL = DW_DL and dU = DW_DU of Savin and White (1977) for n = 13 observations and one
    regressor: positive autocorrelation below dL, inconclusive between dL and dU, none
    between dU and 4 - dU = 2.660, inconclusive up to 4 - dL = 2.990, negative above.
    The bounds hold for n = 13 only.
    """
    r = np.asarray(residuals, dtype=float)
    if r.size < 2:
        return {"DW": float("nan"), "verdict": "n_too_small"}
    denom = float(np.sum(r ** 2))
    if denom == 0:
        return {"DW": float("nan"), "verdict": "zero_residual_variance"}
    DW = float(np.sum(np.diff(r) ** 2) / denom)
    if DW < DW_DL:
        verdict = "positive autocorrelation"
    elif DW < DW_DU:
        verdict = "inconclusive (likely positive)"
    elif DW <= 4 - DW_DU:
        verdict = "no detectable autocorrelation"
    elif DW <= 4 - DW_DL:
        verdict = "inconclusive (likely negative)"
    else:
        verdict = "negative autocorrelation"
    return {"DW": DW, "verdict": verdict}


def newey_west_slope_se(x, residuals, max_lag=2):
    """Newey-West HAC standard error of the slope with the Bartlett kernel (iv).

    With psi_t = (x_t - x_bar) e_t and Sxx = sum_t (x_t - x_bar)^2,

        Var(b1) = (n / (n - 2)) S / Sxx^2,
        S = sum_t psi_t^2 + 2 sum_{l=1}^{L} w_l sum_t psi_t psi_(t-l),   w_l = 1 - l / (L + 1),

    where L = max_lag is the bandwidth and n / (n - 2) the small-sample factor. se_naive
    is the usual standard error sqrt(sigma^2 / Sxx), and ratio = se_hac / se_naive. The
    95% confidence interval of the slope with se_hac is added in main.py.

    Raises
    ------
    ValueError
        If x and residuals differ in length, n < max_lag + 3, or x is constant.
    """
    x = np.asarray(x, dtype=float)
    e = np.asarray(residuals, dtype=float)
    n = x.size
    if n != e.size or n < max_lag + 3:
        raise ValueError(
            f"newey_west_slope_se: incompatible sizes or insufficient n "
            f"(n={n}, max_lag={max_lag})."
        )

    x_centered = x - x.mean()
    Sxx = float(np.sum(x_centered ** 2))
    if Sxx == 0:
        raise ValueError("newey_west_slope_se: zero variance in x")

    sigma2 = float(np.sum(e ** 2) / (n - 2))       # residual variance
    se_naive = (sigma2 / Sxx) ** 0.5

    psi = x_centered * e                           # psi_t
    S = float(np.sum(psi ** 2))
    for lag in range(1, max_lag + 1):
        w = 1.0 - lag / (max_lag + 1)              # Bartlett weight w_l
        S += 2.0 * w * float(np.sum(psi[lag:] * psi[:-lag]))
    var_hac = S / (Sxx ** 2)
    var_hac *= n / (n - 2)                         # small-sample factor
    se_hac = float(max(var_hac, 0.0)) ** 0.5

    return {
        "se_naive": float(se_naive),
        "se_hac": float(se_hac),
        "ratio": float(se_hac / se_naive) if se_naive > 0 else float("nan"),
        "max_lag": int(max_lag),
    }


# ---------------------------------------------------------------------------
# Comparison of the windows 2007-2014 and 2015-2019 (vi)
# ---------------------------------------------------------------------------
def welch_t_period(years, ratios, pre_window=(2007, 2014), post_window=(2015, 2019)):
    """Welch t-test of a yearly series between the two windows (vi); used for the
    believer ratio of each gender.

    t = (mean_pre - mean_post) / SE is returned with its sign. The manuscript reports
    |t|, since the two-sided p-value does not depend on the sign. df is the
    Welch-Satterthwaite number of degrees of freedom

        df = (s1 / n1 + s2 / n2)^2 / ((s1 / n1)^2 / (n1 - 1) + (s2 / n2)^2 / (n2 - 1)),

    where s1, s2 are the sample variances and n1, n2 the numbers of years of the windows.
    """
    years = np.asarray(years)
    ratios = np.asarray(ratios, dtype=float)
    pre_mask = (years >= pre_window[0]) & (years <= pre_window[1])
    post_mask = (years >= post_window[0]) & (years <= post_window[1])
    pre_arr = ratios[pre_mask]
    post_arr = ratios[post_mask]
    if pre_arr.size < 2 or post_arr.size < 2:
        raise ValueError(
            f"welch_t_period: each window must have ≥2 observations "
            f"(pre n={pre_arr.size}, post n={post_arr.size})."
        )
    if pre_arr.var(ddof=1) == 0 and post_arr.var(ddof=1) == 0:
        raise ValueError("welch_t_period: zero variance in both windows; t undefined.")
    t, p = sps.ttest_ind(pre_arr, post_arr, equal_var=False)
    s1 = pre_arr.var(ddof=1)
    n1 = int(pre_mask.sum())
    s2 = post_arr.var(ddof=1)
    n2 = int(post_mask.sum())
    df = (s1 / n1 + s2 / n2) ** 2 / (
        (s1 / n1) ** 2 / (n1 - 1) + (s2 / n2) ** 2 / (n2 - 1)
    )
    return {
        "t": float(t),
        "p": float(p),
        "df": float(df),
        "pre_mean": float(pre_arr.mean()),
        "post_mean": float(post_arr.mean()),
        "pre_n": n1,
        "post_n": n2,
    }


def welch_t_l1_pre_post(years, l1, pre_window=(2007, 2014), post_window=(2015, 2019)):
    """Welch t-test of the yearly L1 distance between the two windows (vi).

    t, p and df are as in welch_t_period. drop_fraction = (mean_pre - mean_post) / mean_pre
    is the relative decrease of the mean L1 from the first window to the second.
    """
    years = np.asarray(years)
    l1 = np.asarray(l1, dtype=float)
    pre_mask = (years >= pre_window[0]) & (years <= pre_window[1])
    post_mask = (years >= post_window[0]) & (years <= post_window[1])
    pre = l1[pre_mask]
    post = l1[post_mask]
    if pre.size < 2 or post.size < 2:
        raise ValueError(
            f"welch_t_l1_pre_post: each window must have ≥2 observations "
            f"(pre n={pre.size}, post n={post.size})."
        )
    if pre.var(ddof=1) == 0 and post.var(ddof=1) == 0:
        raise ValueError("welch_t_l1_pre_post: zero variance in both windows; t undefined.")
    t, p = sps.ttest_ind(pre, post, equal_var=False)
    s1 = pre.var(ddof=1)
    n1 = int(pre_mask.sum())
    s2 = post.var(ddof=1)
    n2 = int(post_mask.sum())
    df_w = (s1 / n1 + s2 / n2) ** 2 / (
        (s1 / n1) ** 2 / (n1 - 1) + (s2 / n2) ** 2 / (n2 - 1)
    )
    return {
        "t": float(t),
        "p": float(p),
        "df": float(df_w),
        "pre_mean": float(pre.mean()),
        "post_mean": float(post.mean()),
        "drop_fraction": float((pre.mean() - post.mean()) / pre.mean()) if pre.mean() else float("nan"),
        "pre_n": n1,
        "post_n": n2,
    }


# ---------------------------------------------------------------------------
# Correlation between the male and the female stance ratios (Results; (vii))
# ---------------------------------------------------------------------------
def cross_gender_pearson(male_r, female_r):
    """Pearson correlation between the male and the female yearly ratios, for each stance.

    A shift common to both genders, such as the rise of the believer ratio from 2014 to
    2015, can raise these correlations even if the year-to-year changes are unrelated; see
    cross_gender_diff_pearson and cross_gender_period_pearson.
    """
    out = {}
    for stance in ["believer", "denier", "neutral"]:
        r, p = sps.pearsonr(male_r[stance].values, female_r[stance].values)
        out[stance] = {"r": float(r), "p": float(p)}
    return out


def cross_gender_diff_pearson(male_r, female_r, exclude_transition_year=None):
    """Pearson correlation between the male and the female year-to-year changes of the
    ratios, for each stance (vii).

    n = 13 years give 12 pairs of changes. The change from 2014 to 2015 remains among
    them as one large pair, so with exclude_transition_year = 2014 the correlation
    without that pair (n = 11) is also returned, as r_excl_transition and
    p_excl_transition.

    Raises
    ------
    ValueError
        If the two tables do not have the same years, the years are not consecutive, or
        exclude_transition_year is not a year that is followed by another year.
    """
    if not (male_r.index == female_r.index).all():
        raise ValueError("cross_gender_diff_pearson: male/female index mismatch.")
    years = np.asarray(male_r.index)
    if not np.all(np.diff(years) == 1):
        raise ValueError(
            f"cross_gender_diff_pearson: years are not strictly consecutive integers: {years.tolist()}"
        )
    out = {}
    for stance in ["believer", "denier", "neutral"]:
        m_diff = np.diff(male_r[stance].values)    # m_diff[i] = change from years[i] to years[i + 1]
        f_diff = np.diff(female_r[stance].values)
        r, p = sps.pearsonr(m_diff, f_diff)
        result = {"r": float(r), "p": float(p), "n": int(len(m_diff))}
        if exclude_transition_year is not None:
            if exclude_transition_year not in set(years.tolist()):
                raise ValueError(
                    f"cross_gender_diff_pearson: exclude_transition_year={exclude_transition_year} not in index {years.tolist()}."
                )
            if exclude_transition_year == int(years[-1]):
                raise ValueError(
                    f"cross_gender_diff_pearson: exclude_transition_year={exclude_transition_year} is the last year in the index; "
                    f"there is no Δ pair starting at the last year to exclude."
                )
            drop_idx = int(np.where(years == exclude_transition_year)[0][0])
            mask = np.ones(len(m_diff), dtype=bool)
            mask[drop_idx] = False                 # the pair that starts at the excluded year
            r_excl, p_excl = sps.pearsonr(m_diff[mask], f_diff[mask])
            result["r_excl_transition"] = float(r_excl)
            result["p_excl_transition"] = float(p_excl)
            result["n_excl_transition"] = int(mask.sum())
            result["transition_year"] = int(exclude_transition_year)
        out[stance] = result
    return out


def cross_gender_period_pearson(male_r, female_r, pre_window=(2007, 2014), post_window=(2015, 2019)):
    """Pearson correlation between the male and the female yearly ratios within each
    window, for each stance (vii): 2007-2014 (n = 8) and 2015-2019 (n = 5).

    Raises
    ------
    ValueError
        If the two tables do not have the same years, a window has fewer than two
        years, or a series is constant within a window.
    """
    if not (male_r.index == female_r.index).all():
        raise ValueError("cross_gender_period_pearson: male/female index mismatch.")
    out = {}
    male_idx = np.asarray(male_r.index)
    pre_mask = (male_idx >= pre_window[0]) & (male_idx <= pre_window[1])
    post_mask = (male_idx >= post_window[0]) & (male_idx <= post_window[1])
    n_pre = int(pre_mask.sum())
    n_post = int(post_mask.sum())
    if n_pre < 2 or n_post < 2:
        raise ValueError(
            f"cross_gender_period_pearson: both windows need ≥ 2 observations "
            f"(pre n={n_pre}, post n={n_post})."
        )
    for stance in ["believer", "denier", "neutral"]:
        m_pre = male_r[stance].values[pre_mask]
        f_pre = female_r[stance].values[pre_mask]
        m_post = male_r[stance].values[post_mask]
        f_post = female_r[stance].values[post_mask]
        # The correlation is not defined for a constant series.
        for label, arr in [("male pre", m_pre), ("female pre", f_pre), ("male post", m_post), ("female post", f_post)]:
            if np.all(arr == arr[0]):
                raise ValueError(
                    f"cross_gender_period_pearson: {label} {stance} ratios are constant; Pearson r undefined."
                )
        r_pre, p_pre = sps.pearsonr(m_pre, f_pre)
        r_post, p_post = sps.pearsonr(m_post, f_post)
        out[stance] = {
            "r_pre": float(r_pre), "p_pre": float(p_pre), "n_pre": n_pre,
            "r_post": float(r_post), "p_post": float(p_post), "n_post": n_post,
        }
    return out


# ---------------------------------------------------------------------------
# Weighted regression (Limitations)
# ---------------------------------------------------------------------------
def weighted_slope(x, y, weights):
    """Weighted least-squares regression of y on x with weights w_t (Limitations).

    With the weighted means x_bar = sum_t w_t x_t / sum_t w_t and y_bar likewise,

        slope = Sxy / Sxx,   Sxx = sum_t w_t (x_t - x_bar)^2,   Sxy = sum_t w_t (x_t - x_bar)(y_t - y_bar),
        SE(slope) = sqrt(sigma^2 / Sxx),   sigma^2 = sum_t w_t e_t^2 / (n - 2),

    where e_t are the residuals. The p-value is two-sided, from the t distribution with
    n - 2 degrees of freedom. Multiplying all weights by a constant changes none of
    these. In main.py, w_t = 1 / (width of the bootstrap interval of year t)^2, so that
    the years with few tweets count less.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    w = np.asarray(weights, dtype=float)
    n = len(x)

    x_bar = np.sum(w * x) / np.sum(w)
    y_bar = np.sum(w * y) / np.sum(w)
    Sxx = np.sum(w * (x - x_bar) ** 2)
    Sxy = np.sum(w * (x - x_bar) * (y - y_bar))

    slope = Sxy / Sxx
    intercept = y_bar - slope * x_bar
    resid = y - (intercept + slope * x)            # e_t

    df = n - 2
    sigma2 = np.sum(w * resid**2) / df
    slope_se = (sigma2 / Sxx) ** 0.5
    t_stat = slope / slope_se
    pvalue = 2 * sps.t.sf(abs(t_stat), df)
    return {"slope": float(slope), "slope_se": float(slope_se), "pvalue": float(pvalue)}
