# charts.py  (Final Part 2)
# matplotlib diye chart banay. Protita function ekta Figure return kore,
# GUI seta window-e dekhay, ar Export seta PNG file-e save kore.
# Note: matplotlib-er default font Bangla dekhate pare na, tai chart-er lekha English-e.

import numpy as np
from matplotlib.figure import Figure

COLOR = "#0F766E"     # GUI-r sathe mil rekhe teal
RED = "#DC2626"
CHART_NAMES = ("overcharge_distribution", "overcharge_trend", "rating_by_category",
               "most_searched_stops", "demand_gap")


def empty_chart(fig, title):
    """Data na thakle chart-er majhe 'No data' lekha dekhay."""
    ax = fig.add_subplot(111)
    ax.set_title(title)
    ax.text(0.5, 0.5, "No data yet", ha="center", va="center", fontsize=14, color="gray")
    ax.set_xticks([])
    ax.set_yticks([])
    return fig


def overcharge_distribution(analyzer):
    """Histogram: koto taka beshi neya hoyeche, koto bar."""
    fig = Figure(figsize=(7, 4.5), dpi=100)
    values = analyzer.overcharge_list()
    title = "Overcharge distribution (paid - official fare)"
    if len(values) == 0:
        return empty_chart(fig, title)
    stats = analyzer.full_stats(values)
    ax = fig.add_subplot(111)
    ax.hist(values, bins=8, color=COLOR, edgecolor="white")
    ax.axvline(stats["mean"], color=RED, linestyle="--", label=f"Mean = Tk {stats['mean']}")
    ax.axvline(0, color="black", linewidth=1)
    ax.set_title(title)
    ax.set_xlabel("Overcharge (Tk)")
    ax.set_ylabel("Number of trips")
    ax.legend()
    fig.tight_layout()
    return fig


def overcharge_trend(analyzer):
    """Line chart: protidin-er average overcharge + best-fit line."""
    fig = Figure(figsize=(7, 4.5), dpi=100)
    trend = analyzer.overcharge_trend()
    title = "Overcharge trend by date"
    if len(trend) == 0:
        return empty_chart(fig, title)
    dates, avgs = [], []
    for d, avg, n in trend:
        dates.append(d[5:])      # "2026-11-05" -> "11-05"
        avgs.append(avg)
    ax = fig.add_subplot(111)
    ax.plot(dates, avgs, marker="o", color=COLOR, label="Average overcharge")
    slope, label = analyzer.trend_direction()
    if slope is not None:
        # best-fit line (y = m*x + c), analyzer-er trend_direction-er moto
        xs = np.arange(len(avgs))
        m, c = np.polyfit(xs, avgs, 1)
        ax.plot(dates, m * xs + c, linestyle="--", color=RED, label=f"Trend ({slope:+} Tk/day)")
    ax.set_title(title)
    ax.set_xlabel("Date")
    ax.set_ylabel("Average overcharge (Tk)")
    ax.tick_params(axis="x", rotation=45)
    ax.legend()
    fig.tight_layout()
    return fig


def rating_by_category(analyzer):
    """Bar chart: 3 category-r average rating, error bar = std."""
    fig = Figure(figsize=(7, 4.5), dpi=100)
    rs = analyzer.rating_stats()
    title = "Average rating by category (error bar = std)"
    if rs["fare"] is None:
        return empty_chart(fig, title)
    names = ["Fare", "Driver", "Cleanliness"]
    means = [rs["fare"]["mean"], rs["driver"]["mean"], rs["clean"]["mean"]]
    stds = [rs["fare"]["std"], rs["driver"]["std"], rs["clean"]["std"]]
    ax = fig.add_subplot(111)
    bars = ax.bar(names, means, yerr=stds, capsize=6, color=[COLOR, "#2563EB", "#7C3AED"])
    for bar, m in zip(bars, means):
        ax.text(bar.get_x() + bar.get_width() / 2, 0.1, str(m), ha="center",
                color="white", fontweight="bold")
    ax.set_ylim(0, 5.5)
    ax.set_title(title)
    ax.set_ylabel("Rating (1 - 5)")
    fig.tight_layout()
    return fig


def most_searched_stops(analyzer):
    """Horizontal bar: shobcheye beshi search kora 8 ta stop."""
    fig = Figure(figsize=(7, 4.5), dpi=100)
    top = analyzer.top_searched_stops(8)
    title = "Most searched stops (from search history)"
    if len(top) == 0:
        return empty_chart(fig, title)
    names, counts = [], []
    for stop, n in top:
        names.append(stop)
        counts.append(n)
    names.reverse()     # boro-ta upore dekhanor jonno
    counts.reverse()
    ax = fig.add_subplot(111)
    ax.barh(names, counts, color=COLOR)
    ax.set_title(title)
    ax.set_xlabel("Times searched")
    fig.tight_layout()
    return fig


def demand_gap(analyzer):
    """Horizontal bar: je jora manush khoje kintu direct bus nai."""
    fig = Figure(figsize=(7, 4.5), dpi=100)
    gaps = analyzer.demand_gap(8)
    title = "Demand gap: searched but no direct bus"
    if len(gaps) == 0:
        return empty_chart(fig, title)
    names, counts, colors = [], [], []
    for frm, to, n, kind in gaps:
        names.append(frm + " -> " + to)
        counts.append(n)
        if kind == "none":
            colors.append(RED)          # kono bus-i nai
        else:
            colors.append("#F59E0B")    # bus change kore jaoa jay
    names.reverse()
    counts.reverse()
    colors.reverse()
    ax = fig.add_subplot(111)
    ax.barh(names, counts, color=colors)
    ax.set_title(title + "\n(orange = bus change possible, red = no bus at all)", fontsize=10)
    ax.set_xlabel("Times searched")
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return fig


def make_chart(name, analyzer):
    """Chart-er naam diye sathik function call kore."""
    if name == "overcharge_distribution":
        return overcharge_distribution(analyzer)
    elif name == "overcharge_trend":
        return overcharge_trend(analyzer)
    elif name == "rating_by_category":
        return rating_by_category(analyzer)
    elif name == "most_searched_stops":
        return most_searched_stops(analyzer)
    else:
        return demand_gap(analyzer)
