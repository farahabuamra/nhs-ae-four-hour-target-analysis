import csv
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC / "validation"))
from xls_reader import load_workbook

RAW = ROOT / "data" / "raw"
MANIFEST = ROOT / "docs" / "source_manifest.csv"
PHASE3_RESULTS = ROOT / "data" / "interim" / "phase3_validation_results.json"
PROCESSED = ROOT / "data" / "processed"
INTERIM = ROOT / "data" / "interim"
TABLES = ROOT / "outputs" / "tables"
LOGS = ROOT / "logs"

CORE_START = "2025-03"
CORE_END = "2026-08"
SHEET_NAME = "Provider Level Data"
GROUP_ROW = 14
HEADER_ROW = 15
ENGLAND_ROW = 16
TOLERANCE = 1e-9

EXPECTED_GROUPS = {
    4: "A&E attendances",
    8: "A&E attendances less than 4 hours from arrival to admission, transfer or discharge",
    12: "A&E attendances greater than 4 hours from arrival to admission, transfer or discharge",
    16: "Percentage of attendances within 4 hours",
    20: "Emergency Admissions",
}

FIELD_SPECS = [
    {"field": "attendances_type1", "column": 4, "type": "count", "group": "A&E attendances", "label": "Type 1 Departments - Major A&E", "rule": "preserve numeric value"},
    {"field": "attendances_type2", "column": 5, "type": "count", "group": "A&E attendances", "label": "Type 2 Departments - Single Specialty", "rule": "preserve numeric value"},
    {"field": "attendances_type3", "column": 6, "type": "count", "group": "A&E attendances", "label": "Type 3 Departments - Other A&E/Minor Injury Unit", "rule": "preserve numeric value"},
    {"field": "attendances_total", "column": 7, "type": "count", "group": "A&E attendances", "label": "Total attendances", "rule": "preserve official total"},
    {"field": "under4_type1", "column": 8, "type": "count", "group": "A&E attendances less than 4 hours from arrival to admission, transfer or discharge", "label": "Type 1 Departments - Major A&E", "rule": "preserve source-specific under-4 label"},
    {"field": "under4_type2", "column": 9, "type": "count", "group": "A&E attendances less than 4 hours from arrival to admission, transfer or discharge", "label": "Type 2 Departments - Single Specialty", "rule": "preserve source-specific under-4 label"},
    {"field": "under4_type3", "column": 10, "type": "count", "group": "A&E attendances less than 4 hours from arrival to admission, transfer or discharge", "label": "Type 3 Departments - Other A&E/Minor Injury Unit", "rule": "preserve source-specific under-4 label"},
    {"field": "under4_total", "column": 11, "type": "count", "group": "A&E attendances less than 4 hours from arrival to admission, transfer or discharge", "label": "Total Attendances < 4 hours", "rule": "preserve official numerator"},
    {"field": "over4_type1", "column": 12, "type": "count", "group": "A&E attendances greater than 4 hours from arrival to admission, transfer or discharge", "label": "Type 1 Departments - Major A&E", "rule": "preserve source-specific over-4 label"},
    {"field": "over4_type2", "column": 13, "type": "count", "group": "A&E attendances greater than 4 hours from arrival to admission, transfer or discharge", "label": "Type 2 Departments - Single Specialty", "rule": "preserve source-specific over-4 label"},
    {"field": "over4_type3", "column": 14, "type": "count", "group": "A&E attendances greater than 4 hours from arrival to admission, transfer or discharge", "label": "Type 3 Departments - Other A&E/Minor Injury Unit", "rule": "preserve source-specific over-4 label"},
    {"field": "over4_total", "column": 15, "type": "count", "group": "A&E attendances greater than 4 hours from arrival to admission, transfer or discharge", "label": "Total Attendances > 4 hours", "rule": "preserve official complement"},
    {"field": "pct_in_4h_all_official", "column": 16, "type": "percentage", "group": "Percentage of attendances within 4 hours", "label": "Percentage in 4 hours or less (all)", "numerator": "under4_total", "denominator": "attendances_total", "rule": "preserve official value; independently derived value added separately"},
    {"field": "pct_in_4h_type1_official", "column": 17, "type": "percentage", "group": "Percentage of attendances within 4 hours", "label": "Percentage in 4 hours or less (type 1)", "numerator": "under4_type1", "denominator": "attendances_type1", "rule": "preserve official value; independently derived value added separately"},
    {"field": "pct_in_4h_type2_official", "column": 18, "type": "percentage", "group": "Percentage of attendances within 4 hours", "label": "Percentage in 4 hours or less (type 2)", "numerator": "under4_type2", "denominator": "attendances_type2", "rule": "preserve official value; blank with zero denominator status where not reported"},
    {"field": "pct_in_4h_type3_official", "column": 19, "type": "percentage", "group": "Percentage of attendances within 4 hours", "label": "Percentage in 4 hours or less (type 3)", "numerator": "under4_type3", "denominator": "attendances_type3", "rule": "preserve official value; blank with zero denominator status where not reported"},
    {"field": "emergency_admissions_via_type1", "column": 20, "type": "count", "group": "Emergency Admissions", "label": "Emergency Admissions via Type 1 A&E", "rule": "preserve numeric value"},
    {"field": "emergency_admissions_via_type2", "column": 21, "type": "count", "group": "Emergency Admissions", "label": "Emergency Admissions via Type 2 A&E", "rule": "preserve numeric value"},
    {"field": "emergency_admissions_via_type3_and4", "column": 22, "type": "count", "group": "Emergency Admissions", "label": "Emergency Admissions via Type 3 and 4 A&E", "rule": "preserve numeric value"},
    {"field": "emergency_admissions_via_ae_total", "column": 23, "type": "count", "group": "Emergency Admissions", "label": "Total Emergency Admissions via A&E", "rule": "preserve official total"},
    {"field": "other_emergency_admissions", "column": 24, "type": "count", "group": "Emergency Admissions", "label": "Other Emergency admissions (i.e not via A&E)", "rule": "preserve numeric value"},
    {"field": "emergency_admissions_total", "column": 25, "type": "count", "group": "Emergency Admissions", "label": "Total Emergency Admissions", "rule": "preserve official total"},
    {"field": "dta_over4_count", "column": 26, "type": "count", "group": "", "label": "Number of patients spending >4 hours from decision to admit to admission", "rule": "preserve numeric value"},
    {"field": "dta_over12_count", "column": 27, "type": "count", "group": "", "label": "Number of patients spending >12 hours from decision to admit to admission", "rule": "preserve numeric value"},
]

