# Phase 3 — Data Validation Report

Date: 2026-11-18
Phase: Phase 3 — Data Validation and Visual Capture
Protocol: Protocol 2 (Data Execution) with Protocol 4 (Visual Documentation & Media Capture)

## 1. Purpose and boundary

Phase 3 checked the acquired NHS England A&E files for integrity, structure, period consistency, completeness, arithmetic consistency, aggregate consistency and documented source-family caveats. It did not transform data, reconcile source families statistically, create analytical findings, or start Phase 4.

The scope remained the NHS England A&E case study. HRRP stayed deferred/excluded. All raw files were opened read-only; no raw file was modified, supplemented, imputed, deleted or re-downloaded.

## 2. Method

- Read `AGENT_PROTOCOLS.md`, `PROJECT_MAP.md`, `ANALYSIS_LOG.md`, `README.md`, `docs/project_charter.md`, the updated Phase 2 docs, and the Phase 2 closeout decisions before running checks.
- Rebuilt `.xls` reading with a local Python standard-library OLE/BIFF parser because Excel COM was unreliable and no `.xls` package was installed.
- Used Python `zipfile`/XML for `.xlsx` files and Python `csv` for CSV files.
- Ran the validation script twice:
  - Pass 1 exposed parser/classification errors (long paths, SST continuation records, a non-standard SST count, `TOTAL` CSV rows, two-digit year labels, and incorrect time-series column mapping). These were corrected in the validator only; no source file was changed.
  - Pass 2 completed with zero critical issues and zero data failures.
- Targeted completion: 100% of the Phase 3 validation checklist; no transformation or analysis was performed.

## 3. Results summary

| Check | Result |
|---|---|
| Manifest rows | 46 |
| Raw files present | 46 |
| File size/SHA-256 failures | 0 |
| Extra or missing raw files | 0 |
| Monthly XLS files validated | 20 |
| Monthly CSV files validated | 20 |
| ECDS XLSX files validated | 2 |
| Header signature mismatches | 0 |
| Sheet-list mismatches | 0 |
| XLS/CSV period mismatches | 0 |
| Row arithmetic failures | 0 |
| Percentage/denominator failures | 0 |
| Provider-sum vs England-row aggregate failures | 0 |
| Duplicate provider codes | 0 |
| Blank/non-numeric required cells | 0 |
| CSV suppressed markers/blank cells | 0 |
| CSV/XLS attendance-total differences after removing the CSV `TOTAL` row | 0 |
| April–July 2026 revision metadata check | PASS |
| Critical / Important / Minor issues | 0 / 2 / 10 |

## 4. Detailed findings

### 4.1 Monthly XLS files

- All 20 workbooks parsed successfully.
- Workbooks through March 2026 contain seven sheets: `System Level Data`, `System Mapping`, `Provider Level Data`, `Non-Booked Data`, `Booked Appointments Data`, `Acute Trust Footprint Data`, `Acute Trust Mapping`.
- Workbooks from April 2026 onward contain the same seven sheets plus `QA`.
- The `Provider Level Data` row 16 header signature is identical in all 20 workbooks.
- Metadata `Period` agrees with the manifest period in all 20 files. September and October 2026 use two-digit year labels (`September 26`, `October 26`); these were parsed as 2026.
- April–July 2026 metadata cells contain revision text including `12th November 2026`, closing the Phase 2 metadata caveat at cell level.
- For every provider row:
  - Type 1 + Type 2 + Type 3 attendances equal total attendances.
  - `< 4 hours` type counts sum to the all-type `< 4 hours` total.
  - `> 4 hours` type counts sum to the all-type `> 4 hours` total.
  - `< 4 hours` + `> 4 hours` equals total attendances.
  - All four percentage fields equal their corresponding numerator/denominator where the denominator is non-zero.
  - Blank type-specific percentages occur only where the denominator is zero and are treated as structurally expected, not missing data.
- Sums of provider rows match the England row for every count column. Percentage columns were excluded from aggregation checks.
- No duplicate provider codes and no blank/non-numeric required cells were found.

### 4.2 Monthly CSV files

