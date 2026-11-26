import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from phase6_chart_style import BLUE, GREEN, GREY, INK, MUTED, ORANGE, RED, add_source_note, apply_style, save_figure, signed

ROOT = Path(__file__).resolve().parents[2]
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"

SOURCE_NOTE = (
    "Source: approved Phase 5 tables from NHS England monthly A&E Sitrep, Provider Level Data, Mar 2025-Aug 2026. "
    "Official indicator label: 'Percentage in 4 hours or less'; exact four-hour boundary unresolved. "
    "Zero-denominator provider percentages are excluded where shown."
)


def load_inputs():
    frames = {}
    for name in (
        "phase5_summary.json",
        "phase5_monthly_trends.csv",
        "phase5_monthly_changes.csv",
        "phase5_matched_months.csv",
        "phase5_composition_decomposition.csv",
        "phase5_provider_distribution.csv",
        "phase5_relationships.csv",
    ):
        path = TABLES / name
        if name.endswith(".json"):
            frames[name] = json.loads(path.read_text(encoding="utf-8"))
        else:
            frames[name] = pd.read_csv(path)
    summary = frames["phase5_summary.json"]
    monthly = frames["phase5_monthly_trends.csv"]
    assert len(monthly) == 18
    assert abs(monthly["pct_in_4h_all_pct"].iloc[0] - summary["performance_start_pct"]) < 1e-9
    assert abs(monthly["pct_in_4h_all_pct"].iloc[-1] - summary["performance_end_pct"]) < 1e-9
    return frames


def add_record(records, chart, panel, series, x, y, source_table, source_field, label="", ci_low="", ci_high=""):
    records.append({
        "chart_id": chart,
        "panel": panel,
        "series": series,
        "x": x,
        "y": y,
        "ci95_low": ci_low,
        "ci95_high": ci_high,
        "label": label,
        "source_table": source_table,
        "source_field": source_field,
    })


def build_headline_table(frames):
    summary = frames["phase5_summary.json"]
    monthly = frames["phase5_monthly_trends.csv"]
    peak_to_end = summary["performance_peak_pct"] - summary["performance_end_pct"]
    rows = [
        ("core_period", "2025-03 to 2026-08", "", "phase5_summary.json", "18 monthly observations"),
        ("performance_start", summary["performance_start_pct"], "percent", "phase5_summary.json", "2025-03 official all-type"),
        ("performance_end", summary["performance_end_pct"], "percent", "phase5_summary.json", "2026-08 official all-type"),
        ("performance_net_change", summary["performance_overall_change_pp"], "percentage points", "phase5_summary.json", "end minus start"),
        ("performance_low", summary["performance_low_pct"], "percent", "phase5_summary.json", summary["performance_low_period"]),
        ("performance_peak", summary["performance_peak_pct"], "percent", "phase5_summary.json", summary["performance_peak_period"]),
        ("peak_to_end_change", -peak_to_end, "percentage points", "phase5_monthly_trends.csv", "2026-03 peak to 2026-08 end"),
        ("attendance_start", summary["attendance_start"], "attendances", "phase5_summary.json", "2025-03"),
        ("attendance_end", summary["attendance_end"], "attendances", "phase5_summary.json", "2026-08"),
        ("attendance_net_change", summary["attendance_overall_change_pct"], "percent", "phase5_summary.json", "end versus start"),
        ("matched_month_mean_performance_change", summary["matched_month_mean_performance_change_pp"], "percentage points", "phase5_summary.json", "six matched 2025-2026 pairs"),
        ("balanced_provider_panel", summary["balanced_provider_panel"], "providers", "phase5_summary.json", "present in all 18 months"),
        ("raw_or_prepared_files_modified", summary["raw_or_prepared_files_modified"], "count", "phase5_summary.json", "Phase 5 self-check; independently confirmed in final review"),
        ("financial_incentive_variables_available", summary["financial_incentive_variables_available"], "count", "phase5_summary.json", "no incentive or policy variables in prepared tables"),
    ]
    frame = pd.DataFrame(rows, columns=["metric", "value", "unit", "source", "note"])
    frame.to_csv(TABLES / "phase6_headline_metrics.csv", index=False)
    return frame