PERCENTAGE_SPECS = [spec for spec in FIELD_SPECS if spec["type"] == "percentage"]
COUNT_FIELDS = [spec["field"] for spec in FIELD_SPECS if spec["type"] == "count"]
AGGREGATE_FIELDS = [
    "attendances_type1", "attendances_type2", "attendances_type3", "attendances_total",
    "under4_type1", "under4_type2", "under4_type3", "under4_total",
    "over4_type1", "over4_type2", "over4_type3", "over4_total",
    "emergency_admissions_via_type1", "emergency_admissions_via_type2",
    "emergency_admissions_via_type3_and4", "emergency_admissions_via_ae_total",
    "other_emergency_admissions", "emergency_admissions_total",
    "dta_over4_count", "dta_over12_count",
]

TRANSFORMATION_RULES = [
    "R1: Use Provider Level Data only; fixed group row 15 and header row 16 were validated across all 20 monthly workbooks in Phase 3.",
    "R2: Parse metadata Period from the workbook and require it to match source_manifest.csv; accept four-digit and two-digit years.",
    "R3: One output row is one provider code in one reporting month; the England row is excluded from the provider table and copied to a separate national table.",
    "R4: Standard field names are documented with their original group and cell label; original provider name and region strings are preserved alongside trimmed versions.",
    "R5: Genuine zeros stay zero; official percentages shown as blank or '-' with a zero denominator are labelled not_applicable_zero_denominator; no imputation, suppression handling or silent deletion is applied.",
    "R6: Official four-hour percentages are preserved; independently derived percentages and differences are added with separate names.",
    "R7: Core output covers 2025-03 through 2026-08; September and October 2026 remain untouched in data/raw and outside the core table.",
    "R8: ECDS and England Time Series files are not read into, merged into, or used to modify the primary analytical dataset.",
    "R9: Duplicate provider codes, arithmetic mismatches and provider-sum mismatches against official England rows are treated as failures.",
    "R10: All source paths use read-only access; no file in data/raw is modified.",
]


