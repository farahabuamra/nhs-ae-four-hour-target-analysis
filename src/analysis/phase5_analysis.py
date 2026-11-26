import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC / "validation"))
from xls_reader import load_workbook

PROCESSED = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw"
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"
LOGS = ROOT / "logs"
CONTEXT_XLS = "Quarterly-Annual-Time-Series-Sw39Tc-Revised-12.11.26-XLS-178KB-after.xls"
START = "2025-03"
END = "2026-08"
CORE_MONTHS = [f"{year:04d}-{month:02d}" for year in (2025, 2026) for month in range(1, 13) if START <= f"{year:04d}-{month:02d}" <= END]
NA_STATUS = "not_applicable_zero_denominator"
PERCENT_FIELDS = ["pct_in_4h_all_official", "pct_in_4h_type1_official", "pct_in_4h_type2_official", "pct_in_4h_type3_official"]
TYPE_FIELDS = ["type1", "type2", "type3"]
DEFINITIONS = [
    {"metric": "attendances_total_official", "definition": "Official England total A&E attendances from national table, one row per month", "numerator": "", "denominator": "", "period": "2025-03..2026-08", "source": "phase4_national_monthly.csv"},
    {"metric": "pct_in_4h_all_official", "definition": "Official reported percentage of all attendances seen within four hours, stored as decimal fraction and displayed as percent", "numerator": "under4_total", "denominator": "attendances_total", "period": "2025-03..2026-08", "source": "phase4_national_monthly.csv"},
    {"metric": "pct_in_4h_all_derived", "definition": "Independently calculated under4_total / attendances_total; comparison aid only", "numerator": "under4_total", "denominator": "attendances_total", "period": "2025-03..2026-08", "source": "phase4_national_monthly.csv"},
    {"metric": "pct_in_4h_type1_official", "definition": "Official four-hour percentage for Type 1 major A&E departments", "numerator": "under4_type1", "denominator": "attendances_type1", "period": "2025-03..2026-08", "source": "phase4_national_monthly.csv"},
    {"metric": "attendance_share_by_type", "definition": "Type-specific attendances divided by official total attendances in the same month", "numerator": "attendances_typeN", "denominator": "attendances_total", "period": "2025-03..2026-08", "source": "phase4_national_monthly.csv"},
    {"metric": "mom_volume_change_pct", "definition": "(attendances_total_t / attendances_total_t-1 - 1) * 100", "numerator": "", "denominator": "", "period": "2025-04..2026-08", "source": "derived"},
    {"metric": "mom_performance_change_pp", "definition": "(official_pct_t - official_pct_t-1) * 100 percentage points", "numerator": "", "denominator": "", "period": "2025-04..2026-08", "source": "derived"},
    {"metric": "zero_denominator_NA", "definition": "Official percentage cell blank with denominator zero; excluded from all performance statistics, never treated as zero performance", "numerator": "", "denominator": "", "period": "2025-03..2026-08", "source": "phase4_provider_monthly.csv"},
    {"metric": "matched_month_change", "definition": "Same calendar month in 2026 versus 2025, month suffix 03..08, to limit seasonal confounding", "numerator": "", "denominator": "", "period": "2025-03..2025-08 vs 2026-03..2026-08", "source": "derived"},
    {"metric": "shift_share_decomposition", "definition": "Change in all-type percentage split into within-type, mix and interaction effects using start and end attendance shares", "numerator": "", "denominator": "", "period": "selected comparisons", "source": "derived"},
    {"metric": "historical_annual_context", "definition": "Annual England-level four-hour percentage from England Time Series, context only and not directly comparable with monthly Sitrep", "numerator": "Total Attendances < 4 hours", "denominator": "Total attendances", "period": "selected financial years", "source": "raw time-series XLS"},
]


def write_csv(name, rows):
    frame = pd.DataFrame(rows)
    path = TABLES / name
    frame.to_csv(path, index=False)
    return path