def build_chart_values(frames):
    records = []
    monthly = frames["phase5_monthly_trends.csv"]
    matched = frames["phase5_matched_months.csv"]
    decomposition = frames["phase5_composition_decomposition.csv"]
    distribution = frames["phase5_provider_distribution.csv"]
    relationships = frames["phase5_relationships.csv"]

    for _, row in monthly.iterrows():
        period = row["period"]
        add_record(records, "fig1", "performance", "all_type", period, row["pct_in_4h_all_pct"], "phase5_monthly_trends.csv", "pct_in_4h_all_pct")
        add_record(records, "fig1", "performance", "type1", period, row["pct_in_4h_type1_pct"], "phase5_monthly_trends.csv", "pct_in_4h_type1_pct")
        add_record(records, "fig2", "volume", "attendances_total", period, row["attendances_total"], "phase5_monthly_trends.csv", "attendances_total")
        add_record(records, "fig2", "performance", "all_type", period, row["pct_in_4h_all_pct"], "phase5_monthly_trends.csv", "pct_in_4h_all_pct")
        for field, series in (("pct_in_4h_all_pct", "all"), ("pct_in_4h_type1_pct", "type1"), ("pct_in_4h_type2_pct", "type2"), ("pct_in_4h_type3_pct", "type3")):
            add_record(records, "fig5", "national", series, period, row[field], "phase5_monthly_trends.csv", field)

    for _, row in monthly[monthly["period"].str.startswith("2026-")].iterrows():
        add_record(records, "fig3", "2026_path", "all_type", row["period"], row["pct_in_4h_all_pct"], "phase5_monthly_trends.csv", "pct_in_4h_all_pct")

    for _, row in matched.iterrows():
        month = f"{int(row['month']):02d}"
        add_record(records, "fig3", "matched", "2025", month, row["performance_2025_pct"], "phase5_matched_months.csv", "performance_2025_pct")
        add_record(records, "fig3", "matched", "2026", month, row["performance_2026_pct"], "phase5_matched_months.csv", "performance_2026_pct")

    for _, row in decomposition.iterrows():
        if row["type"] == "CHECK":
            continue
        key = f"{row['comparison']}|{row['type']}"
        add_record(records, "fig4", "decomposition", key + "|within", key, row["within_effect_pp"], "phase5_composition_decomposition.csv", "within_effect_pp")
        add_record(records, "fig4", "decomposition", key + "|mix", key, row["mix_effect_pp"], "phase5_composition_decomposition.csv", "mix_effect_pp")
        add_record(records, "fig4", "decomposition", key + "|interaction", key, row["interaction_effect_pp"], "phase5_composition_decomposition.csv", "interaction_effect_pp")

    august = distribution[distribution["period"] == "2026-08"].iloc[0]
    for field, series in (
        ("pct_in_4h_all_median_pct", "all_median"),
        ("pct_in_4h_all_p10_pct", "all_p10"),
        ("pct_in_4h_all_p90_pct", "all_p90"),
        ("pct_in_4h_all_share_at_least_95_pct", "all_share_95"),
        ("pct_in_4h_type1_median_pct", "type1_median"),
        ("pct_in_4h_type1_p10_pct", "type1_p10"),
        ("pct_in_4h_type1_p90_pct", "type1_p90"),
        ("pct_in_4h_type1_share_at_least_95_pct", "type1_share_95"),
    ):
        add_record(records, "fig5", "august_provider", series, "2026-08", august[field], "phase5_provider_distribution.csv", field)

    for _, row in relationships.iterrows():
        name = row["analysis"]
        add_record(records, "fig6", "association", name + "|r", name, row["pearson_r"], "phase5_relationships.csv", "pearson_r")
        add_record(records, "fig6", "association", name + "|low", name, row["ci95_low"], "phase5_relationships.csv", "ci95_low")
        add_record(records, "fig6", "association", name + "|high", name, row["ci95_high"], "phase5_relationships.csv", "ci95_high")

    frame = pd.DataFrame(records)
    frame.to_csv(TABLES / "phase6_chart_values.csv", index=False)
    return frame