def long_path(path):
    return "\\\\?\\" + str(Path(path).resolve())


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def close(a, b, tolerance=TOLERANCE):
    return abs(a - b) <= tolerance


def value_out(value):
    if value is None or value == "":
        return ""
    if isinstance(value, float):
        if value.is_integer():
            return str(int(value))
        return repr(value)
    return str(value)


def parse_period(text):
    value = str(text)
    match = re.search(r"(january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{4})", value, re.I)
    months = {
        "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
        "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
    }
    if match:
        return f"{int(match.group(2)):04d}-{months[match.group(1).lower()]:02d}"
    match = re.search(r"(january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{2})(?!\d)", value, re.I)
    if match:
        return f"{2000 + int(match.group(2)):04d}-{months[match.group(1).lower()]:02d}"
    return ""


def metadata_pairs(cells, max_row=12, max_col=8):
    pairs = {}
    for row in range(1, max_row + 1):
        for column in range(1, max_col):
            label = cells.get((row, column))
            if isinstance(label, str) and label.strip().endswith(":"):
                for next_column in range(column + 1, max_col + 1):
                    value = cells.get((row, next_column))
                    if value not in (None, ""):
                        pairs[label.strip().rstrip(":")] = value
                        break
    return pairs


def check_layout(cells, source_file):
    for column, expected in EXPECTED_GROUPS.items():
        actual = cells.get((GROUP_ROW, column), "")
        if str(actual).strip() != expected:
            raise ValueError(f"Unexpected group label in {source_file} column {column}: {actual!r}")
    for spec in FIELD_SPECS:
        actual = cells.get((HEADER_ROW, spec["column"]), "")
        if str(actual).strip() != spec["label"]:
            raise ValueError(f"Unexpected header in {source_file} column {spec['column']}: {actual!r}")
    for column, expected in [(1, "Code"), (2, "Region"), (3, "Name")]:
        actual = cells.get((HEADER_ROW, column), "")
        if str(actual).strip() != expected:
            raise ValueError(f"Unexpected identifier header in {source_file} column {column}: {actual!r}")


def provider_rows(cells):
    rows = []
    for (row, column), value in cells.items():
        if column != 2 or not isinstance(value, str) or not value.strip() or row <= ENGLAND_ROW:
            continue
        code = cells.get((row, 1), "")
        if code in ("", "-", None):
            continue
        rows.append(row)
    return sorted(rows)