- All 20 CSV files have one identical 22-column header.
- Each CSV contains one explicit `TOTAL` row. This row was excluded from provider-level checks and from the XLS comparison; it is an aggregate, not a provider.
- After excluding `TOTAL`, each CSV has one row per provider code, with no duplicates, suppressed markers or blank cells.
- CSV attendance columns plus booked-appointment columns match the XLS `Provider Level Data` totals for Type 1, Type 2 and Type 3 in all 20 months.
- CSV files still do not contain the XLS percentage fields, so CSV remains a supporting count export rather than a substitute for the XLS provider sheet.

### 4.3 ECDS XLSX files

- Both ECDS workbooks opened successfully; sheet names were read from `xl/workbook.xml`.
- Real workbook text confirms the caveats: provisional/experimental status, exclusion of sites with fewer than 100 attendances, suppression of counts 1–7, and rounding to the nearest 5.
- The October 2026 `4 Hour Performance` England row is internally consistent: `1 - 631413 / 1604647 = 0.6065097183368056`, matching the stored percentage.
- ECDS remains a separate source family. Its Type 1 & 2 denominator and coverage caveats were not reconciled with the monthly Sitrep.

### 4.4 England Time Series

- The workbook contains `Activity`, `Performance`, `Booking`, `Notes`, `Chart Data` and `Charts`.
- `Activity` contains 195 monthly period serials from August 2010 to October 2026; serials are strictly increasing.
- `Performance` contains 195 monthly period serials from November 2010 to October 2026.
- October 2026 cross-check against the October monthly XLS matches exactly:
  - Total attendances: 2,500,999.
  - Attendances under four hours: 1,849,865.
- The time series remains context only; its own comparability caveats were not removed or overridden.

## 5. Issue register

| ID | Classification | Finding | Decision |
|---|---|---|---|
| V-01 | Minor | 46/46 files match size and SHA-256; no extra/missing files. | No raw file changes. |
| V-02 | Minor | XLS header and sheet-list signatures are consistent by collection period. | Use observed schema only; harmonisation is Phase 4. |
| V-03 | Minor | XLS and CSV periods agree with the manifest. | Reject any future mismatch before use. |
| V-04 | Minor | No row arithmetic or percentage failures. | None required. |
| V-05 | Minor | Provider sums match England rows for all count columns. | None required. |
| V-06 | Minor | No duplicate provider codes. | None required. |
| V-07 | Minor | No blank/non-numeric required cells, CSV blanks or suppression markers. | No imputation. |
| V-08 | Minor | CSV totals match XLS after excluding the explicit `TOTAL` row and adding booked columns. | Keep CSV as supporting counts only. |
| V-09 | Important | ECDS is provisional/experimental with suppression, rounding and a different denominator. | Keep ECDS separate from monthly Sitrep. |
| V-10 | Minor | Time-series periods are monotonic and October 2026 matches the monthly XLS. | Use only for long-run context. |
| V-11 | Minor | April–July 2026 revision cells confirmed at cell level. | Phase 2 metadata caveat closed. |
| V-12 | Important | Exact four-hour boundary wording remains unconfirmed across official prose and source labels. | Keep source-specific labels; no silent harmonisation. |

Full machine-readable details: `data/interim/phase3_validation_results.json`.
Issue table: `outputs/tables/phase3_issue_register.csv`.
Supporting tables: `outputs/tables/phase3_file_integrity.csv`, `outputs/tables/phase3_monthly_checks.csv`.
Command output: `logs/phase3_validation_stdout.txt`.

## 6. Limitations and stop condition

- The exact boundary at four hours was not confirmed from the official definitions PDF; source-specific wording is preserved.
- ECDS, monthly XLS/CSV and England Time Series were validated separately and were not merged.
- No QA-sheet content review, transformation, reconciliation, statistical test, chart or dashboard was performed.
- Phase 4 is not started. Proceed only after explicit user approval.

## 7. Visual documentation

Genuine screenshots and a frame-based silent GIF were captured under `visual_assets/ongoing_phases/phase_3_validation/`. The capture set records the validation state, issue register, ECDS/time-series checks, and the failed approaches that were corrected in the validator. Each new asset is listed in `visual_assets/asset_catalog.md`.
