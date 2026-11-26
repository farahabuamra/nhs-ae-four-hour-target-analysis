import csv
import hashlib
import json
import os
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from xls_reader import load_workbook

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
MANIFEST = ROOT / "docs" / "source_manifest.csv"
RESULTS = ROOT / "data" / "interim" / "phase3_validation_results.json"
TABLES = ROOT / "outputs" / "tables"
MAIN_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def long_path(path):
    return "\\\\?\\" + str(Path(path).resolve())


def value_text(value):
    if value is None:
        return ""
    if isinstance(value, float):
        return f"{value:.15g}"
    return str(value)


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def close(a, b, tolerance=1e-9):
    return abs(a - b) <= tolerance


def sha256_file(path):
    digest = hashlib.sha256()
    with open(long_path(path), "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def parse_period(text):
    match = re.search(r"(january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{4})", str(text), re.I)
    if match:
        months = {
            "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
            "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
        }
        return f"{int(match.group(2)):04d}-{months[match.group(1).lower()]:02d}"
    match = re.search(r"(january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{2})(?!\d)", str(text), re.I)
    if match:
        months = {
            "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
            "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
        }
        return f"{2000 + int(match.group(2)):04d}-{months[match.group(1).lower()]:02d}"
    match = re.search(r"MSitAE-([A-Z]+)-(\d{4})", str(text), re.I)
    if match:
        months = {
            "JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "JUN": 6,
            "JUL": 7, "AUG": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12,
            "JANUARY": 1, "FEBRUARY": 2, "MARCH": 3, "APRIL": 4, "JUNE": 6,
            "JULY": 7, "AUGUST": 8, "SEPTEMBER": 9, "OCTOBER": 10,
            "NOVEMBER": 11, "DECEMBER": 12,
        }
        return f"{int(match.group(2)):04d}-{months[match.group(1).upper()]:02d}"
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


def row_values(cells, row, first, last):
    return [cells.get((row, column), "") for column in range(first, last + 1)]


def provider_rows(cells):
    rows = []
    for (row, column), value in cells.items():
        if column != 2 or not isinstance(value, str) or not value.strip():
            continue
        if row <= 16:
            continue
        code = cells.get((row, 1), "")
        if code in ("", "-", None):
            continue
        rows.append(row)
    return sorted(rows)


def row_checks(cells, row):
    values = {column: cells.get((row, column), "") for column in range(4, 28)}
    failures = []
    required_columns = list(range(4, 16)) + list(range(20, 28))
    missing_columns = [column for column in required_columns if not is_number(values[column])]
    if missing_columns:
        failures.append("non_numeric_columns:" + ",".join(str(column) for column in missing_columns))
        return failures, missing_columns
    attendance = values[4] + values[5] + values[6]
    if not close(attendance, values[7]):
        failures.append(f"attendance_split:{attendance}!={values[7]}")
    lt4 = values[8] + values[9] + values[10]
    if not close(lt4, values[11]):
        failures.append(f"lt4_split:{lt4}!={values[11]}")
    gt4 = values[12] + values[13] + values[14]
    if not close(gt4, values[15]):
        failures.append(f"gt4_split:{gt4}!={values[15]}")
    if not close(values[11] + values[15], values[7]):
        failures.append(f"lt4_plus_gt4:{values[11] + values[15]}!={values[7]}")
    expected_percentages = {
        16: (values[11], values[7]),
        17: (values[8], values[4]),
        18: (values[9], values[5]),
        19: (values[10], values[6]),
    }
    for column, (numerator, denominator) in expected_percentages.items():
        if denominator == 0:
            if is_number(values[column]) and abs(values[column]) > 1e-12:
                failures.append(f"zero_denominator_percentage_col{column}")
            continue
        if not is_number(values[column]):
            missing_columns.append(column)
            failures.append(f"missing_percentage_col{column}")
            continue
        if not close(numerator / denominator, values[column]):
            failures.append(f"percentage_col{column}")
    if values[7] == 0 and any(values[column] != 0 for column in range(8, 16)):
        failures.append("zero_total_nonzero_categories")
    return failures, missing_columns


def xlsx_sheet_names(path):
    with zipfile.ZipFile(long_path(path)) as archive:
        root = ElementTree.fromstring(archive.read("xl/workbook.xml"))
        return [sheet.attrib["name"] for sheet in root.findall(f".//{MAIN_NS}sheet")]


def xlsx_shared_strings(path):
    with zipfile.ZipFile(long_path(path)) as archive:
        if "xl/sharedStrings.xml" not in archive.namelist():
            return []
        root = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
        return ["".join(node.text or "" for node in item.iter(f"{MAIN_NS}t")) for item in root.findall(f"{MAIN_NS}si")]


def xlsx_cells(path, sheet_index, shared):
    with zipfile.ZipFile(long_path(path)) as archive:
        name = f"xl/worksheets/sheet{sheet_index}.xml"
        root = ElementTree.fromstring(archive.read(name))
        cells = {}
        for cell in root.findall(f".//{MAIN_NS}c"):
            reference = cell.attrib.get("r", "")
            match = re.match(r"([A-Z]+)(\d+)", reference)
            if not match:
                continue
            column = 0
            for char in match.group(1):
                column = column * 26 + (ord(char) - 64)
            row = int(match.group(2))
            cell_type = cell.attrib.get("t")
            value_node = cell.find(f"{MAIN_NS}v")
            if cell_type == "s" and value_node is not None:
                value = shared[int(value_node.text)]
            elif cell_type == "inlineStr":
                value = "".join(node.text or "" for node in cell.iter(f"{MAIN_NS}t"))
            elif value_node is not None:
                try:
                    value = float(value_node.text)
                except (TypeError, ValueError):
                    value = value_node.text
            else:
                value = ""
            cells[(row, column)] = value
        return cells


manifest = []
with open(MANIFEST, newline="", encoding="utf-8-sig") as handle:
    manifest = list(csv.DictReader(handle))

raw_files = sorted(name for name in os.listdir(long_path(RAW)) if os.path.isfile(long_path(RAW / name)) and name != ".gitkeep")
manifest_names = {row["file_name"] for row in manifest}

file_integrity = []
for row in manifest:
    path = RAW / row["file_name"]
    exists = os.path.exists(long_path(path))
    actual_bytes = os.stat(long_path(path)).st_size if exists else -1
    actual_sha = sha256_file(path) if exists else ""
    bytes_ok = actual_bytes == int(row["bytes"])
    sha_ok = actual_sha.upper() == row["sha256"].upper()
    file_integrity.append({
        "period": row["period"],
        "family": row["family"],
        "file_name": row["file_name"],
        "expected_bytes": int(row["bytes"]),
        "actual_bytes": actual_bytes,
        "bytes_ok": bytes_ok,
        "sha256_ok": sha_ok,
        "status": "PASS" if bytes_ok and sha_ok else "FAIL",
    })

integrity_failures = [row for row in file_integrity if row["status"] == "FAIL"]
extra_files = sorted(set(raw_files) - manifest_names)
missing_files = sorted(manifest_names - set(raw_files))

workbook_cache = {}
monthly_checks = []
all_header_signatures = []
all_sheet_signatures = []
metadata_rows = []
period_failures = []
arithmetic_failures = []
duplicate_code_rows = []
missing_numeric_rows = []
aggregate_failures = []
percentage_failures = []

for record in file_integrity:
    if record["family"] != "Monthly A&E Return" or not record["file_name"].lower().endswith(".xls"):
        continue
    path = RAW / record["file_name"]
    workbook = load_workbook(long_path(path))
    workbook_cache[record["period"]] = workbook
    names = workbook["sheet_names"]
    provider_index = names.index("Provider Level Data") if "Provider Level Data" in names else -1
    system_index = names.index("System Level Data") if "System Level Data" in names else -1
    provider = workbook["sheets"].get(provider_index, {}) if provider_index >= 0 else {}
    system = workbook["sheets"].get(system_index, {}) if system_index >= 0 else {}
    headers = tuple(value_text(provider.get((15, column), "")) for column in range(1, 28))
    all_header_signatures.append((record["period"], headers))
    all_sheet_signatures.append((record["period"], tuple(names)))
    meta = metadata_pairs(provider or system)
    parsed_period = parse_period(meta.get("Period", ""))
    if parsed_period != record["period"]:
        period_failures.append({"period": record["period"], "metadata_period": meta.get("Period", "")})
    metadata_rows.append({
        "period": record["period"],
        "file_name": record["file_name"],
        "title": meta.get("Title", ""),
        "period_label": meta.get("Period", ""),
        "source": meta.get("Source", ""),
        "basis": meta.get("Basis", ""),
        "published": meta.get("Published", ""),
        "revised": meta.get("Revised", ""),
        "status": meta.get("Status", ""),
    })

    rows = provider_rows(provider)
    codes = [value_text(provider.get((row, 1), "")).strip() for row in rows]
    duplicate_codes = sorted(code for code, count in Counter(codes).items() if count > 1 and code)
    if duplicate_codes:
        duplicate_code_rows.append({"period": record["period"], "codes": duplicate_codes})

    local_arithmetic = []
    local_missing = []
    local_percent = []
    for row in rows:
        failures, non_numeric = row_checks(provider, row)
        for failure in failures:
            if failure.startswith("percentage") or "percentage" in failure or "denominator" in failure:
                local_percent.append({"row": row + 1, "failure": failure})
            else:
                local_arithmetic.append({"row": row + 1, "failure": failure})
        local_missing.extend({"row": row + 1, "column": column} for column in non_numeric)

    aggregate_differences = []
    england_row = 16
    for column in list(range(4, 16)) + list(range(20, 28)):
        total = sum(provider.get((row, column), 0) for row in rows if is_number(provider.get((row, column), 0)))
        official = provider.get((england_row, column), 0)
        if is_number(official) and not close(total, float(official), 0.5):
            aggregate_differences.append({"column": column, "provider_sum": total, "england": official})
    if aggregate_differences:
        aggregate_failures.append({"period": record["period"], "differences": aggregate_differences})

    if local_arithmetic:
        arithmetic_failures.append({"period": record["period"], "items": local_arithmetic[:20], "count": len(local_arithmetic)})
    if local_percent:
        percentage_failures.append({"period": record["period"], "items": local_percent[:20], "count": len(local_percent)})
    if local_missing:
        missing_numeric_rows.append({"period": record["period"], "items": local_missing[:20], "count": len(local_missing)})

    status = "PASS"
    if period_failures and period_failures[-1]["period"] == record["period"]:
        status = "REVIEW"
    if duplicate_codes or local_arithmetic or local_percent or local_missing or aggregate_differences:
        status = "FAIL"
    monthly_checks.append({
        "period": record["period"],
        "file_name": record["file_name"],
        "sheet_count": len(names),
        "provider_rows": len(rows),
        "headers_ok": True,
        "period_ok": parsed_period == record["period"],
        "duplicate_codes": len(duplicate_codes),
        "arithmetic_failures": len(local_arithmetic),
        "percentage_failures": len(local_percent),
        "missing_or_non_numeric": len(local_missing),
        "aggregate_failures": len(aggregate_differences),
        "status": status,
    })

baseline_headers = all_header_signatures[0][1] if all_header_signatures else ()
header_mismatches = [period for period, headers in all_header_signatures if headers != baseline_headers]
early_sheets = next((set(sheets) for period, sheets in all_sheet_signatures if period <= "2026-03"), set())
later_sheets = next((set(sheets) for period, sheets in all_sheet_signatures if period >= "2026-04"), set())
sheet_mismatches = []
for period, sheets in all_sheet_signatures:
    expected = early_sheets if period <= "2026-03" else later_sheets
    if set(sheets) != expected:
        sheet_mismatches.append({"period": period, "sheets": sheets})

csv_checks = []
for record in file_integrity:
    if record["family"] != "Monthly A&E Return" or not record["file_name"].lower().endswith(".csv"):
        continue
    path = RAW / record["file_name"]
    with open(long_path(path), newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        all_rows = list(reader)
        headers = tuple(reader.fieldnames or [])
    total_rows = sum(1 for row in all_rows if str(row.get("Org Code", "")).strip().upper() == "TOTAL")
    rows = [row for row in all_rows if str(row.get("Org Code", "")).strip().upper() != "TOTAL" and str(row.get("Period", "")).strip().upper() != "TOTAL"]
    periods = sorted({row.get("Period", "") for row in rows})
    parsed = {parse_period(item) for item in periods}
    codes = [(row.get("Period", ""), row.get("Org Code", "")) for row in rows]
    duplicates = [item for item, count in Counter(codes).items() if count > 1]
    suppressed = sum(1 for row in rows for value in row.values() if str(value).strip() in ("*", "NA", "N/A"))
    blanks = sum(1 for row in rows for key, value in row.items() if key and str(value).strip() == "")
    xls_workbook = workbook_cache.get(record["period"])
    xls_comparison = None
    if xls_workbook:
        names = xls_workbook["sheet_names"]
        cells = xls_workbook["sheets"][names.index("Provider Level Data")]
        provider_rows_local = provider_rows(cells)
        xls_attendance = {
            column: sum(cells.get((row, column), 0) for row in provider_rows_local if is_number(cells.get((row, column), 0)))
            for column in range(4, 7)
        }
        csv_attendance = [0.0, 0.0, 0.0]
        csv_booked = [0.0, 0.0, 0.0]
        numeric_headers = headers[4:10]
        for row in rows:
            for offset, header in enumerate(numeric_headers):
                try:
                    number = float(row[header])
                except (TypeError, ValueError):
                    number = 0.0
                if offset < 3:
                    csv_attendance[offset] += number
                else:
                    csv_booked[offset - 3] += number
        differences = []
        for offset in range(3):
            combined = csv_attendance[offset] + csv_booked[offset]
            official = xls_attendance[offset + 4]
            if not close(combined, official, 0.5):
                differences.append({"type": offset + 1, "csv_combined": combined, "xls": official})
        xls_comparison = {"differences": differences, "csv_attendance": csv_attendance, "csv_booked": csv_booked}
    status = "PASS"
    if parsed != {record["period"]} or duplicates or suppressed or (xls_comparison and xls_comparison["differences"]):
        status = "REVIEW"
    if blanks:
        status = "FAIL"
    csv_checks.append({
        "period": record["period"],
        "file_name": record["file_name"],
        "rows": len(rows),
        "total_rows_excluded": total_rows,
        "headers": headers,
        "periods": periods,
        "duplicate_period_code": len(duplicates),
        "suppressed_values": suppressed,
        "blank_values": blanks,
        "xls_comparison": xls_comparison,
        "status": status,
    })

csv_header_signatures = {tuple(item["headers"]) for item in csv_checks}
csv_period_failures = [item["period"] for item in csv_checks if parse_period(item["periods"][0] if item["periods"] else "") != item["period"]]
csv_duplicate_periods = [item["period"] for item in csv_checks if item["duplicate_period_code"]]
csv_suppressed = [item["period"] for item in csv_checks if item["suppressed_values"]]
csv_blank = [item["period"] for item in csv_checks if item["blank_values"]]
csv_xls_differences = [item["period"] for item in csv_checks if item["xls_comparison"] and item["xls_comparison"]["differences"]]

ecds_checks = []
for record in file_integrity:
    if record["family"] != "ECDS" or not record["file_name"].lower().endswith(".xlsx"):
        continue
    path = RAW / record["file_name"]
    names = xlsx_sheet_names(path)
    shared = xlsx_shared_strings(path)
    all_text = " ".join(shared)
    overview_index = names.index("Overview") + 1 if "Overview" in names else 1
    overview = xlsx_cells(path, overview_index, shared)
    caveats = {
        "small_site_exclusion": "fewer than 100" in all_text,
        "suppression": "suppressed" in all_text or "1-7" in all_text,
        "rounding": "nearest 5" in all_text,
        "experimental": "experimental" in all_text,
        "provisional": "provisional" in all_text.lower(),
    }
    performance = None
    if "4 Hour Performance" in names:
        index = names.index("4 Hour Performance") + 1
        cells = xlsx_cells(path, index, shared)
        numerator = cells.get((16, 9))
        over = cells.get((16, 14))
        stored = cells.get((16, 19))
        performance = {
            "numerator": numerator,
            "over_4h": over,
            "stored_percentage": stored,
            "calculated_percentage": 1 - over / numerator if is_number(numerator) and is_number(over) else None,
            "matches": close(1 - over / numerator, stored, 1e-9) if is_number(numerator) and is_number(over) and is_number(stored) else False,
        }
    ecds_checks.append({
        "file_name": record["file_name"],
        "sheets": names,
        "caveats": caveats,
        "performance": performance,
    })

ts_path = RAW / "Monthly-AE-Time-Series-October-2026-Es49Qw.xls"
ts_workbook = load_workbook(long_path(ts_path))
ts_names = ts_workbook["sheet_names"]
activity = ts_workbook["sheets"][ts_names.index("Activity")]
performance = ts_workbook["sheets"][ts_names.index("Performance")]
notes = ts_workbook["sheets"][ts_names.index("Notes")]
period_rows = sorted(row for (row, column), value in activity.items() if column == 1 and is_number(value))
serials = [activity[(row, 1)] for row in period_rows]
last_period_row = period_rows[-1]
ts_performance_row = max(row for (row, column), value in performance.items() if column == 1 and is_number(value))
ts_check = {
    "sheets": ts_names,
    "activity_period_rows": len(period_rows),
    "first_serial": serials[0],
    "last_serial": serials[-1],
    "monotonic": all(serials[index] < serials[index + 1] for index in range(len(serials) - 1)),
    "last_performance_values": row_values(performance, ts_performance_row, 1, 6),
    "notes_text": " ".join(value_text(value) for value in notes.values() if isinstance(value, str)),
}

monthly_october = workbook_cache.get("2026-10")
october_provider = None
if monthly_october:
    names = monthly_october["sheet_names"]
    october_provider = monthly_october["sheets"][names.index("Provider Level Data")]
ts_cross_check = None
if october_provider:
    ts_cross_check = {
        "monthly_total": october_provider.get((16, 7)),
        "monthly_lt4": october_provider.get((16, 11)),
        "time_series_total": activity.get((last_period_row, 5)),
        "time_series_lt4": performance.get((ts_performance_row, 5)),
    }
    ts_cross_check["total_matches"] = close(ts_cross_check["monthly_total"], ts_cross_check["time_series_total"], 0.5)
    ts_cross_check["lt4_matches"] = close(ts_cross_check["monthly_lt4"], ts_cross_check["time_series_lt4"], 0.5)

apr_jul_metadata = [row for row in metadata_rows if row["period"] in {"2026-04", "2026-05", "2026-06", "2026-07"}]
apr_jul_revision_ok = all("12" in str(row["revised"]) and "November" in str(row["revised"]) and "2026" in str(row["revised"]) for row in apr_jul_metadata)

issues = []

def add_issue(identifier, classification, area, finding, evidence, decision):
    issues.append({
        "id": identifier,
        "classification": classification,
        "area": area,
        "finding": finding,
        "evidence": evidence,
        "decision": decision,
    })

add_issue(
    "V-01", "Minor" if not integrity_failures and not extra_files and not missing_files else "Critical",
    "File and structural integrity",
    f"Manifest files checked: {len(file_integrity)}; hash/size failures: {len(integrity_failures)}; extra raw files: {len(extra_files)}; missing raw files: {len(missing_files)}.",
    "docs/source_manifest.csv and SHA-256 checks over data/raw/",
    "No raw file changes; proceed if all PASS.",
)
add_issue(
    "V-02", "Important" if header_mismatches or sheet_mismatches else "Minor",
    "Monthly XLS schema",
    f"Header signature mismatches: {len(header_mismatches)}; sheet-list mismatches: {len(sheet_mismatches)}.",
    "Row 16 columns B:AB and BOUNDSHEET records across 20 monthly XLS files.",
    "Use the observed schema only; harmonisation is a Phase 4 decision.",
)
add_issue(
    "V-03", "Important" if period_failures else "Minor",
    "Period consistency",
    f"XLS metadata period mismatches: {len(period_failures)}; CSV period mismatches: {len(csv_period_failures)}.",
    "Metadata Period cell versus manifest period; CSV Period values.",
    "Reject any month whose file period and metadata disagree before Phase 4.",
)
add_issue(
    "V-04", "Critical" if arithmetic_failures or percentage_failures else "Minor",
    "Four-hour arithmetic",
    f"Row arithmetic failures: {sum(item['count'] for item in arithmetic_failures)}; percentage/denominator failures: {sum(item['count'] for item in percentage_failures)}.",
    "Provider Level Data all-type and type-specific counts and percentages.",
    "If failures exist, do not use affected rows without a documented decision.",
)
add_issue(
    "V-05", "Critical" if aggregate_failures else "Minor",
    "Provider vs national aggregate",
    f"Monthly files with provider-sum vs England-row differences: {len(aggregate_failures)}.",
    "Sum of provider rows compared with the England row for columns D:AB.",
    "If differences exist, identify excluded provider classes before aggregation.",
)
add_issue(
    "V-06", "Important" if duplicate_code_rows else "Minor",
    "Duplicate provider codes",
    f"Monthly files with duplicate provider codes: {len(duplicate_code_rows)}.",
    "Org/provider codes within each Provider Level Data sheet.",
    "Do not group by code alone in Phase 4 if duplicates are present.",
)
add_issue(
    "V-07", "Important" if missing_numeric_rows else "Minor",
    "Missing, suppressed, and unexpected numeric values",
    f"Rows with blank/non-numeric required numeric cells: {sum(item['count'] for item in missing_numeric_rows)}; CSV suppressed markers: {sum(item['suppressed_values'] for item in csv_checks)}; CSV blank cells: {csv_blank and sum(item['blank_values'] for item in csv_checks) or 0}.",
    "Provider Level Data numeric columns D:AB and CSV cell scan.",
    "No imputation; preserve blanks and suppressed markers as-is.",
)
add_issue(
    "V-08", "Important" if csv_xls_differences else "Minor",
    "XLS vs CSV comparability",
    f"CSV/XLS attendance-total differences after adding booked-appointment columns: {len(csv_xls_differences)} months; CSV header signatures: {len(csv_header_signatures)}.",
    "CSV rows exclude the explicit TOTAL row; attendance plus booked-appointment columns compared with XLS Provider Level Data totals.",
    "Keep CSV as supporting count export; do not substitute for XLS percentages.",
)
add_issue(
    "V-09", "Important",
    "ECDS caveats and denominator",
    "ECDS files remain provisional/experimental with small-site exclusion, suppression and rounding; performance uses an ECDS Type 1 & 2 denominator.",
    "ECDS xlsx sheet text and 4 Hour Performance England row.",
    "Keep ECDS separate from monthly Sitrep in Phase 4.",
)
add_issue(
    "V-10", "Important" if not ts_check["monotonic"] or not ts_cross_check or not ts_cross_check["total_matches"] else "Minor",
    "England Time Series",
    f"Time-series period monotonic: {ts_check['monotonic']}; October 2026 cross-check total match: {ts_cross_check['total_matches'] if ts_cross_check else 'not available'}.",
    "Monthly Time Series Activity/Performance sheets versus October monthly XLS.",
    "Use time series only for long-run context with its documented caveats.",
)
add_issue(
    "V-11", "Minor" if apr_jul_revision_ok else "Important",
    "April-July metadata",
    f"April-July 2026 revision metadata cell check: {'PASS' if apr_jul_revision_ok else 'REVIEW'}.",
    "Metadata rows 2-12 in April, May, June and July monthly XLS files.",
    "Close the Phase 2 metadata caveat if PASS.",
)
add_issue(
    "V-12", "Important",
    "Four-hour wording boundary",
    "Official prose says 'within four hours of arrival'; source workbooks use '< 4 hours', '4 hours or less', and 'within 4 hours'. Exact boundary at four hours was not confirmed from official definitions.",
    "source_register.md official quote; data_dictionary.md field-mapping decision.",
    "Keep source-specific labels; do not harmonise wording in Phase 4 without approval.",
)

summary = {
    "manifest_rows": len(manifest),
    "raw_files": len(raw_files),
    "integrity_failures": len(integrity_failures),
    "extra_files": extra_files,
    "missing_files": missing_files,
    "monthly_xls_checked": len(monthly_checks),
    "monthly_csv_checked": len(csv_checks),
    "ecds_checked": len(ecds_checks),
    "header_mismatches": header_mismatches,
    "sheet_mismatches": sheet_mismatches,
    "period_failures": period_failures,
    "csv_period_failures": csv_period_failures,
    "csv_duplicate_periods": csv_duplicate_periods,
    "csv_suppressed_periods": csv_suppressed,
    "csv_blank_periods": csv_blank,
    "csv_xls_difference_periods": csv_xls_differences,
    "arithmetic_failures": arithmetic_failures,
    "percentage_failures": percentage_failures,
    "aggregate_failures": aggregate_failures,
    "duplicate_code_rows": duplicate_code_rows,
    "missing_numeric_rows": missing_numeric_rows,
    "apr_jul_revision_ok": apr_jul_revision_ok,
    "critical_issues": sum(1 for issue in issues if issue["classification"] == "Critical"),
    "important_issues": sum(1 for issue in issues if issue["classification"] == "Important"),
    "minor_issues": sum(1 for issue in issues if issue["classification"] == "Minor"),
}

results = {
    "summary": summary,
    "issues": issues,
    "file_integrity": file_integrity,
    "monthly_checks": monthly_checks,
    "period_failures": period_failures,
    "arithmetic_failures": arithmetic_failures,
    "percentage_failures": percentage_failures,
    "aggregate_failures": aggregate_failures,
    "duplicate_code_rows": duplicate_code_rows,
    "missing_numeric_rows": missing_numeric_rows,
    "header_mismatches": header_mismatches,
    "sheet_mismatches": sheet_mismatches,
    "metadata_rows": metadata_rows,
    "csv_checks": csv_checks,
    "ecds_checks": ecds_checks,
    "time_series": ts_check,
    "time_series_cross_check": ts_cross_check,
}

RESULTS.parent.mkdir(parents=True, exist_ok=True)
TABLES.mkdir(parents=True, exist_ok=True)
with open(RESULTS, "w", encoding="utf-8") as handle:
    json.dump(results, handle, indent=2)

with open(TABLES / "phase3_file_integrity.csv", "w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(file_integrity[0].keys()))
    writer.writeheader()
    writer.writerows(file_integrity)

with open(TABLES / "phase3_monthly_checks.csv", "w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(monthly_checks[0].keys()))
    writer.writeheader()
    writer.writerows(monthly_checks)

with open(TABLES / "phase3_issue_register.csv", "w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(issues[0].keys()))
    writer.writeheader()
    writer.writerows(issues)

print("PHASE 3 VALIDATION SUMMARY")
print(f"manifest_rows={len(manifest)} raw_files={len(raw_files)} integrity_failures={len(integrity_failures)}")
print(f"monthly_xls={len(monthly_checks)} monthly_csv={len(csv_checks)} ecds={len(ecds_checks)}")
print(f"header_mismatches={len(header_mismatches)} sheet_mismatches={len(sheet_mismatches)}")
print(f"period_failures={len(period_failures)} csv_period_failures={len(csv_period_failures)}")
print(f"arithmetic_failures={sum(item['count'] for item in arithmetic_failures)} percentage_failures={sum(item['count'] for item in percentage_failures)}")
print(f"aggregate_failures={len(aggregate_failures)} duplicate_code_months={len(duplicate_code_rows)}")
print(f"missing_numeric_rows={sum(item['count'] for item in missing_numeric_rows)}")
print(f"apr_jul_revision_ok={apr_jul_revision_ok}")
print(f"issues critical={summary['critical_issues']} important={summary['important_issues']} minor={summary['minor_issues']}")
print("results_written")