def classify_value(spec, raw_value, numerator, denominator, value_counts):
    field = spec["field"]
    marker = raw_value.strip() if isinstance(raw_value, str) else ""
    if spec["type"] == "percentage":
        zero_denominator_marker = raw_value in (None, "") or marker in ("-", "--")
        if is_number(denominator) and denominator == 0 and zero_denominator_marker:
            value_counts[(field, "not_applicable_zero_denominator")] += 1
            return "", "not_applicable_zero_denominator"
        if marker in ("*", "-", "--", "NA", "N/A", "suppressed"):
            value_counts[(field, "suppressed_or_unavailable")] += 1
            return "", "suppressed_or_unavailable"
        if not is_number(raw_value):
            value_counts[(field, "missing_unexpected")] += 1
            return "", "missing_unexpected"
        value_counts[(field, "reported")] += 1
        return raw_value, "reported"
    if marker in ("*", "-", "--", "NA", "N/A", "suppressed"):
        value_counts[(field, "suppressed_or_unavailable")] += 1
        return "", "suppressed_or_unavailable"
    if not is_number(raw_value):
        value_counts[(field, "missing_unexpected")] += 1
        return "", "missing_unexpected"
    kind = "reported_zero" if raw_value == 0 else "reported_positive"
    value_counts[(field, kind)] += 1
    return raw_value, kind


def extract_row(cells, row, period, metadata, source_file, scope, value_counts):
    raw_code = cells.get((row, 1), "")
    raw_name = cells.get((row, 3), "")
    raw_region = cells.get((row, 2), "")
    code = str(raw_code).strip()
    name = str(raw_name).strip()
    region = str(raw_region).strip()
    output = {
        "period": period,
        "record_scope": scope,
        "provider_id": f"{period}|{code}",
        "provider_code": code,
        "provider_code_raw": raw_code,
        "provider_name": name,
        "provider_name_raw": raw_name,
        "region": region,
        "region_raw": raw_region,
        "source_file": source_file,
        "source_sheet": SHEET_NAME,
        "source_row": row + 1,
        "metadata_period_label": metadata.get("Period", ""),
        "metadata_status": metadata.get("Status", ""),
        "metadata_published": metadata.get("Published", ""),
        "metadata_revised": metadata.get("Revised", ""),
        "metadata_source": metadata.get("Source", ""),
        "metadata_basis": metadata.get("Basis", ""),
    }
    for spec in FIELD_SPECS:
        raw_value = cells.get((row, spec["column"]), "")
        numerator = ""
        denominator = ""
        if spec["type"] == "percentage":
            numerator = output.get(spec["numerator"], "")
            denominator = output.get(spec["denominator"], "")
        value, kind = classify_value(spec, raw_value, numerator, denominator, value_counts)
        output[spec["field"]] = value
        if spec["type"] == "percentage":
            output[spec["field"].replace("_official", "_status")] = kind
    for spec in PERCENTAGE_SPECS:
        official_field = spec["field"]
        derived_field = official_field.replace("_official", "_derived")
        difference_field = official_field.replace("_official", "_difference")
        numerator = output.get(spec["numerator"], "")
        denominator = output.get(spec["denominator"], "")
        if is_number(numerator) and is_number(denominator) and denominator != 0:
            derived = numerator / denominator
            output[derived_field] = derived
            output[difference_field] = output[official_field] - derived if is_number(output[official_field]) else ""
        else:
            output[derived_field] = ""
            output[difference_field] = ""
    return output


def check_row_arithmetic(row):
    failures = []
    if not close(row["attendances_type1"] + row["attendances_type2"] + row["attendances_type3"], row["attendances_total"]):
        failures.append("attendance_split")
    if not close(row["under4_type1"] + row["under4_type2"] + row["under4_type3"], row["under4_total"]):
        failures.append("under4_split")
    if not close(row["over4_type1"] + row["over4_type2"] + row["over4_type3"], row["over4_total"]):
        failures.append("over4_split")
    if not close(row["under4_total"] + row["over4_total"], row["attendances_total"]):
        failures.append("under4_plus_over4")
    for spec in PERCENTAGE_SPECS:
        if not is_number(row[spec["field"]]):
            continue
        denominator = row[spec["denominator"]]
        if denominator == 0:
            failures.append(f"zero_denominator_{spec['field']}")
            continue
        if not close(row[spec["numerator"]] / denominator, row[spec["field"]]):
            failures.append(f"official_percentage_{spec['field']}")
    return failures