def write_frame(frame, name):
    path = TABLES / name
    frame.to_csv(path, index=False)
    return path


def long_path(path):
    return "\\\\?\\" + str(Path(path).resolve())


def load_inputs():
    provider = pd.read_csv(PROCESSED / "phase4_provider_monthly.csv", dtype={"provider_code": str})
    national = pd.read_csv(PROCESSED / "phase4_national_monthly.csv", dtype={"provider_code": str})
    coverage = pd.read_csv(PROCESSED / "phase4_monthly_coverage.csv")
    assert len(provider) == 3540, len(provider)
    assert len(national) == 18 and len(coverage) == 18
    assert sorted(national["period"].unique()) == CORE_MONTHS
    assert sorted(coverage["period"].unique()) == CORE_MONTHS
    assert set(provider["pct_in_4h_all_status"].unique()) <= {"reported", NA_STATUS}
    assert (coverage["attendances_total_difference"] == 0).all()
    assert (coverage["under4_total_difference"] == 0).all()
    return provider, national, coverage


def build_monthly(national, coverage):
    frame = national[["period", "source_file"] + ["attendances_type1", "attendances_type2", "attendances_type3", "attendances_total", "under4_total"] + PERCENT_FIELDS + ["pct_in_4h_all_derived", "pct_in_4h_all_difference"]].copy()
    frame = frame.merge(coverage[["period", "provider_count"]], on="period", how="left", validate="one_to_one")
    for field in TYPE_FIELDS:
        frame[f"share_{field}"] = frame[f"attendances_{field}"] / frame["attendances_total"]
    for field in PERCENT_FIELDS:
        frame[field] = frame[field] * 100
    frame["pct_in_4h_all_derived"] = frame["pct_in_4h_all_derived"] * 100
    frame["pct_in_4h_all_difference"] = frame["pct_in_4h_all_difference"] * 100
    frame = frame.rename(columns={field: field.replace("_official", "_pct") for field in PERCENT_FIELDS})
    write_frame(frame, "phase5_monthly_trends.csv")
    return frame


def build_changes(monthly):
    frame = monthly.copy()
    frame["volume_mom_abs"] = frame["attendances_total"].diff()
    frame["volume_mom_pct"] = frame["attendances_total"].pct_change() * 100
    frame["performance_mom_pp"] = frame["pct_in_4h_all_pct"].diff()
    frame["type1_mom_pp"] = frame["pct_in_4h_type1_pct"].diff()
    frame["performance_rolling_3m"] = frame["pct_in_4h_all_pct"].rolling(3, min_periods=3).mean()
    frame["volume_rolling_3m"] = frame["attendances_total"].rolling(3, min_periods=3).mean()
    frame["performance_vs_start_pp"] = (frame["pct_in_4h_all_pct"] / 100 - frame["pct_in_4h_all_pct"].iloc[0] / 100) * 100
    frame["volume_vs_start_pct"] = (frame["attendances_total"] / frame["attendances_total"].iloc[0] - 1) * 100
    write_frame(frame, "phase5_monthly_changes.csv")
    return frame