def build_manifest_table():
    rows = [
        ("fig1", "phase6_fig1_performance_trend.png", "Reported four-hour performance trend, March 2025-August 2026", "phase5_monthly_trends.csv; phase5_summary.json"),
        ("fig2", "phase6_fig2_volume_and_performance.png", "Monthly attendance volume and performance on aligned panels", "phase5_monthly_trends.csv; phase5_monthly_changes.csv"),
        ("fig3", "phase6_fig3_march_peak_reversal.png", "March 2026 peak and subsequent reversal with matched-month comparison", "phase5_monthly_trends.csv; phase5_matched_months.csv"),
        ("fig4", "phase6_fig4_decomposition.png", "Within-type, mix and interaction effects for two comparisons", "phase5_composition_decomposition.csv"),
        ("fig5", "phase6_fig5_department_types.png", "National type-specific performance and August provider distribution", "phase5_monthly_trends.csv; phase5_provider_distribution.csv"),
        ("fig6", "phase6_fig6_association_levels.png", "Volume-performance associations by level of analysis with 95% intervals", "phase5_relationships.csv"),
    ]
    frame = pd.DataFrame(rows, columns=["chart_id", "filename", "purpose", "source_tables"])
    frame.to_csv(TABLES / "phase6_chart_manifest.csv", index=False)
    return frame


def build_claim_table():
    rows = [
        ("Demonstrates", "Official reported performance was 74.97982473470782% at the start and 75.06596913847248% at the end, a net +0.08614440376466348 pp.", "phase5_summary.json; phase5_monthly_trends.csv"),
        ("Demonstrates", "March 2026 peaked at 77.11148259734108% and ended 2.045513458868598 pp below that peak by August 2026.", "phase5_monthly_trends.csv; phase5_matched_months.csv"),
        ("Demonstrates", "The January-to-March rebound decomposes into +4.29892666863843 pp within-type, +0.4317608688926643 pp mix and -0.07041427267710752 pp interaction.", "phase5_composition_decomposition.csv"),
        ("Suggests", "All-type and Type 1 results differ, and the all-type headline hides much weaker reported Type 1 performance among providers.", "phase5_provider_distribution.csv; phase5_monthly_trends.csv"),
        ("Suggests", "The volume-performance relationship depends on the level of analysis and should not be reduced to a single correlation.", "phase5_relationships.csv"),
        ("Not established", "Better reported four-hour performance does not establish better clinical quality, patient outcomes or patient experience.", "phase5_findings.md; phase5_metric_definitions.csv"),
        ("Not established", "The March 2026 rebound was not attributed to financial incentives because no incentive, tariff, penalty, contract or policy variable is available.", "phase5_findings.md; phase5_summary.json"),
    ]
    frame = pd.DataFrame(rows, columns=["classification", "statement", "source_files"])
    frame.to_csv(TABLES / "phase6_claim_evidence.csv", index=False)
    return frame


def chart_one(monthly):
    apply_style()
    fig, ax = plt.subplots(figsize=(13.333, 7.5))
    x = range(len(monthly))
    ax.plot(x, monthly["pct_in_4h_all_pct"], color=BLUE, linewidth=2.4, marker="o", markersize=4, label="All attendances (official)")
    ax.plot(x, monthly["pct_in_4h_type1_pct"], color=RED, linewidth=2.0, marker="s", markersize=3.6, label="Type 1 (official)")
    ax.set_xticks(list(x), monthly["period"], rotation=60, ha="right")
    ax.set_ylim(55, 80)
    ax.set_ylabel("Percentage in 4 hours or less")
    ax.set_xlabel("Reporting month")
    ax.set_title("Reported performance was nearly flat overall, but not stable month to month")
    ax.grid(axis="y", alpha=0.6)
    ax.legend(loc="lower left")
    annotations = [
        (0, "74.98% start", 2.0, 1.6),
        (10, "72.45% low", -2.8, 8.4),
        (11, "77.11% March peak", 2.0, 8.4),
        (17, "75.07% end", -2.2, 14.2),
    ]
    for index, text, dy, dx in annotations:
        ax.annotate(text, xy=(index, monthly["pct_in_4h_all_pct"].iloc[index]), xytext=(dx, monthly["pct_in_4h_all_pct"].iloc[index] + dy), fontsize=8, color=INK, arrowprops={"arrowstyle": "->", "color": MUTED, "lw": 0.8})
    ax.text(0.99, 0.04, "Axis starts at 55% to show variation; the 95% standard appears in the type comparison chart.", transform=ax.transAxes, ha="right", fontsize=8, color=MUTED)
    add_source_note(fig, SOURCE_NOTE)
    save_figure(fig, FIGURES / "phase6_fig1_performance_trend.png")


