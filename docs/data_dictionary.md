# Data Dictionary — NHS England A&E Sources

Status: Phase 2 structural inventory and Phase 3 validation complete; Phase 4 provider-level field mapping applied. Official four-hour boundary wording remains unresolved and is preserved verbatim.

## Definition rules

- Definitions must be copied or paraphrased from official NHS England documentation with a source citation.
- Field names must first be taken from original files.
- Calculated fields must be marked as derived.
- Missing values must not be imputed for this audit.
- Metrics from different dataset families must not be merged into a single measure.

## Structural facts confirmed in Phase 2

- The recommended monthly XLS sheet is `Provider Level Data`; it contains both count fields and pre-calculated percentage fields.
- Monthly XLS percentages are stored as decimal fractions, e.g. `0.7396504356859` = 73.965%.
- Monthly CSVs contain provider counts but not the XLS percentage fields or the full emergency-admission total fields.
- Monthly XLS grouped headers use `A&E attendances < 4 hours...` and `Total Attendances < 4 hours`; percentage labels use `Percentage in 4 hours or less (all/type 1/type 2/type 3)`.
- England Time Series `Performance` uses both `A&E attendances less than 4 hours...` and `Percentage of attendances within 4 hours` / `Percentage in 4 hours or less (all/type 1/type 2/type 3)`.
- ECDS Performance uses `Percentage of Type 1 & 2 Attendances Admitted, Transferred or Discharged within 4 Hours` with an ECDS-specific Type 1 & 2 denominator.
- ECDS Overview sheets document small-site exclusion, suppression of counts 1–7, rounding to the nearest 5, and experimental/provisional status.
- England Time Series Notes document pre-June-2015 estimates, CRS field testing May 2019–May 2023, booked appointments from August 2020 onward, and a Type 3 shortfall August 2022–February 2023.
- Full sheet, column and metadata evidence is recorded in `docs/workbook_inspection_report.md`.

## Explicit field-mapping decision for the four-hour wording

- For the inspected monthly XLS England rows, the audit verified `Percentage in 4 hours or less (all)` = `Total Attendances < 4 hours / Total attendances`, and `<4h + >4h = total`.
- Phase 4 uses the workbook's `<4h` count field as the all-type percentage numerator and the total-attendance field as the denominator. This is a workbook-field mapping, not an interpretation of the exact four-hour boundary.
- Official prose uses `within four hours of arrival`; workbook labels use `< 4 hours`, `4 hours or less`, `within 4 hours`, and `<=4 hours`. No source inspected in Phase 2 closeout defines whether a wait of exactly four hours is included in both `within` and `or less`. The labels must not be treated as interchangeable across dataset families.
- ECDS retains its own Type 1 & 2 denominator and wording; it is not relabelled as the monthly Situation Report measure.

## Dataset families

### Monthly A&E Situation Report

Phase 3 verification completed:

- Exact column names were confirmed across all 20 monthly XLS files.
- Reporting-period format and national-total representation were confirmed.
- Required numeric cells, suppressed/unavailable markers and zero denominators were checked.
- Coverage of A&E department types was confirmed from the workbook group labels.
- Per-month revision status was parsed from `System Level Data`.

Phase 4 use:

- Primary analytical source for provider-month records.
- England row is retained in a separate national-month table.
- Monthly CSV is a supporting count export only.

### ECDS Activity and Performance

Phase 3 verification completed:

- ECDS files remain provisional/experimental.
- ECDS uses different coverage, suppression, rounding and denominator rules.
- ECDS is not translated into the monthly Situation Report four-hour measure.

Phase 4 use:

- Excluded from the primary analytical dataset.
- No ECDS field is merged with, or used to modify, monthly Sitrep fields.

### England Time Series

Phase 3 verification completed:

- Monthly versus quarterly granularity and national-total meaning were recorded in the inspection report.
- Pre-June-2015 estimated data, CRS field testing and Type 3 shortfall remain documented caveats.
- October 2026 cross-check matched the monthly XLS total.

Phase 4 use:

- Excluded from the primary provider-month dataset.
- Available only as separate long-run context, subject to its caveats.

## Known definition risk

The four-hour standard may refer to different pathways and denominators across Situation Report, Time Series and ECDS outputs. The project must not assume equivalence.

