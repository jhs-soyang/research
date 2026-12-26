"""
Multinomial bootstrap of the annual L1 distance (Methods, Statistical analyses (v);
Limitations).

For each year, the stance counts of each gender are resampled from the multinomial
distribution with the observed number of tweets and the observed stance proportions, and
L1 is recomputed from each resample. The 2.5% and 97.5% quantiles of the resampled L1
are the ends of the 95% interval drawn in Figure 1. The mean of the resampled L1 minus
the observed L1 estimates the bias of the observed L1.
"""

import numpy as np
import pandas as pd

from .l1_metric import compute_l1_from_counts


def bootstrap_l1_ci(counts_df, B=1000, seed=20260502, alpha=0.05):
    """Bootstrap interval and bootstrap mean of the annual L1 distance.

    Parameters
    ----------
    counts_df : DataFrame
        Stance counts by year and gender, as returned by io_data.load_yearly_stance.
    B : int, optional
        Number of resamples per year.
    seed : int, optional
        Seed of numpy.random.default_rng. One generator is used for all years, in
        increasing order of the year.
    alpha : float, optional
        The interval has level 1 - alpha.

    Returns
    -------
    DataFrame
        One row per year with the columns Year, L1_lo and L1_hi (the alpha / 2 and
        1 - alpha / 2 quantiles of the resampled L1) and L1_boot_mean (the mean of the
        resampled L1).

    Raises
    ------
    ValueError
        If a year lacks the counts of a gender or a gender has no tweets in a year.
    """
    rng = np.random.default_rng(seed)
    rows = []
    by_year = counts_df.groupby("Year", sort=True)
    for year, g in by_year:
        male = (
            g[g.Gender == "Male"][["Believer_Freq", "Denier_Freq", "Neutral_Freq"]]
            .values.flatten()
            .astype(int)
        )
        fem = (
            g[g.Gender == "Female"][["Believer_Freq", "Denier_Freq", "Neutral_Freq"]]
            .values.flatten()
            .astype(int)
        )
        if len(male) != 3 or len(fem) != 3:
            raise ValueError(f"Expected one Male and one Female count row for {year}")
        Nm = int(male.sum())                       # number of male-attributed tweets
        Nf = int(fem.sum())                        # number of female-attributed tweets
        if Nm == 0 or Nf == 0:
            raise ValueError(
                f"{year}: empty gender bucket (Male={Nm}, Female={Nf}); "
                "cannot bootstrap an L1 distance."
            )
        pm = male / Nm                             # observed stance proportions
        pf = fem / Nf
        l1s = np.empty(B)                          # resampled L1
        for b in range(B):
            mb = rng.multinomial(Nm, pm)           # resampled stance counts
            fb = rng.multinomial(Nf, pf)
            l1s[b] = compute_l1_from_counts(mb, fb)
        lo = float(np.quantile(l1s, alpha / 2))
        hi = float(np.quantile(l1s, 1 - alpha / 2))
        rows.append(
            {"Year": int(year), "L1_lo": lo, "L1_hi": hi, "L1_boot_mean": float(l1s.mean())}
        )
    return pd.DataFrame(rows).sort_values("Year").reset_index(drop=True)
