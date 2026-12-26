"""
Paths, analysis settings and colors shared by the reproduction pipeline of "Temporal
Stability of Gender Differences in Climate Change Discourse on Twitter (2007-2019)".

The paths are resolved from the location of this file, so the pipeline runs from any
directory. To read the per-year aggregates from another directory, set the environment
variable CCTD_DATA_DIR.
"""

import os
from pathlib import Path

# Directories
ROOT = Path(__file__).resolve().parent                             # repository root
DATA_DIR = Path(os.environ.get("CCTD_DATA_DIR", ROOT / "data"))    # per-year aggregates {year}_GenderStance.csv
OUT_DIR = ROOT / "outputs"
FIG_DIR = OUT_DIR / "figures"          # Figures 1-5
TABLE_DIR = OUT_DIR / "tables"         # Tables 1 and 2
INTER_DIR = OUT_DIR / "intermediate"   # stance ratios, annual L1 and bootstrap intervals

# Analysis settings; (i)-(vii) are the items of Methods, Statistical analyses
SEED = 20260502                    # seed of the bootstrap (v)
TOST_DELTA = 0.005                 # equivalence margin of the slope, per year (ii)
CHOW_SPLIT_INDEX = 8               # number of years in the first regime: 2007-2014 | 2015-2019 (iii)
PRE_WINDOW = (2007, 2014)          # first window of the Welch t-tests (vi)
POST_WINDOW = (2015, 2019)         # second window of the Welch t-tests (vi)
START_YEARS = (2008, 2009, 2010, 2011)   # later start years of the regression (Limitations)
B_BOOTSTRAP = 1000                 # resamples for the 95% intervals of the annual L1 (v)
B_BIAS = 100_000                   # resamples for the regression weights and the bias of the annual L1 (Limitations)
# The bias is small compared with the spread of the resampled L1 in the years with few
# tweets: 1,000 resamples leave its third decimal place uncertain, and 100,000 resamples
# make its Monte Carlo error ten times smaller. The regression weights are 1 / width^2 of
# the interval; with 1,000 resamples the weighted slope changes with the random draw.
# Both runs start from SEED.

# Colors of the figures
COLORS = {
    "purple": "#6c5ce7",
    "pink": "#fd79a8",
    "teal": "#00cec9",
    "red": "#d63031",
}