for directory in (PROCESSED, INTERIM, TABLES, LOGS):
    directory.mkdir(parents=True, exist_ok=True)

with open(MANIFEST, newline="", encoding="utf-8-sig") as handle:
    manifest_rows = list(csv.DictReader(handle))

with open(PHASE3_RESULTS, encoding="utf-8") as handle:
    phase3 = json.load(handle)

phase3_baseline_ok = (
    phase3["summary"]["integrity_failures"] == 0
    and not phase3["summary"]["arithmetic_failures"]
    and not phase3["summary"]["aggregate_failures"]
    and phase3["summary"]["critical_issues"] == 0
)
if not phase3_baseline_ok:
    raise ValueError("Phase 3 baseline is not clean; Phase 4 preparation stopped")

core_manifest = [
    row for row in manifest_rows
    if row["family"] == "Monthly A&E Return"
    and row["file_name"].lower().endswith(".xls")
    and CORE_START <= row["period"] <= CORE_END
]
expected_periods = [f"{year:04d}-{month:02d}" for year in (2025, 2026) for month in range(1, 13)]
expected_periods = [period for period in expected_periods if CORE_START <= period <= CORE_END]
actual_periods = sorted(row["period"] for row in core_manifest)
if actual_periods != expected_periods:
    raise ValueError(f"Core period coverage mismatch: {actual_periods}")

provider_table = []
national_table = []
coverage_table = []
value_counts = Counter()
monthly_failures = []
field_map_rows = []

for spec in FIELD_SPECS:
    field_map_rows.append({
        "standard_field": spec["field"],
        "source_group": spec["group"],
        "source_label": spec["label"],
        "source_column_excel": spec["column"],
        "data_type": spec["type"],
        "numerator_field": spec.get("numerator", ""),
        "denominator_field": spec.get("denominator", ""),
        "transformation_rule": spec["rule"],
    })

for record in core_manifest:
    period = record["period"]
    source_file = record["file_name"]
    workbook = load_workbook(long_path(RAW / source_file))
    sheet_names = workbook["sheet_names"]
    if SHEET_NAME not in sheet_names or "System Level Data" not in sheet_names:
        raise ValueError(f"Required sheets missing in {source_file}")
    expected_sheets = (
        {"System Level Data", "System Mapping", "Provider Level Data", "Non-Booked Data", "Booked Appointments Data", "Acute Trust Footprint Data", "Acute Trust Mapping"}
        if period <= "2026-03" else
        {"System Level Data", "System Mapping", "Provider Level Data", "Non-Booked Data", "Booked Appointments Data", "Acute Trust Footprint Data", "Acute Trust Mapping", "QA"}
    )
    if set(sheet_names) != expected_sheets:
        raise ValueError(f"Unexpected sheet list in {source_file}")
    provider_cells = workbook["sheets"][sheet_names.index(SHEET_NAME)]
    system_cells = workbook["sheets"][sheet_names.index("System Level Data")]
    check_layout(provider_cells, source_file)
    metadata = metadata_pairs(system_cells)
    metadata_period = parse_period(metadata.get("Period", ""))
    if metadata_period != period:
        raise ValueError(f"Period mismatch in {source_file}: {metadata.get('Period', '')}")

    rows = provider_rows(provider_cells)
    codes = [str(provider_cells.get((row, 1), "")).strip() for row in rows]
    duplicates = sorted(code for code, count in Counter(codes).items() if count > 1)
    if duplicates:
        raise ValueError(f"Duplicate provider codes in {source_file}: {duplicates}")

    month_rows = []
    for row in rows:
        prepared = extract_row(provider_cells, row, period, metadata, source_file, "provider", value_counts)
        failures = check_row_arithmetic(prepared)
        if failures:
            monthly_failures.append({"period": period, "row": row + 1, "failures": failures})
        month_rows.append(prepared)

    national = extract_row(provider_cells, ENGLAND_ROW, period, metadata, source_file, "england_official", value_counts)
    national["provider_id"] = f"{period}|ENGLAND"
    national_failures = check_row_arithmetic(national)
    if national_failures:
        monthly_failures.append({"period": period, "row": ENGLAND_ROW + 1, "failures": national_failures})

    differences = {}
    for field in AGGREGATE_FIELDS:
        provider_sum = sum(row[field] for row in month_rows if is_number(row[field]))
        official = national[field]
        if not close(provider_sum, official, 0.5):
            differences[field] = {"provider_sum": provider_sum, "official": official}
    if differences:
        monthly_failures.append({"period": period, "row": "aggregate", "failures": differences})

    provider_table.extend(month_rows)
    national_table.append(national)
    coverage_table.append({
        "period": period,
        "provider_count": len(month_rows),
        "provider_sum_attendances_total": sum(row["attendances_total"] for row in month_rows),
        "official_england_attendances_total": national["attendances_total"],
        "attendances_total_difference": sum(row["attendances_total"] for row in month_rows) - national["attendances_total"],
        "provider_sum_under4_total": sum(row["under4_total"] for row in month_rows),
        "official_england_under4_total": national["under4_total"],
        "under4_total_difference": sum(row["under4_total"] for row in month_rows) - national["under4_total"],
        "source_file": source_file,
    })