def decomposition(monthly, first, last, label):
    start = monthly[monthly["period"] == first].iloc[0]
    end = monthly[monthly["period"] == last].iloc[0]
    rows = []
    within = 0.0
    mix = 0.0
    interaction = 0.0
    for field in TYPE_FIELDS:
        share_0 = start[f"share_{field}"]
        share_1 = end[f"share_{field}"]
        pct_0 = start[f"pct_in_4h_{field}_pct"]
        pct_1 = end[f"pct_in_4h_{field}_pct"]
        w = share_0 * (pct_1 - pct_0)
        m = (share_1 - share_0) * pct_0
        i = (share_1 - share_0) * (pct_1 - pct_0)
        within += w
        mix += m
        interaction += i
        rows.append({
            "comparison": label, "from": first, "to": last, "type": field,
            "share_from_pct": share_0 * 100, "share_to_pct": share_1 * 100,
            "performance_from_pct": pct_0, "performance_to_pct": pct_1,
            "within_effect_pp": w, "mix_effect_pp": m, "interaction_effect_pp": i,
        })
    total = end["pct_in_4h_all_pct"] - start["pct_in_4h_all_pct"]
    rows.append({
        "comparison": label, "from": first, "to": last, "type": "TOTAL",
        "share_from_pct": 100.0, "share_to_pct": 100.0,
        "performance_from_pct": start["pct_in_4h_all_pct"], "performance_to_pct": end["pct_in_4h_all_pct"],
        "within_effect_pp": within, "mix_effect_pp": mix, "interaction_effect_pp": interaction,
    })
    rows.append({
        "comparison": label, "from": first, "to": last, "type": "CHECK",
        "share_from_pct": "", "share_to_pct": "", "performance_from_pct": "", "performance_to_pct": "",
        "within_effect_pp": within + mix + interaction - total, "mix_effect_pp": "", "interaction_effect_pp": "",
    })
    return rows


def matched_months(monthly):
    a = monthly[monthly["period"].str.startswith("2025-")].copy()
    b = monthly[monthly["period"].str.startswith("2026-")].copy()
    a["month"] = a["period"].str.slice(5)
    b["month"] = b["period"].str.slice(5)
    a = a[a["month"].isin(["03", "04", "05", "06", "07", "08"])]
    b = b[b["month"].isin(["03", "04", "05", "06", "07", "08"])]
    merged = a.merge(b, on="month", suffixes=("_2025", "_2026"), validate="one_to_one")
    frame = pd.DataFrame({
        "month": merged["month"],
        "volume_2025": merged["attendances_total_2025"],
        "volume_2026": merged["attendances_total_2026"],
        "volume_change_pct": (merged["attendances_total_2026"] / merged["attendances_total_2025"] - 1) * 100,
        "performance_2025_pct": merged["pct_in_4h_all_pct_2025"],
        "performance_2026_pct": merged["pct_in_4h_all_pct_2026"],
        "performance_change_pp": merged["pct_in_4h_all_pct_2026"] - merged["pct_in_4h_all_pct_2025"],
        "type1_2025_pct": merged["pct_in_4h_type1_pct_2025"],
        "type1_2026_pct": merged["pct_in_4h_type1_pct_2026"],
        "type1_change_pp": merged["pct_in_4h_type1_pct_2026"] - merged["pct_in_4h_type1_pct_2025"],
    })
    write_frame(frame, "phase5_matched_months.csv")
    return frame


def provider_distribution(provider):
    rows = []
    for period, group in provider.groupby("period", sort=True):
        row = {"period": period, "providers": len(group)}
        for field in ("pct_in_4h_all_official", "pct_in_4h_type1_official"):
            reported = group.loc[group[field.replace("_official", "_status")] == "reported", field] * 100
            na_count = int((group[field.replace("_official", "_status")] == NA_STATUS).sum())
            prefix = field.replace("_official", "")
            row[prefix + "_reported"] = len(reported)
            row[prefix + "_na_zero_denominator"] = na_count
            row[prefix + "_median_pct"] = reported.median()
            row[prefix + "_p10_pct"] = reported.quantile(0.1)
            row[prefix + "_p25_pct"] = reported.quantile(0.25)
            row[prefix + "_p75_pct"] = reported.quantile(0.75)
            row[prefix + "_p90_pct"] = reported.quantile(0.9)
            row[prefix + "_min_pct"] = reported.min()
            row[prefix + "_max_pct"] = reported.max()
            row[prefix + "_share_at_least_95_pct"] = (reported >= 95).mean() * 100
        rows.append(row)
    frame = pd.DataFrame(rows)
    write_frame(frame, "phase5_provider_distribution.csv")
    return frame


