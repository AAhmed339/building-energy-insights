"""Static 4-panel dashboard image (PNG) for reports and social posts."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

NAVY, GOLD, TEAL, INK, MUTED = "#172638", "#C39A50", "#397E84", "#263445", "#718093"
BG, GRID = "#F7F8FA", "#E3E8EE"


def _title(ax, text):
    ax.set_title(text, loc="left", fontsize=12, weight="bold", color=NAVY, pad=12)


def draw_dashboard(d, metrics, path: Path) -> Path:
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                         "axes.edgecolor": GRID, "axes.labelcolor": INK,
                         "xtick.color": MUTED, "ytick.color": MUTED,
                         "figure.facecolor": BG, "axes.facecolor": "white"})
    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    fig.text(.055, .958, "BUILDING ENERGY  /  INSIGHTS", fontsize=21, weight="bold", color=NAVY)
    fig.text(.055, .926, "Jul - Sep 2026  |  Four simulated facilities  |  Synthetic dataset",
             fontsize=10, color=MUTED)
    kpis = [
        ("TOTAL ENERGY", f"{metrics['total_kwh']:,.0f} kWh"),
        ("EST. COST*", f"SAR {metrics['estimated_cost_sar']:,.0f}"),
        ("OFF-HOURS SHARE", f"{metrics['offhours_pct']:.1f}%"),
        ("HIGH-LOAD FLAGS", f"{metrics['detected_count']:,}"),
    ]
    for i, (label, value) in enumerate(kpis):
        x = .055 + i * .232
        fig.text(x, .866, label, color=MUTED, fontsize=9, weight="bold")
        fig.text(x, .819, value, color=NAVY, fontsize=22, weight="bold")

    gs = fig.add_gridspec(2, 2, left=.055, right=.96, top=.75, bottom=.095, hspace=.36, wspace=.22)
    axes = [fig.add_subplot(gs[i, j]) for i in range(2) for j in range(2)]
    for ax in axes:
        for s in ax.spines.values():
            s.set_visible(False)
        ax.grid(axis="y", color=GRID, linewidth=.8)
        ax.set_axisbelow(True)

    monthly = d.pivot_table(index="month", columns="site", values="energy_kwh", aggfunc="sum").fillna(0)
    monthly.plot(kind="bar", stacked=True, ax=axes[0], color=[NAVY, TEAL, GOLD, "#9CAEB7"],
                 width=.55, legend=False)
    _title(axes[0], "Monthly consumption by facility")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("kWh")
    axes[0].tick_params(axis="x", rotation=0)
    axes[0].yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x/1000:,.0f}k"))
    axes[0].legend(title="", loc="upper left", fontsize=8, ncol=2, frameon=False)

    hourly = d.groupby(["hour", "is_weekend"])["energy_kwh"].mean().unstack()
    axes[1].plot(hourly.index, hourly[False], color=NAVY, lw=2.6, label="Sun-Thu")
    axes[1].plot(hourly.index, hourly[True], color=GOLD, lw=2.6, label="Fri-Sat")
    _title(axes[1], "Average hourly usage")
    axes[1].set_xlabel("Hour of day")
    axes[1].set_ylabel("kWh per site-hour")
    axes[1].set_xticks([0, 4, 8, 12, 16, 20, 23])
    axes[1].legend(frameon=False, fontsize=9)

    total = d.groupby("site")["energy_kwh"].sum()
    off = (100 * d.loc[~d["is_operating_hour"]].groupby("site")["energy_kwh"].sum() / total).sort_values()
    axes[2].barh(off.index, off.values, color=[TEAL, "#8EA8B1", GOLD, NAVY])
    _title(axes[2], "Energy outside configured operating hours")
    axes[2].set_xlabel("Share of total consumption (%)")
    axes[2].set_xlim(0, 100)
    for y, val in enumerate(off.values):
        axes[2].text(val + 1, y, f"{val:.1f}%", va="center", color=INK, fontsize=9)

    daily = d.groupby("day")["energy_kwh"].sum()
    axes[3].plot(daily.index, daily.values, color=TEAL, linewidth=1.7)
    flagged_days = daily.index.intersection(d.loc[d["anomaly_detected"], "day"].unique())
    axes[3].scatter(flagged_days, daily.loc[flagged_days], s=22, color=GOLD, zorder=4,
                    label="Day with high-load flag")
    _title(axes[3], "Daily consumption and high-load flags")
    axes[3].set_xlabel("")
    axes[3].set_ylabel("kWh / day")
    axes[3].legend(frameon=False, fontsize=8, loc="upper right")

    fig.text(.055, .037, "* Cost assumes SAR 0.25/kWh for demonstration only; not an official tariff. "
             "All readings are simulated.", color=MUTED, fontsize=9)
    fig.savefig(path, dpi=155, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    return path