def chart_two(monthly, changes):
    apply_style()
    fig, axes = plt.subplots(2, 1, figsize=(13.333, 7.5), sharex=True, gridspec_kw={"height_ratios": [1.05, 1.0]})
    x = range(len(monthly))
    axes[0].bar(x, monthly["attendances_total"] / 1e6, color=BLUE, width=0.65, label="Official England attendances")
    axes[0].set_ylim(0, 2.75)
    axes[0].set_ylabel("Attendances (millions)")
    axes[0].set_title("Attendance volume and four-hour performance, March 2025-August 2026")
    axes[0].grid(axis="y", alpha=0.6)
    axes[0].legend(loc="upper left")
    axes[0].annotate("Feb 2026 trough\n2.12m", xy=(11, 2.11745), xytext=(8.5, 2.42), fontsize=8, color=INK, arrowprops={"arrowstyle": "->", "color": MUTED, "lw": 0.8})
    axes[0].annotate("Mar 2026\n+14.87%", xy=(12, 2.432272), xytext=(12.7, 2.58), fontsize=8, color=INK, arrowprops={"arrowstyle": "->", "color": MUTED, "lw": 0.8})
    axes[1].plot(x, monthly["pct_in_4h_all_pct"], color=RED, linewidth=2.2, marker="o", markersize=3.8, label="All attendances (official)")
    axes[1].set_ylim(70, 80)
    axes[1].set_ylabel("Percentage in 4 hours or less")
    axes[1].set_xlabel("Reporting month")
    axes[1].grid(axis="y", alpha=0.6)
    axes[1].legend(loc="lower left")
    axes[1].text(0.99, 0.08, "Different y-scales; volume bars start at zero.", transform=axes[1].transAxes, ha="right", fontsize=8, color=MUTED)
    axes[1].set_xticks(list(x), monthly["period"], rotation=60, ha="right")
    add_source_note(fig, SOURCE_NOTE)
    save_figure(fig, FIGURES / "phase6_fig2_volume_and_performance.png")


def chart_three(monthly, matched):
    apply_style()
    fig, axes = plt.subplots(1, 2, figsize=(13.333, 7.5))
    y2026 = monthly[monthly["period"].str.startswith("2026-")].copy()
    x = range(len(y2026))
    axes[0].plot(x, y2026["pct_in_4h_all_pct"], color=BLUE, linewidth=2.4, marker="o", label="2026 official all-type")
    axes[0].set_xticks(list(x), y2026["period"], rotation=60, ha="right")
    axes[0].set_ylim(71, 79)
    axes[0].set_ylabel("Percentage in 4 hours or less")
    axes[0].set_title("2026 path: peak then reversal")
    axes[0].grid(axis="y", alpha=0.6)
    axes[0].annotate("March peak\n77.11%", xy=(2, 77.11148259734108), xytext=(3.0, 78.1), fontsize=9, color=INK, arrowprops={"arrowstyle": "->", "color": MUTED, "lw": 0.8})
    axes[0].annotate("August\n75.07%\n-2.05 pp from peak", xy=(7, 75.06596913847248), xytext=(3.8, 72.0), fontsize=9, color=INK, arrowprops={"arrowstyle": "->", "color": MUTED, "lw": 0.8})

    xm = range(len(matched))
    axes[1].plot(xm, matched["performance_2025_pct"], color=GREY, linewidth=2.0, marker="o", label="Same month 2025")
    axes[1].plot(xm, matched["performance_2026_pct"], color=RED, linewidth=2.4, marker="s", label="Same month 2026")
    axes[1].fill_between(list(xm), matched["performance_2025_pct"], matched["performance_2026_pct"], color=ORANGE, alpha=0.18)
    axes[1].set_xticks(list(xm), ["Mar", "Apr", "May", "Jun", "Jul", "Aug"])
    axes[1].set_ylim(73, 79)
    axes[1].set_ylabel("Percentage in 4 hours or less")
    axes[1].set_title("Matched months: advantage disappears from June")
    axes[1].grid(axis="y", alpha=0.6)
    axes[1].legend(loc="lower left")
    axes[1].annotate("2026 above 2025\nin March-May", xy=(2, 75.7), xytext=(0.1, 78.4), fontsize=8, color=INK)
    axes[1].annotate("2026 below 2025\nfrom June", xy=(5, 75.4), xytext=(3.0, 73.3), fontsize=8, color=INK)
    fig.suptitle("The March 2026 improvement did not persist", fontsize=14, fontweight="bold", color=INK)
    add_source_note(fig, SOURCE_NOTE)
    save_figure(fig, FIGURES / "phase6_fig3_march_peak_reversal.png")