def provider_panel(provider):
    counts = provider.groupby("provider_code")["period"].nunique()
    balanced_codes = set(counts[counts == len(CORE_MONTHS)].index)
    panel = provider[provider["provider_code"].isin(balanced_codes)].copy()
    start = panel[panel["period"] == START].set_index("provider_code")
    end = panel[panel["period"] == END].set_index("provider_code")
    rows = []
    for code in sorted(balanced_codes):
        a = start.loc[code]
        b = end.loc[code]
        a_pct = a["pct_in_4h_all_official"] * 100
        b_pct = b["pct_in_4h_all_official"] * 100
        a_t1 = a["pct_in_4h_type1_official"] * 100
        b_t1 = b["pct_in_4h_type1_official"] * 100
        rows.append({
            "provider_code": code,
            "provider_name": a["provider_name"],
            "region": a["region"],
            "attendances_start": a["attendances_total"],
            "attendances_end": b["attendances_total"],
            "volume_change_pct": (b["attendances_total"] / a["attendances_total"] - 1) * 100 if a["attendances_total"] else np.nan,
            "performance_start_pct": a_pct,
            "performance_end_pct": b_pct,
            "performance_change_pp": b_pct - a_pct,
            "type1_start_pct": a_t1,
            "type1_end_pct": b_t1,
            "type1_change_pp": b_t1 - a_t1,
            "start_all_status": a["pct_in_4h_all_status"],
            "end_all_status": b["pct_in_4h_all_status"],
            "start_type1_status": a["pct_in_4h_type1_status"],
            "end_type1_status": b["pct_in_4h_type1_status"],
        })
    frame = pd.DataFrame(rows)
    write_frame(frame, "phase5_provider_changes.csv")
    return panel, frame


def fisher_interval(r, n):
    if n < 4 or not np.isfinite(r) or abs(r) >= 1:
        return (np.nan, np.nan)
    z = 0.5 * math.log((1 + r) / (1 - r))
    se = 1 / math.sqrt(n - 3)
    crit = NormalDist().inv_cdf(0.975)
    low = math.tanh(z - crit * se)
    high = math.tanh(z + crit * se)
    return (low, high)


def relationships(monthly, changes, panel, matched):
    rows = []

    def add(name, sample, x, y, note):
        pair = sample[[x, y]].dropna()
        r = pair[x].corr(pair[y])
        low, high = fisher_interval(r, len(pair))
        rows.append({
            "analysis": name, "n": len(pair), "pearson_r": r,
            "ci95_low": low, "ci95_high": high,
            "spearman_rho": pair[x].corr(pair[y], method="spearman"),
            "note": note,
        })

    add("monthly_level_volume_vs_all_performance", monthly, "attendances_total", "pct_in_4h_all_pct", "18 monthly points; seasonality and trend not removed")
    add("monthly_change_volume_vs_all_performance", changes, "volume_mom_pct", "performance_mom_pp", "17 month-to-month changes")
    add("matched_month_changes", matched, "volume_change_pct", "performance_change_pp", "6 calendar-month-matched 2026 vs 2025 pairs")
    add("provider_month_reported", panel[panel["pct_in_4h_all_status"] == "reported"], "attendances_total", "pct_in_4h_all_official", "balanced 183-provider panel, reported rows only; zero-denominator values excluded; observations clustered by provider")
    first_diff = panel.copy()
    first_diff["volume_diff"] = first_diff.groupby("provider_code")["attendances_total"].diff()
    first_diff["pct_diff"] = first_diff.groupby("provider_code")["pct_in_4h_all_official"].diff()
    add("within_provider_first_difference", first_diff, "volume_diff", "pct_diff", "balanced 183-provider panel; within-provider monthly changes")
    provider_change = pd.read_csv(TABLES / "phase5_provider_changes.csv")
    add("provider_start_to_end_change", provider_change[provider_change["start_all_status"] == "reported"], "volume_change_pct", "performance_change_pp", "providers with reported all-type percentages at both endpoints; zero-denominator endpoints excluded; cross-sectional")
    frame = pd.DataFrame(rows)
    write_frame(frame, "phase5_relationships.csv")
    return frame


