import hashlib
import json
import os
from pathlib import Path

import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"
DOCS = ROOT / "docs"
LOGS = ROOT / "logs"
RAW = ROOT / "data" / "raw"
MANIFEST = ROOT / "docs" / "source_manifest.csv"

EXPECTED_CHARTS = [
    "phase6_fig1_performance_trend.png",
    "phase6_fig2_volume_and_performance.png",
    "phase6_fig3_march_peak_reversal.png",
    "phase6_fig4_decomposition.png",
    "phase6_fig5_department_types.png",
    "phase6_fig6_association_levels.png",
]
EXPECTED_TABLES = [
    "phase6_headline_metrics.csv",
    "phase6_chart_values.csv",
    "phase6_chart_manifest.csv",
    "phase6_claim_evidence.csv",
]
EXPECTED_DOCS = [
    "phase_6_final_report.md",
    "phase_6_executive_summary.md",
    "phase_6_status_reproducibility.md",
]
EXPECTED_LOGS = [
    "phase6_visualization_stdout.txt",
]
PHASE5_SIZES = {
    "src/analysis/phase5_analysis.py": 26595,
    "docs/phase_5_findings.md": 12443,
    "logs/phase5_analysis_stdout.txt": 515,
    "logs/phase5_attempts.txt": 758,
    "outputs/tables/phase5_monthly_trends.csv": 4759,
    "outputs/tables/phase5_monthly_changes.csv": 7261,
    "outputs/tables/phase5_composition_decomposition.csv": 1610,
    "outputs/tables/phase5_matched_months.csv": 1053,
    "outputs/tables/phase5_provider_distribution.csv": 5586,
    "outputs/tables/phase5_provider_changes.csv": 44334,
    "outputs/tables/phase5_relationships.csv": 1175,
    "outputs/tables/phase5_notable_periods.csv": 694,
    "outputs/tables/phase5_coverage_check.csv": 2105,
    "outputs/tables/phase5_historical_context.csv": 1311,
    "outputs/tables/phase5_metric_definitions.csv": 1980,
    "outputs/tables/phase5_summary.json": 1212,
}
PHASE4_FILES = {
    "phase4_provider_monthly.csv": (2019378, 1794978370468113500),
    "phase4_national_monthly.csv": (11090, 1794978370468113500),
    "phase4_monthly_coverage.csv": (1962, 1794978370468113500),
}
REPORT_STRINGS = [
    "74.97982473470782",
    "75.06596913847248",
    "0.08614440376466348",
    "77.11148259734108",
    "2.045513458868598",
    "4.29892666863843",
    "-0.1917085729668913",
    "not necessarily",
    "financial incentives",
    "patient experience",
    "Percentage in 4 hours or less",
]
X_FIELDS = {
    "phase5_monthly_trends.csv": "period",
    "phase5_matched_months.csv": "month",
    "phase5_provider_distribution.csv": "period",
    "phase5_relationships.csv": "analysis",
}


def long_path(path):
    return "\\\\?\\" + str(Path(path).resolve())


def check(errors, condition, message):
    if condition:
        print("PASS", message)
    else:
        print("FAIL", message)
        errors.append(message)


def read_text(path):
    with open(long_path(path), "r", encoding="utf-8") as handle:
        return handle.read()


def verify_deliverables(errors):
    for name in EXPECTED_CHARTS:
        path = FIGURES / name
        exists = path.exists()
        check(errors, exists, "chart exists: " + name)
        if exists:
            with Image.open(long_path(path)) as image:
                check(errors, image.size == (2933, 1650), "chart size 2933x1650: " + name)
                check(errors, image.format == "PNG", "chart PNG format: " + name)
    for name in EXPECTED_TABLES:
        path = TABLES / name
        exists = path.exists()
        check(errors, exists, "table exists: " + name)
        if exists:
            frame = pd.read_csv(path)
            check(errors, len(frame) > 0, "table readable with rows: " + name)
    for name in EXPECTED_DOCS:
        path = DOCS / name
        exists = path.exists()
        check(errors, exists, "document exists: " + name)
        if exists:
            check(errors, len(read_text(path).strip()) > 500, "document readable: " + name)
    for name in EXPECTED_LOGS:
        check(errors, (LOGS / name).exists(), "log exists: " + name)


