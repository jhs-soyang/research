"""
Figure 4: heatmap of the difference female ratio - male ratio for each stance and year,
with the value written in each cell. A gold frame encloses the columns of 2014 and 2015.
"""

import numpy as np

from .figures import save_fig, setup_style
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


def make_figure(male_r, female_r):
    """Draw Figure 4 and return the path of the file."""
    setup_style()
    years = male_r.index.to_list()
    stances = ["believer", "denier", "neutral"]
    data = (female_r[stances] - male_r[stances]).T.to_numpy()    # data[stance, year] = female - male
    vmax = float(np.max(np.abs(data)))             # color scale symmetric about 0

    fig, ax = plt.subplots(figsize=(12, 4.8))
    im = ax.imshow(data, aspect="auto", cmap="RdBu_r", vmin=-vmax, vmax=vmax)
    ax.set_title("Female-Male Stance Ratio Difference")
    ax.set_xticks(np.arange(len(years)), labels=years, rotation=45)
    ax.set_yticks(np.arange(len(stances)), labels=[s.title() for s in stances])
    ax.grid(False)

    for i in range(data.shape[0]):
        for j in range(data.shape[1]):
            value = data[i, j]
            color = "white" if abs(value) > vmax * 0.55 else "black"
            # Three decimals, so that small values such as -0.004 are not shown as -0.00.
            label = f"{value:+.3f}".lstrip("+") if value < 0 else f"{value:.3f}"
            ax.text(j, i, label, ha="center", va="center", color=color, fontsize=7.5)

    idx_2014 = years.index(2014)
    # Gold frame around the columns of 2014 and 2015, thick enough to be visible in print.
    ax.add_patch(
        Rectangle(
            (idx_2014 - 0.5, -0.5),
            2,
            len(stances),
            fill=False,
            edgecolor="#daa520",                   # goldenrod
            linewidth=4.5,
        )
    )
    cbar = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    cbar.set_label("Female ratio - Male ratio")
    fig.tight_layout()
    return save_fig(fig, "Figure4")