def notable_periods(changes):
    rows = []
    for metric, label, unit in (
        ("volume_mom_pct", "attendance volume month-to-month", "%"),
        ("performance_mom_pp", "official all-type four-hour performance month-to-month", "pp"),
        ("type1_mom_pp", "official Type 1 four-hour performance month-to-month", "pp"),
    ):
        series = changes[metric].dropna()
        mean = series.mean()
        std = series.std(ddof=1)
        q1, q3 = series.quantile(0.25), series.quantile(0.75)
        iqr = q3 - q1
        low_fence, high_fence = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        for _, row in changes.dropna(subset=[metric]).iterrows():
            value = row[metric]
            z = (value - mean) / std if std else np.nan
            reasons = []
            if abs(z) >= 2:
                reasons.append("abs_z_ge_2")
            if value < low_fence or value > high_fence:
                reasons.append("outside_1.5xIQR_fence")
            if reasons:
                rows.append({
                    "period": row["period"], "metric": label, "value": value, "unit": unit,
                    "mean": mean, "std": std, "z_score": z,
                    "low_fence": low_fence, "high_fence": high_fence, "criteria": ";".join(reasons),
                })
    frame = pd.DataFrame(rows).sort_values(["period", "metric"]).reset_index(drop=True)
    write_frame(frame, "phase5_notable_periods.csv")
    return frame


def coverage_check(provider, coverage, monthly):
    rows = []
    previous = None
    for period in CORE_MONTHS:
        codes = set(provider.loc[provider["period"] == period, "provider_code"])
        na_share = {}
        for field in PERCENT_FIELDS:
            status_field = field.replace("_official", "_status")
            group = provider[provider["period"] == period]
            na_share[field] = (group[status_field] == NA_STATUS).mean() * 100
        row = {
            "period": period,
            "provider_count": len(codes),
            "coverage_provider_count": int(coverage.loc[coverage["period"] == period, "provider_count"].iloc[0]),
            "new_codes": len(codes - previous) if previous is not None else "",
            "missing_codes": len(previous - codes) if previous is not None else "",
            "official_total": int(monthly.loc[monthly["period"] == period, "attendances_total"].iloc[0]),
            "provider_sum_difference": int(coverage.loc[coverage["period"] == period, "attendances_total_difference"].iloc[0]),
        }
        for field in PERCENT_FIELDS:
            row[field.replace("_official", "_na_pct")] = na_share[field]
        rows.append(row)
        previous = codes
    frame = pd.DataFrame(rows)
    balanced = provider.groupby("provider_code")["period"].nunique()
    frame["balanced_panel_providers"] = int((balanced == len(CORE_MONTHS)).sum())
    write_frame(frame, "phase5_coverage_check.csv")
    return frame


def historical_context():
    workbook = load_workbook(long_path(RAW / CONTEXT_XLS))
    sheet = workbook["sheets"][workbook["sheet_names"].index("Annual Data")]
    wanted = {"2014-15", "2019-20", "2023-24", "2024-25", "2025-26"}
    rows = []
    for row_number in range(18, 60):
        year = sheet.get((row_number, 1), "")
        if str(year) not in wanted:
            continue
        all_pct = sheet.get((row_number, 15), "")
        type1_pct = sheet.get((row_number, 14), "")
        if not isinstance(all_pct, (int, float)):
            continue
        rows.append({
            "financial_year": str(year),
            "all_type_four_hour_pct": all_pct * 100,
            "type1_four_hour_pct": type1_pct * 100 if isinstance(type1_pct, (int, float)) else np.nan,
            "source_file": CONTEXT_XLS,
            "source_sheet": "Annual Data",
            "source_row_excel": row_number,
            "comparability_note": "Context only; annual adjusted series, different comparability caveats from monthly Provider Level Data",
        })
    frame = pd.DataFrame(rows)
    write_frame(frame, "phase5_historical_context.csv")
    return frame