The exact four-hour boundary remains unresolved because `A&E Attendances and Emergency Admissions Monthly Return Definitions v5.0 (August 2020)` was not text-extracted. Source labels are preserved rather than harmonised into a stronger claim.

## Phase 4 applied field mapping

The authoritative machine-readable mapping is `data/interim/phase4_field_mapping.csv`. It records, for each standard field:

- `standard_field`: stable output name.
- `source_group`: original XLS grouped header text from row 15.
- `source_label`: original XLS cell label from row 16.
- `source_column_excel`: original column number (D = 4 through AA = 27).
- `data_type`: `count` or `percentage`.
- `numerator_field` and `denominator_field` for official percentage fields.
- `transformation_rule`: preservation/derivation rule.

Key mappings:

| Standard field | Source label | Notes |
|---|---|---|
| `attendances_type1` | `Type 1 Departments - Major A&E` | Count, group `A&E attendances` |
| `attendances_type2` | `Type 2 Departments - Single Specialty` | Count, group `A&E attendances` |
| `attendances_type3` | `Type 3 Departments - Other A&E/Minor Injury Unit` | Count, group `A&E attendances` |
| `attendances_total` | `Total attendances` | Official total |
| `under4_total` | `Total Attendances < 4 hours` | Official numerator for all-type percentage |
| `over4_total` | `Total Attendances > 4 hours` | Official complement |
| `pct_in_4h_all_official` | `Percentage in 4 hours or less (all)` | Official value preserved; decimal fraction |
| `pct_in_4h_type1_official` | `Percentage in 4 hours or less (type 1)` | Official value preserved; decimal fraction |
| `pct_in_4h_type2_official` | `Percentage in 4 hours or less (type 2)` | May be `-` where denominator is zero |
| `pct_in_4h_type3_official` | `Percentage in 4 hours or less (type 3)` | May be `-` where denominator is zero |
| `emergency_admissions_via_ae_total` | `Total Emergency Admissions via A&E` | Official total |
| `emergency_admissions_total` | `Total Emergency Admissions` | Official total |
| `dta_over4_count` | `Number of patients spending >4 hours from decision to admit to admission` | Separate decision-to-admit measure |
| `dta_over12_count` | `Number of patients spending >12 hours from decision to admit to admission` | Separate decision-to-admit measure |

Derived percentage fields use `_derived` instead of `_official` and are calculated as `numerator / denominator`. Difference fields use `_difference` and are `official - derived`; they are validation columns, not new official measures.

## Phase 4 table definitions

### `data/processed/phase4_provider_monthly.csv`

- Grain: one row per provider code per reporting month.
- Core period: `2025-03` through `2026-08` (18 months).
- Rows: 3,540.
- Excludes the England row and blank separator rows.
- Preserves `provider_code_raw`, `provider_name_raw` and `region_raw` alongside trimmed fields.
- Includes `source_file`, `source_sheet`, `source_row` and monthly metadata for traceability.
- Includes official counts/percentages, derived percentages, difference fields and percentage status fields.

### `data/processed/phase4_national_monthly.csv`

- Grain: one row per reporting month from the official England row in `Provider Level Data`.
- Rows: 18.
- Kept separate from provider rows so the official aggregate is never reconstructed from providers for analysis.

### `data/processed/phase4_monthly_coverage.csv`

- Grain: one row per reporting month.
- Compares provider sums with official England totals for `attendances_total` and `under4_total`.
- All 18 months have zero difference for both checks.

## Missing, suppressed, zero and status handling

- Genuine zero counts are stored as `0`, not blank.
- Official percentage cells shown as `-` or blank are stored as blank in the output.
- Where the denominator is zero, the corresponding status field is `not_applicable_zero_denominator`; derived percentage and difference fields are also blank.
- Count of not-applicable zero-denominator official percentages: 4,904.
- Suppressed or unexpected missing values: 0.
- No imputation, substitution, estimation or silent record deletion was applied.

## Remaining Phase 4 caveats

- The exact four-hour boundary remains unresolved; source wording is preserved.
- `under4_*` and `over4_*` labels are carried verbatim from the monthly workbook group headers.
- Derived percentages are validation aids; official percentages remain authoritative.
- ECDS and England Time Series are out of scope for the primary provider-month table.
- No trend, hypothesis, attribution or performance interpretation was performed.
