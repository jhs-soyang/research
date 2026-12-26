"""
L1 distance between the male and the female stance proportions (Methods, L1 distance
metric).

For year t, let M_t = (m_b, m_d, m_n) and F_t = (f_b, f_d, f_n) be the proportions of
believer (b), denier (d) and neutral (n) tweets among the male- and the female-attributed
tweets. Then

    L1(t) = |m_b - f_b| + |m_d - f_d| + |m_n - f_n|,

which lies between 0 (identical distributions) and 2 (disjoint distributions).
"""

import numpy as np
import pandas as pd


STANCE_COLS = ["believer", "denier", "neutral"]


def compute_annual_l1(male_r, female_r) -> pd.DataFrame:
    """Annual L1 distance from the tables of stance proportions; columns Year and L1."""
    common = sorted(set(male_r.index) & set(female_r.index))
    male_arr = male_r.loc[common, STANCE_COLS].to_numpy(dtype=float)
    female_arr = female_r.loc[common, STANCE_COLS].to_numpy(dtype=float)
    # The proportions of each year add up to 1 (tolerance 5e-4).
    for arr, label in [(male_arr, "male"), (female_arr, "female")]:
        sums = arr.sum(axis=1)
        if not np.allclose(sums, 1.0, atol=5e-4):
            raise ValueError(
                f"{label} stance ratios do not sum to 1 within tol 5e-4: {sums}"
            )
    diff = male_arr - female_arr                   # diff[t] = M_t - F_t
    l1 = np.abs(diff).sum(axis=1)                  # L1(t)
    return pd.DataFrame({"Year": common, "L1": l1})


def compute_l1_from_counts(m_counts, f_counts) -> float:
    """L1 distance of one year from the stance counts of the two genders.

    Used by the bootstrap, which resamples the counts. Raises ValueError if a gender
    has no tweets, since its proportions are then undefined.
    """
    male = np.asarray(m_counts, dtype=float)
    female = np.asarray(f_counts, dtype=float)
    male_total = male.sum()
    female_total = female.sum()
    if male_total == 0 or female_total == 0:
        raise ValueError(
            f"compute_l1_from_counts: empty count bucket detected "
            f"(male_total={int(male_total)}, female_total={int(female_total)}). "
            f"Refusing to substitute uniform 1/3 distributions."
        )
    male_r = male / male_total                     # proportions = counts / total
    female_r = female / female_total
    return float(np.abs(male_r - female_r).sum())