def verify_chart_values(errors):
    chart_values = pd.read_csv(TABLES / "phase6_chart_values.csv")
    check(errors, len(chart_values) > 100, "chart-value rows present: " + str(len(chart_values)))
    sources = {}
    for name in chart_values["source_table"].unique():
        path = TABLES / name
        if path.exists():
            sources[name] = pd.read_csv(path)
    checked = 0
    bad = []
    for _, record in chart_values.iterrows():
        source = sources.get(record["source_table"])
        field = record["source_field"]
        value = float(record["y"])
        if source is None or field not in source.columns:
            bad.append((record["chart_id"], record["series"], field))
            continue
        if record["source_table"] == "phase5_composition_decomposition.csv":
            comparison, type_name = str(record["x"]).split("|")
            rows = source[(source["comparison"] == comparison) & (source["type"] == type_name)]
        else:
            x_field = X_FIELDS.get(record["source_table"])
            if x_field == "month":
                expected_month = str(record["x"]).split(".")[0].zfill(2)
                rows = source[source[x_field].astype(str).str.zfill(2) == expected_month]
            elif x_field:
                rows = source[source[x_field].astype(str) == str(record["x"])]
            else:
                rows = source
        numeric = pd.to_numeric(rows[field], errors="coerce").dropna()
        if not ((numeric - value).abs() <= 1e-9).any():
            bad.append((record["chart_id"], record["series"], field, record["x"], value))
        else:
            checked += 1
    check(errors, not bad, "chart values match Phase 5 tables: checked=" + str(checked) + " mismatches=" + str(len(bad)))
    if bad:
        print("CHART_VALUE_MISMATCHES", bad[:10])
    decomposition = sources["phase5_composition_decomposition.csv"]
    total = decomposition[decomposition["type"] == "TOTAL"]
    check(errors, len(total) == 2, "two decomposition totals present")
    for _, row in total.iterrows():
        component_sum = row["within_effect_pp"] + row["mix_effect_pp"] + row["interaction_effect_pp"]
        observed = row["performance_to_pct"] - row["performance_from_pct"]
        check(errors, abs(component_sum - observed) < 1e-9, "decomposition reconciles: " + row["comparison"])


def verify_report_statements(errors):
    report = read_text(DOCS / "phase_6_final_report.md")
    summary = read_text(DOCS / "phase_6_executive_summary.md")
    for token in REPORT_STRINGS:
        check(errors, token in report, "report contains exact figure or boundary term: " + token)
    for token in REPORT_STRINGS[:7]:
        check(errors, token in summary, "executive summary contains figure: " + token)
    check(errors, "No causal attribution is made" in report, "report states no causal attribution")
    check(errors, "No causal claim about financial incentives is supported" in summary, "summary rejects incentive causality")
    check(errors, "does not decide whether a wait of exactly four hours is included" in report, "four-hour boundary ambiguity preserved")
    references = [
        "docs/source_manifest.csv",
        "docs/workbook_inspection_report.md",
        "docs/data_dictionary.md",
        "data/interim/phase4_field_mapping.csv",
        "data/interim/phase4_post_validation.json",
        "docs/phase_5_findings.md",
    ]
    for reference in references:
        check(errors, (ROOT / reference).exists(), "source reference exists: " + reference)


def verify_integrity(errors):
    rows = list(pd.read_csv(MANIFEST).to_dict("records"))
    mismatches = []
    for row in rows:
        path = long_path(RAW / row["file_name"])
        data = open(path, "rb").read()
        digest = hashlib.sha256(data).hexdigest().upper()
        if len(data) != int(row["bytes"]) or digest != str(row["sha256"]).upper():
            mismatches.append(row["file_name"])
    check(errors, len(rows) == 46 and not mismatches, "raw files match manifest: rows=" + str(len(rows)) + " mismatches=" + str(len(mismatches)))
    for name, (size, mtime) in PHASE4_FILES.items():
        stat = os.stat(long_path(ROOT / "data" / "processed" / name))
        check(errors, stat.st_size == size and stat.st_mtime_ns == mtime, "Phase 4 output unchanged: " + name)
    for relative, size in PHASE5_SIZES.items():
        stat = os.stat(long_path(ROOT / relative))
        check(errors, stat.st_size == size, "Phase 5 output size unchanged: " + relative)
    summary = json.loads(read_text(TABLES / "phase5_summary.json"))
    check(errors, summary["raw_or_prepared_files_modified"] == 0, "Phase 5 summary reports no raw/prepared modification")
    check(errors, summary["financial_incentive_variables_available"] == 0, "Phase 5 summary reports no incentive variables")


def main():
    errors = []
    verify_deliverables(errors)
    verify_chart_values(errors)
    verify_report_statements(errors)
    verify_integrity(errors)
    print("FINAL_REVIEW_ERRORS", len(errors))
    print("FINAL_REVIEW_PASS" if not errors else "FINAL_REVIEW_FAIL")
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