def chart_four(decomposition):
    apply_style()
    fig, axes = plt.subplots(2, 1, figsize=(13.333, 7.5))
    comparisons = [
        ("overall_start_to_end", "March 2025 to August 2026: near-flat net change"),
        ("low_to_peak", "January 2026 low to March 2026 peak: rebound"),
    ]
    colors = {"Within": BLUE, "Mix": ORANGE, "Interaction": GREY, "Observed total": GREEN}
    for ax, (comparison, title) in zip(axes, comparisons):
        subset = decomposition[decomposition["comparison"] == comparison]
        total = subset[subset["type"] == "TOTAL"].iloc[0]
        values = [
            ("Within", total["within_effect_pp"]),
            ("Mix", total["mix_effect_pp"]),
            ("Interaction", total["interaction_effect_pp"]),
            ("Observed total", total["performance_to_pct"] - total["performance_from_pct"]),
        ]
        ypos = list(range(len(values)))
        ax.barh(ypos, [value for _, value in values], color=[colors[name] for name, _ in values], height=0.62)
        ax.set_yticks(ypos, [name for name, _ in values])
        ax.invert_yaxis()
        ax.axvline(0, color=MUTED, linewidth=0.9)
        ax.set_xlim(-0.55, 5.0 if comparison == "low_to_peak" else 0.55)
        ax.set_xlabel("Contribution to all-type change (percentage points)")
        ax.set_title(title, loc="left", fontsize=11)
        ax.grid(axis="x", alpha=0.5)
        for y, (_, value) in zip(ypos, values):
            ax.text(value + (0.06 if value >= 0 else -0.06), y, signed(value, 3), va="center", ha="left" if value >= 0 else "right", fontsize=9, color=INK)
    fig.suptitle("Within-type change drove the rebound; mix offset the small net gain", fontsize=14, fontweight="bold", color=INK)
    add_source_note(fig, SOURCE_NOTE + " Components sum to the observed change to floating-point precision.")
    save_figure(fig, FIGURES / "phase6_fig4_decomposition.png")


def chart_five(monthly, distribution):
    apply_style()
    fig, axes = plt.subplots(1, 2, figsize=(13.333, 7.5), gridspec_kw={"width_ratios": [1.1, 0.9]})
    x = range(len(monthly))
    for field, label, color in (
        ("pct_in_4h_all_pct", "All attendances", BLUE),
        ("pct_in_4h_type1_pct", "Type 1 major A&E", RED),
        ("pct_in_4h_type2_pct", "Type 2 single specialty", ORANGE),
        ("pct_in_4h_type3_pct", "Type 3 other/minor", GREEN),
    ):
        axes[0].plot(x, monthly[field], label=label, color=color, linewidth=1.8)
    axes[0].axhline(95, color=GREY, linestyle="--", linewidth=1.0, label="95% standard")
    axes[0].set_xticks(list(x), monthly["period"], rotation=60, ha="right")
    axes[0].set_ylim(55, 100)
    axes[0].set_ylabel("Percentage in 4 hours or less")
    axes[0].set_title("National official performance by department type")
    axes[0].grid(axis="y", alpha=0.6)
    axes[0].legend(fontsize=8, loc="lower left", ncol=2)

    august = distribution[distribution["period"] == "2026-08"].iloc[0]
    ypos = [1, 0]
    for y, prefix, label, color in ((1, "pct_in_4h_all", "All attendances", BLUE), (0, "pct_in_4h_type1", "Type 1 reported", RED)):
        low = august[prefix + "_p10_pct"]
        high = august[prefix + "_p90_pct"]
        median = august[prefix + "_median_pct"]
        share = august[prefix + "_share_at_least_95_pct"]
        axes[1].plot([low, high], [y, y], color=color, linewidth=4, alpha=0.35)
        axes[1].scatter([median], [y], color=color, s=60, zorder=3)
        axes[1].text(high + 1.5, y, f"median {median:.1f}% | >=95% {share:.1f}%", va="center", fontsize=9, color=INK)
    axes[1].set_yticks(ypos, ["All attendances", "Type 1 reported"])
    axes[1].set_xlim(25, 108)
    axes[1].set_ylim(-0.6, 1.6)
    axes[1].set_xlabel("August 2026 provider percentage")
    axes[1].set_title("August provider spread: P10-P90 and median")
    axes[1].grid(axis="x", alpha=0.5)
    axes[1].text(0.98, 0.08, "Reported providers only; zero-denominator cells excluded.", transform=axes[1].transAxes, ha="right", fontsize=8, color=MUTED)
    fig.suptitle("The all-type headline hides much weaker Type 1 results", fontsize=14, fontweight="bold", color=INK)
    add_source_note(fig, SOURCE_NOTE)
    save_figure(fig, FIGURES / "phase6_fig5_department_types.png")