def make_figures(monthly, distribution, panel):
    plt.rcParams.update({"figure.dpi": 120, "font.size": 9})
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.plot(monthly["period"], monthly["attendances_total"] / 1e6, marker="o", color="#2166ac")
    ax.set_title("Exploratory: monthly official England A&E attendances")
    ax.set_ylabel("Attendances (millions)")
    ax.grid(alpha=0.3)
    ax.tick_params(axis="x", rotation=60)
    fig.tight_layout()
    fig.savefig(FIGURES / "phase5_fig1_monthly_attendances.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.plot(monthly["period"], monthly["pct_in_4h_all_pct"], marker="o", label="All attendances (official)", color="#2166ac")
    ax.plot(monthly["period"], monthly["pct_in_4h_type1_pct"], marker="s", label="Type 1 (official)", color="#b2182b")
    ax.axhline(95, linestyle="--", color="grey", label="95% reference")
    ax.set_title("Exploratory: official four-hour performance, all vs Type 1")
    ax.set_ylabel("Percent within 4 hours")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    ax.tick_params(axis="x", rotation=60)
    fig.tight_layout()
    fig.savefig(FIGURES / "phase5_fig2_four_hour_performance.png")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    axes[0].scatter(monthly["attendances_total"] / 1e6, monthly["pct_in_4h_all_pct"], color="#2166ac")
    for _, row in monthly.iterrows():
        axes[0].annotate(row["period"][2:], (row["attendances_total"] / 1e6, row["pct_in_4h_all_pct"]), fontsize=6)
    axes[0].set_xlabel("Attendances (millions)")
    axes[0].set_ylabel("All-type performance (%)")
    axes[0].set_title("Monthly levels")
    axes[0].grid(alpha=0.3)
    changes = pd.read_csv(TABLES / "phase5_monthly_changes.csv")
    axes[1].scatter(changes["volume_mom_pct"], changes["performance_mom_pp"], color="#b2182b")
    axes[1].axhline(0, color="grey", linewidth=0.8)
    axes[1].axvline(0, color="grey", linewidth=0.8)
    axes[1].set_xlabel("Volume change (%)")
    axes[1].set_ylabel("Performance change (pp)")
    axes[1].set_title("Month-to-month changes")
    axes[1].grid(alpha=0.3)
    fig.suptitle("Exploratory: attendance volume and reported four-hour performance")
    fig.tight_layout()
    fig.savefig(FIGURES / "phase5_fig3_volume_vs_performance.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.6))
    data = [group["pct_in_4h_type1_official"].dropna() * 100 for _, group in panel.groupby("period")]
    labels = sorted(panel["period"].unique())
    ax.boxplot(data, tick_labels=labels, showfliers=False)
    ax.set_title("Exploratory: provider Type 1 four-hour performance, reported values only")
    ax.set_ylabel("Percent within 4 hours")
    ax.grid(alpha=0.3)
    ax.tick_params(axis="x", rotation=60)
    fig.tight_layout()
    fig.savefig(FIGURES / "phase5_fig4_provider_type1_distribution.png")
    plt.close(fig)


def main():
    for directory in (TABLES, FIGURES, LOGS):
        directory.mkdir(parents=True, exist_ok=True)
    provider, national, coverage = load_inputs()
    monthly = build_monthly(national, coverage)
    changes = build_changes(monthly)
    decompositions = []
    decompositions += decomposition(monthly, START, END, "overall_start_to_end")
    low = changes.loc[changes["pct_in_4h_all_pct"].idxmin(), "period"]
    peak = changes.loc[changes["pct_in_4h_all_pct"].idxmax(), "period"]
    decompositions += decomposition(monthly, low, peak, "low_to_peak")
    write_csv("phase5_composition_decomposition.csv", decompositions)
    matched = matched_months(monthly)
    distribution = provider_distribution(provider)
    panel, provider_change = provider_panel(provider)
    relationships(monthly, changes, panel, matched)
    notable = notable_periods(changes)
    coverage_check(provider, coverage, monthly)
    context = historical_context()
    make_figures(monthly, distribution, panel)
    write_csv("phase5_metric_definitions.csv", DEFINITIONS)

    first = monthly.iloc[0]
    last = monthly.iloc[-1]
    peak_row = monthly.loc[monthly["pct_in_4h_all_pct"].idxmax()]
    low_row = monthly.loc[monthly["pct_in_4h_all_pct"].idxmin()]
    summary = {
        "core_period": [START, END],
        "months": len(monthly),
        "provider_rows": len(provider),
        "national_rows": len(national),
        "balanced_provider_panel": len(provider_change),
        "attendance_start": int(first["attendances_total"]),
        "attendance_end": int(last["attendances_total"]),
        "attendance_overall_change_pct": (last["attendances_total"] / first["attendances_total"] - 1) * 100,
        "attendance_min": int(monthly["attendances_total"].min()),
        "attendance_min_period": monthly.loc[monthly["attendances_total"].idxmin(), "period"],
        "attendance_max": int(monthly["attendances_total"].max()),
        "attendance_max_period": monthly.loc[monthly["attendances_total"].idxmax(), "period"],
        "performance_start_pct": first["pct_in_4h_all_pct"],
        "performance_end_pct": last["pct_in_4h_all_pct"],
        "performance_overall_change_pp": last["pct_in_4h_all_pct"] - first["pct_in_4h_all_pct"],
        "performance_peak_pct": peak_row["pct_in_4h_all_pct"],
        "performance_peak_period": peak_row["period"],
        "performance_low_pct": low_row["pct_in_4h_all_pct"],
        "performance_low_period": low_row["period"],
        "type1_start_pct": first["pct_in_4h_type1_pct"],
        "type1_end_pct": last["pct_in_4h_type1_pct"],
        "type1_overall_change_pp": last["pct_in_4h_type1_pct"] - first["pct_in_4h_type1_pct"],
        "matched_month_mean_volume_change_pct": matched["volume_change_pct"].mean(),
        "matched_month_mean_performance_change_pp": matched["performance_change_pp"].mean(),
        "matched_month_mean_type1_change_pp": matched["type1_change_pp"].mean(),
        "notable_period_count": len(notable),
        "historical_context_rows": len(context),
        "raw_or_prepared_files_modified": 0,
        "financial_incentive_variables_available": 0,
    }
    with open(TABLES / "phase5_summary.json", "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)

    lines = [
        "PHASE 5 ANALYTICAL INVESTIGATION SUMMARY",
        f"core_period={START}..{END} months={len(monthly)}",
        f"provider_rows={len(provider)} national_rows={len(national)} balanced_panel={len(provider_change)}",
        f"attendance_start={summary['attendance_start']} attendance_end={summary['attendance_end']} change_pct={summary['attendance_overall_change_pct']:.3f}",
        f"performance_start_pct={summary['performance_start_pct']:.3f} end_pct={summary['performance_end_pct']:.3f} change_pp={summary['performance_overall_change_pp']:.3f}",
        f"performance_low={summary['performance_low_period']} {summary['performance_low_pct']:.3f} peak={summary['performance_peak_period']} {summary['performance_peak_pct']:.3f}",
        f"type1_change_pp={summary['type1_overall_change_pp']:.3f}",
        f"matched_months_mean_performance_change_pp={summary['matched_month_mean_performance_change_pp']:.3f}",
        f"notable_period_flags={len(notable)}",
        "raw_or_prepared_files_modified=0",
        "financial_incentive_variables_available=0",
        "phase5_outputs_written",
    ]
    with open(LOGS / "phase5_analysis_stdout.txt", "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    for line in lines:
        print(line)


if __name__ == "__main__":
    main()