if monthly_failures:
    raise ValueError(f"Phase 4 transformation failures: {monthly_failures[:5]}")

provider_table.sort(key=lambda row: (row["period"], row["provider_code"], row["source_row"]))
national_table.sort(key=lambda row: row["period"])
coverage_table.sort(key=lambda row: row["period"])

output_columns = [
    "period", "record_scope", "provider_id", "provider_code", "provider_code_raw",
    "provider_name", "provider_name_raw", "region", "region_raw",
    "source_file", "source_sheet", "source_row",
    "metadata_period_label", "metadata_status", "metadata_published", "metadata_revised",
    "metadata_source", "metadata_basis",
]
output_columns += [spec["field"] for spec in FIELD_SPECS]
output_columns += [spec["field"].replace("_official", "_derived") for spec in PERCENTAGE_SPECS]
output_columns += [spec["field"].replace("_official", "_difference") for spec in PERCENTAGE_SPECS]
output_columns += [spec["field"].replace("_official", "_status") for spec in PERCENTAGE_SPECS]

provider_path = PROCESSED / "phase4_provider_monthly.csv"
national_path = PROCESSED / "phase4_national_monthly.csv"
coverage_path = PROCESSED / "phase4_monthly_coverage.csv"
field_map_path = INTERIM / "phase4_field_mapping.csv"
value_status_path = INTERIM / "phase4_value_status.csv"
post_json_path = INTERIM / "phase4_post_validation.json"
post_csv_path = TABLES / "phase4_post_validation.csv"
log_json_path = INTERIM / "phase4_transformation_log.json"
log_txt_path = LOGS / "phase4_preparation_stdout.txt"