def chart_six(relationships):
    apply_style()
    fig, ax = plt.subplots(figsize=(13.333, 7.5))
    labels = {
        "monthly_level_volume_vs_all_performance": "Monthly levels (n=18)",
        "monthly_change_volume_vs_all_performance": "Monthly changes (n=17)",
        "matched_month_changes": "Matched-month changes (n=6)",
        "provider_month_reported": "Provider-month reported (n=3,131)",
        "within_provider_first_difference": "Within-provider changes (n=2,956)",
        "provider_start_to_end_change": "Provider start-to-end change (n=174)",
    }
    plot = relationships.iloc[::-1].reset_index(drop=True)
    ypos = list(range(len(plot)))
    values = plot["pearson_r"].astype(float)
    lows = plot["ci95_low"].astype(float)
    highs = plot["ci95_high"].astype(float)
    ax.errorbar(values, ypos, xerr=[values - lows, highs - values], fmt="o", color=BLUE, ecolor=GREY, elinewidth=1.4, capsize=3, markersize=6)
    ax.axvline(0, color=MUTED, linewidth=1.0, linestyle="--")
    ax.set_yticks(ypos, [labels.get(name, name) for name in plot["analysis"]])
    ax.set_xlim(-1.05, 1.05)
    ax.set_xlabel("Pearson correlation with 95% confidence interval")
    ax.set_title("The volume-performance relationship depends on the level of analysis")
    ax.grid(axis="x", alpha=0.5)
    for y, value in zip(ypos, values):
        ax.text(value + 0.03, y + 0.12, f"r={value:+.2f}", fontsize=8, color=INK)
    ax.text(0.98, 0.06, "These are associations, not causal effects.", transform=ax.transAxes, ha="right", fontsize=9, color=MUTED)
    add_source_note(fig, SOURCE_NOTE)
    save_figure(fig, FIGURES / "phase6_fig6_association_levels.png")


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    frames = load_inputs()
    build_headline_table(frames)
    build_chart_values(frames)
    build_manifest_table()
    build_claim_table()
    chart_one(frames["phase5_monthly_trends.csv"])
    chart_two(frames["phase5_monthly_trends.csv"], frames["phase5_monthly_changes.csv"])
    chart_three(frames["phase5_monthly_trends.csv"], frames["phase5_matched_months.csv"])
    chart_four(frames["phase5_composition_decomposition.csv"])
    chart_five(frames["phase5_monthly_trends.csv"], frames["phase5_provider_distribution.csv"])
    chart_six(frames["phase5_relationships.csv"])
    for path in sorted(FIGURES.glob("phase6_fig*.png")):
        print("saved", path.name, path.stat().st_size)
    for path in sorted(TABLES.glob("phase6_*.csv")):
        print("saved", path.name, path.stat().st_size)
    print("phase6_visualization_complete")


if __name__ == "__main__":
    main()