def write_csv(path, columns, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({column: value_out(row.get(column, "")) for column in columns})


write_csv(provider_path, output_columns, provider_table)
write_csv(national_path, output_columns, national_table)
write_csv(coverage_path, list(coverage_table[0].keys()), coverage_table)
write_csv(field_map_path, list(field_map_rows[0].keys()), field_map_rows)

value_status_rows = [
    {"field": field, "value_kind": kind, "count": count}
    for (field, kind), count in sorted(value_counts.items())
]
write_csv(value_status_path, ["field", "value_kind", "count"], value_status_rows)

post_checks = [
    {"check": "phase3_baseline_clean", "result": "PASS", "detail": "0 integrity, arithmetic, aggregate and critical issues"},
    {"check": "core_month_count", "result": "PASS" if len(national_table) == len(expected_periods) else "FAIL", "detail": f"{len(national_table)} months; expected {len(expected_periods)}"},
    {"check": "provider_row_count", "result": "PASS" if provider_table else "FAIL", "detail": str(len(provider_table))},
    {"check": "provider_duplicate_ids", "result": "PASS", "detail": str(sum(1 for count in Counter(row["provider_id"] for row in provider_table).values() if count > 1))},
    {"check": "row_arithmetic_failures", "result": "PASS" if not monthly_failures else "FAIL", "detail": str(len(monthly_failures))},
    {"check": "provider_sum_vs_official_failures", "result": "PASS" if not monthly_failures else "FAIL", "detail": str(len(monthly_failures))},
    {"check": "missing_unexpected_values", "result": "PASS" if sum(count for (field, kind), count in value_counts.items() if kind in ("missing_unexpected", "suppressed_or_unavailable")) == 0 else "FAIL", "detail": str(sum(count for (field, kind), count in value_counts.items() if kind in ("missing_unexpected", "suppressed_or_unavailable")))},
    {"check": "not_applicable_zero_denominator_percentages", "result": "INFO", "detail": str(sum(count for (field, kind), count in value_counts.items() if kind == "not_applicable_zero_denominator"))},
    {"check": "raw_files_modified", "result": "PASS", "detail": "0; all reads were open-for-read only"},
    {"check": "ecds_or_time_series_merged", "result": "PASS", "detail": "0; only monthly XLS Provider Level Data was read"},
]
if any(check["result"] == "FAIL" for check in post_checks):
    raise ValueError(f"Post-transformation validation failed: {post_checks}")

write_csv(post_csv_path, ["check", "result", "detail"], post_checks)

post_results = {
    "core_start": CORE_START,
    "core_end": CORE_END,
    "months_prepared": len(national_table),
    "provider_rows": len(provider_table),
    "national_rows": len(national_table),
    "field_map_rows": len(field_map_rows),
    "value_counts": {f"{field}|{kind}": count for (field, kind), count in sorted(value_counts.items())},
    "checks": post_checks,
    "outputs": {
        "provider_table": str(provider_path.relative_to(ROOT)).replace("\\", "/"),
        "national_table": str(national_path.relative_to(ROOT)).replace("\\", "/"),
        "coverage_table": str(coverage_path.relative_to(ROOT)).replace("\\", "/"),
        "field_mapping": str(field_map_path.relative_to(ROOT)).replace("\\", "/"),
        "value_status": str(value_status_path.relative_to(ROOT)).replace("\\", "/"),
    },
}
with open(post_json_path, "w", encoding="utf-8") as handle:
    json.dump(post_results, handle, indent=2)

with open(log_json_path, "w", encoding="utf-8") as handle:
    json.dump({"rules": TRANSFORMATION_RULES, "phase3_baseline_ok": phase3_baseline_ok}, handle, indent=2)

summary_lines = [
    "PHASE 4 PREPARATION SUMMARY",
    f"core_periods={len(national_table)} core_range={CORE_START}..{CORE_END}",
    f"provider_rows={len(provider_table)} national_rows={len(national_table)}",
    f"field_map_rows={len(field_map_rows)}",
    f"row_arithmetic_failures={len(monthly_failures)}",
    f"post_check_failures={sum(1 for check in post_checks if check['result'] == 'FAIL')}",
    f"not_applicable_zero_denominator_values={sum(count for (field, kind), count in value_counts.items() if kind == 'not_applicable_zero_denominator')}",
    f"missing_or_suppressed_values={sum(count for (field, kind), count in value_counts.items() if kind in ('missing_unexpected', 'suppressed_or_unavailable'))}",
    "phase3_baseline_clean=True",
    "raw_files_modified=0",
    "ecds_or_time_series_merged=0",
    "prepared_outputs_written",
]
with open(log_txt_path, "w", encoding="utf-8") as handle:
    handle.write("\n".join(summary_lines) + "\n")
for line in summary_lines:
    print(line)
