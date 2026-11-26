# Phase 2 Independent Audit — NHS England A&E Sources

Date: 2026-11-17
Reviewer role: Senior Healthcare Data Auditor (independent verification)
Scope: Phase 2 source acquisition and workbook inspection only
Status: **PASS WITH NEEDS ATTENTION**

All file paths below are relative to:
`D:\Personal Development\YouTube\فيديوهات اليوتيوب\When Metrics Become Targets A Healthcare Performance Investigation\When Metrics Become Targets project\healthcare-performance-investigation\`

## A. Scope, constraints, and method

- This audit was read-only. No existing file was modified, deleted, renamed, downloaded, transformed, or regenerated.
- No analysis, reconciliation, statistical test, transformation table, dashboard, or Phase 3 work was performed.
- The only file created by this audit is this report: `docs/phase_2_independent_audit.md`.
- Terminology used throughout this report:
  - **Downloaded**: files acquired during Phase 2 into `data/raw/`; this audit did not re-download any file.
  - **Inspected**: files actually opened/read during this audit.
  - **Validated**: claims recomputed or cross-checked against inspected evidence during this audit.
- Inspection methods used:
  - Python standard library for manifest, hash, CSV, and `.xlsx` XML inspection.
  - Microsoft Excel COM `16.0` read-only for `.xls` inspection, using hash-matched short temporary copies already present in `C:\Users\A\AppData\Local\Temp\opencode\inspect\`.
  - Byte-level string scan across all 22 `.xls` files for key field labels.
  - No network re-fetch was performed, so URL officialness was verified from manifest strings only, not by live HTTP response during this audit.

## B. Deliverable and provenance verification

### Finding B1 — PASS: downloaded file inventory matches manifest

- Evidence path: `docs/source_manifest.csv`; `data/raw/`.
- Evidence: `ACTUAL_COUNT 46 MANIFEST_COUNT 46`; `MISSING_FROM_RAW 0`; `EXTRA_IN_RAW 0`.
- `.gitkeep` was excluded from the raw-file count.
- Interpretation: the Phase 2 downloaded deliverable set is complete as recorded.

### Finding B2 — PASS: hashes, sizes, signatures, and duplicates

- Evidence path: `docs/source_manifest.csv`; `data/raw/`.
- Evidence: `HASH_OR_SIZE_MISMATCH 0 BAD_SIGNATURE 0`; `DUPLICATE_NAMES 0 DUPLICATE_URLS 0`.
- Interpretation: all 46 raw files are byte-identical to their manifest hashes and sizes; no duplicate file names or duplicate source URLs were found.

### Finding B3 — PASS with caveat: source URLs are official by string pattern

- Evidence path: `docs/source_manifest.csv`.
- Evidence: `NON_OFFICIAL_UPLOAD_URLS 0`; `NON_OFFICIAL_SOURCE_PAGES 0`.
- All upload URLs begin `https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/`.
- All source pages begin `https://www.england.nhs.uk/statistics/statistical-work-areas/ae-waiting-times-and-activity/`.
- Caveat: this is local manifest-string validation only; live URL availability was not re-tested during this audit because the audit was read-only and no-download.

### Finding B4 — PASS: family counts and coverage match Phase 2 claims

- Evidence path: `docs/source_manifest.csv`.
- Evidence: `FAMILIES {'Monthly A&E Return': 40, 'ECDS': 2, 'ECDS Commentary': 1, 'England Time Series': 2, 'Monthly Commentary': 1}`.
- Evidence: monthly return period coverage is `2025-03` through `2026-10`; manifest overall period coverage includes time-series rows from `2010-08`.
- Interpretation: consistent with `docs/source_register.md:90-91`.

### Finding B5 — PASS: audited workbook copies are hash-matched to originals

- Evidence paths: `data/raw/`; `C:\Users\A\AppData\Local\Temp\opencode\inspect\`.
- Evidence: SHA-256 comparisons returned `MATCH` for all six short-name copies used for Excel/`.xlsx` inspection:
  - `ts.xls` vs `Monthly-AE-Time-Series-October-2026-Es49Qw.xls`
  - `oct.xls` vs `October-26-AE-by-provider-00Qp3.xls`
  - `mar25.xls` vs `March-2025-AE-by-provider-cAki3.xls`
  - `aug26.xls` vs `August-26-AE-Revised-12.11.26-XLS-423KB-by-provider-AA43hu.xls`
  - `ecdsa.xlsx` vs `ECDS_Activity_Provisional_Oct_2026-11-05_060845_JDRLP9.xlsx`
  - `ecdsp.xlsx` vs `ECDS_Performance_Provisional_Oct_2026-11-05_053934_97BJA4.xlsx`
- Interpretation: workbook inspection was performed on exact copies of the preserved originals.

### Finding B6 — PASS: all monthly CSVs match the documented structure

- Evidence paths: `data/raw/*.csv`; `docs/workbook_inspection_report.md:52-57`.
- Evidence: `CSV_COUNT 20`; every CSV has 22 columns beginning `Period | Org Code | Parent Org | Org name | ...`.
- Evidence: first data rows use labels such as `MSitAE-MARCH-2025`, `MSitAE-AUGUST-2026`, and `MSitAE-OCTOBER-2026`.
- Evidence: the 22-column header contains attendance counts, over-4-hour counts, decision-to-admission counts, and emergency-admission columns; it contains no percentage field and no full emergency-admission total field.
- Interpretation: `docs/workbook_inspection_report.md:54-57` is validated.

## C. Workbook inspection verification

### Finding C1 — PASS: March 2025 monthly XLS re-inspected

- Evidence path: `data/raw/March-2025-AE-by-provider-cAki3.xls`.
- Evidence: sheets `System Level Data | System Mapping | Provider Level Data | Non-Booked Data | Booked Appointments Data | Acute Trust Footprint Data | Acute Trust Mapping`; no `QA` sheet.
- Evidence: metadata includes `Period: March 2025`, `Source: SDCS data collection - MSitAE`, `Published: 10th April 2025`, `Status: Published`.
- Evidence: England aggregate arithmetic check returned `total=2389064 lt4=1791316 gt4=597748 sum=2389064 diff=0 storedPct=0.749798247347078 calcPct=0.749798247347078`.
- Interpretation: consistent with `docs/workbook_inspection_report.md:18,31,37,40,147`.

### Finding C2 — PASS: August 2026 monthly XLS re-inspected

- Evidence path: `data/raw/August-26-AE-Revised-12.11.26-XLS-423KB-by-provider-AA43hu.xls`.
- Evidence: sheets include `QA`, matching the revised-workbook layout.
- Evidence: metadata includes `Period: August 2026`, `Source: SDCS data collection - MSitAE`, `Published: 10th September 2026`, `Revised: 12th November 2026`, `Status: Published`.
- Evidence: England aggregate arithmetic check returned `total=2344278 lt4=1759755 gt4=584523 sum=2344278 diff=0 storedPct=0.750659691384725 calcPct=0.750659691384725`.
- Interpretation: consistent with `docs/workbook_inspection_report.md:18,27-31,38,147`.

### Finding C3 — PASS: October 2026 monthly XLS re-inspected

- Evidence path: `data/raw/October-26-AE-by-provider-00Qp3.xls`.
- Evidence: sheets `System Level Data | System Mapping | Provider Level Data | Non-Booked Data | Booked Appointments Data | Acute Trust Footprint Data | Acute Trust Mapping | QA`.
- Evidence: metadata includes `Period: October 26`, `Source: SDCS data collection - MSitAE`, `Published: 12th November 2026`, `Status: Published`.
- Evidence: `System Level Data` row 17: `1548280 | 55931 | 896788 | 2500999 | 931279 | 53210 | 865376 | 1849865 | 617001 | 2721 | 31412 | 651134 | 0.7396504356859`.
- Evidence: `1849865 / 2500999 = 0.7396504356858999`, matching stored `0.7396504356859`.
- Interpretation: consistent with `docs/workbook_inspection_report.md:18,27-31,38-40,147`.

### Finding C4 — PASS: England Time Series workbook re-inspected

- Evidence path: `data/raw/Monthly-AE-Time-Series-October-2026-Es49Qw.xls`.
- Evidence: sheets `Activity | Performance | Booking | Notes | Chart Data | Charts`.
- Evidence: `Activity` headers rows 13–14 include `A&E attendances`, `Emergency Admissions`, `Period`, and Type 1/2/3 attendance fields.
- Evidence: `Performance` headers rows 13–14 include `A&E attendances less than 4 hours...`, `A&E attendances greater than 4 hours...`, `Percentage of attendances within 4 hours`, and `Percentage in 4 hours or less (all/type 1/type 2/type 3)`.
- Evidence: `Notes` rows 5–9 reproduce the five caveats recorded at `docs/workbook_inspection_report.md:97-101`: Nov 2010–May 2015 estimates, CRS field testing May 2019–May 2023, booked appointments from Aug 2020, and Type 3 cyber-attack shortfall Aug 2022–Feb 2023.
- Evidence: last monthly rows inspected include Excel serial `46296` with Performance values `1849865 | 651134 | 2500999 | 0.7396504356859`.
- Interpretation: consistent with `docs/workbook_inspection_report.md:59-101,149`.

### Finding C5 — PASS: ECDS Activity workbook re-inspected

- Evidence path: `data/raw/ECDS_Activity_Provisional_Oct_2026-11-05_060845_JDRLP9.xlsx`.
- Evidence: sheets `Overview | Summary | Age | Age T1 | Gender | Gender T1 | Ethnicity | Ethnicity T1 | Chief Complaint | Chief Complaint T1 | Frailty | Frailty T1`.
- Evidence: `Summary` metadata includes `Title: ECDS Activity Summary`, `Period: October 2026`, `Source: Emergency Care Dataset (ECDS)`, `Basis: Site, Provider, System, Regional & National`, `Published: 12th November 2026`, `Revised: N/A`, `Status: Provisional`.
- Evidence: row 15 fields include `Parent Organisation`, `Organisation`, `Organisation Code`, `Type 1 & 2 Attendances`, `Type 1 & 2 Admitted Attendances`, `All Type Attendances`, `All Type Admitted Attendances`.
- Evidence: `Overview!B9` states sites with fewer than 100 attendances are excluded; `Overview!B17` states all-type outputs are experimental; `Overview!B23` states counts 1–7 are suppressed as `*`, zeroes unchanged, other counts rounded to nearest 5.
- Interpretation: consistent with `docs/workbook_inspection_report.md:105-119,137-143`.

### Finding C6 — PASS: ECDS Performance workbook re-inspected

- Evidence path: `data/raw/ECDS_Performance_Provisional_Oct_2026-11-05_053934_97BJA4.xlsx`.
- Evidence: sheets `Overview | 4 Hour Performance | 12 Hour Performance | Mental Health | Paediatric Performance`.
- Evidence: `4 Hour Performance` metadata includes `Title: A&E Type 1 & 2  4 Hour Performance Summary`, `Period: October 2026`, `Source: Emergency Care Dataset (ECDS)`, `Status: Provisional`, and a note that data are experimental and published as received with no further data quality checks.
- Evidence: row 14 groups are `Total Type 1 & 2 Attendances`, `Total Type 1 & 2  Attendances Over 4 Hours`, and `Percentage of Type 1 & 2 Attendances Admitted, Transferred or Discharged within 4 Hours`.
- Evidence: England row 16 has `I16=1604647`, `N16=631413`, `S16=0.60650971833680556`; `1 - 631413/1604647 = 0.6065097183368056`, confirming an ECDS-specific Type 1 & 2 denominator.
- Evidence: `Overview!B23` repeats the suppression/rounding caveat.
- Interpretation: consistent with `docs/workbook_inspection_report.md:121-143`.

### Finding C7 — NEEDS ATTENTION: monthly-workbook generalization is broader than cell-level re-inspection

- Evidence path: `docs/workbook_inspection_report.md:27-31,38`.
- Evidence: the report states that "October 2026 and revised April–August 2026 workbooks" contain the eight-sheet layout and that revised April–September files carry revision date `12.11.26`.
- Audit evidence: cell-level re-inspection during this audit covered March 2025, August 2026, and October 2026 only. A byte-level scan found key labels such as `Total attendances`, `less than 4 hours`, `greater than 4 hours`, and `Percentage in 4 hours or less (all)` in all 22 `.xls` files, but this does not prove sheet lists or metadata for April–July 2026.
- Required attention: either restrict the wording to the three inspected monthly XLS files or extend cell-level inspection to the remaining revised monthly workbooks before treating the layout statement as fully validated.

### Finding C8 — PASS: supplementary-sheet limitation is disclosed

- Evidence path: `docs/workbook_inspection_report.md:155-156`; `PROJECT_MAP.md:60`.
- Evidence: both documents state that `QA`, `Non-Booked Data`, `Booked Appointments Data`, `Acute Trust Footprint Data`, `Acute Trust Mapping`, `Chart Data`, and `Charts` were not exhaustively reviewed.
- Audit evidence: this audit also did not exhaustively review those sheets.
- Interpretation: the limitation is consistently disclosed; no false completeness claim was found.

## D. Recommended primary source validation

### Finding D1 — PASS: monthly XLS `Provider Level Data` is structurally the strongest primary source

- Evidence path: `docs/workbook_inspection_report.md:145-151`; `docs/decisions_log.md:12`.
- Evidence: monthly XLS `Provider Level Data` contains both count fields and official pre-calculated percentage fields; the 20 CSVs contain 22 count columns and no percentage field.
- Interpretation: the recommendation is supported by inspected structure.

### Finding D2 — PASS: official all-type percentage is `<4h count / total attendances`

- Evidence paths: `data/raw/March-2025-AE-by-provider-cAki3.xls`; `data/raw/August-26-AE-Revised-12.11.26-XLS-423KB-by-provider-AA43hu.xls`; `data/raw/October-26-AE-by-provider-00Qp3.xls`.
- Evidence:
  - March 2025: `1791316 / 2389064 = 0.7497982473470782`, stored `0.749798247347078`; `1791316 + 597748 = 2389064`.
  - August 2026: `1759755 / 2344278 = 0.7506596913847249`, stored `0.750659691384725`; `1759755 + 584523 = 2344278`.
  - October 2026: `1849865 / 2500999 = 0.7396504356858999`, stored `0.7396504356859`; `1849865 + 651134 = 2500999`.
- Interpretation: for the inspected England rows, the official `Percentage in 4 hours or less (all)` is `Total Attendances < 4 hours / Total attendances`, and `<4h + >4h = total`. This validates the denominator for the all-type measure. Type-specific percentage denominators were not independently recomputed.

### Finding D3 — NEEDS ATTENTION: `<4h` and `within 4 hours` / `4 hours or less` wording needs an explicit mapping decision

- Evidence paths: `docs/workbook_inspection_report.md:44,50,87`; `docs/data_dictionary.md:64-68`.
- Evidence: monthly XLS grouped headers use `A&E attendances < 4 hours...` and `Total Attendances < 4 hours`, while percentage labels use `Percentage in 4 hours or less (all)` and `Percentage of attendances within 4 hours`.
- Evidence: `docs/data_dictionary.md:66` correctly warns that the four-hour standard may refer to different pathways and denominators across source families, but no explicit field-level mapping decision is recorded.
- Required attention: record that the monthly return's `all` percentage is computed from the `<4h` count field before Phase 3 field naming or analysis.

### Finding D4 — NEEDS ATTENTION: official-source prose is paraphrased, not stored verbatim

- Evidence path: `docs/source_register.md:99`.
- Evidence: the register states that the monthly return "remains the official source for four-hour performance and activity data", but the project files do not contain the verbatim official sentence, and this audit did not re-fetch the official page under the no-download/read-only constraint.
- Evidence: `docs/decisions_log.md:7` says search-cached NHS page text is discovery evidence only.
- Required attention: preserve the exact official wording and its source URL/page ID in project documentation before describing the claim as externally validated.

### Finding D5 — PASS: ECDS is not suitable as the primary four-hour provider source

- Evidence paths: `docs/workbook_inspection_report.md:137-151`; `docs/decisions_log.md:8,13`.
- Evidence: ECDS `Overview!B9`, `B17`, and `B23` document small-site exclusion, experimental all-type coverage, suppression, and rounding.
- Evidence: ECDS Performance `4 Hour Performance!B12` states the data are experimental and published as received with no further data quality checks.
- Evidence: October 2026 ECDS Type 1 & 2 total is `1604647`; monthly XLS Type 1 + Type 2 total is `1548280 + 55931 = 1604211`; the values are close but not identical.
- Interpretation: ECDS must remain a separate supporting source, consistent with the documented decision.

### Finding D6 — PASS: England Time Series is suitable only for context

- Evidence path: `docs/workbook_inspection_report.md:149`.
- Evidence: the workbook contains national/monthly series and a `Notes` sheet with comparability caveats, but no provider-level `Provider Level Data` sheet.
- Interpretation: the recommendation to use it for long-run context and caveats only is supported.

## E. Documentation consistency

### Finding E1 — PASS: `docs/workbook_inspection_report.md` is substantially consistent with inspected files

- Evidence path: `docs/workbook_inspection_report.md:16-159`.
- Evidence: sheet names, metadata, row layout, CSV structure, ECDS notes, time-series caveats, and primary-source recommendation were checked against actual files.
- Exception: the April–July generalization recorded in Finding C7.

### Finding E2 — PASS: project state documents correctly show no transformation or analysis

- Evidence paths: `PROJECT_MAP.md:19-29,53-60`; `ANALYSIS_LOG.md:4,17-38`; `data/interim/`; `data/processed/`; `outputs/`.
- Evidence: `PROJECT_MAP.md` marks transformation and analysis as not started; `ANALYSIS_LOG.md` states no analytical findings and no transformation/reconciliation/statistical analysis.
- Evidence: `data/interim/` contains only `.gitkeep`; `data/processed/` contains only `.gitkeep`; `outputs/figures/` and `outputs/tables/` contain only `.gitkeep`.
- Interpretation: no evidence of Phase 3 outputs or unauthorized analysis was found.

### Finding E3 — NEEDS ATTENTION: `docs/data_dictionary.md` status is stale

- Evidence path: `docs/data_dictionary.md:3,25-68,70-76`.
- Evidence: line 3 says "draft for verification against original files"; lines 25–68 list "Verification needed" items and say "No field-level dictionary entries will be finalized until original files are inspected"; lines 70–76 then record Phase 2 verification additions.
- Required attention: update the status/introduction so the document clearly distinguishes resolved Phase 2 structural facts from still-open field-level definition work.

### Finding E4 — NEEDS ATTENTION: publication-metadata evidence wording conflicts with the decisions log

- Evidence paths: `docs/source_register.md:19`; `docs/decisions_log.md:7`.
- Evidence: `docs/source_register.md:19` says publication metadata was "Verified from official 2026-27 page text via search cache", while `docs/decisions_log.md:7` says search-cached NHS page text is treated as discovery evidence only.
- Required attention: reword the source register to reflect the actual evidence used (official WordPress REST API page records plus cached discovery context), or record why the publication metadata is treated as stronger than discovery-only evidence.

### Finding E5 — PASS: source-separation and no-package decisions are consistently recorded

- Evidence paths: `docs/decisions_log.md:5-13`; `PROJECT_MAP.md:31-51`; `ANALYSIS_LOG.md:16-22`.
- Evidence: all three documents record official-source restriction, no package installation, Excel COM for `.xls`, source-family separation, and monthly XLS provider sheet as primary.
- Interpretation: no conflict found.

### Finding E6 — PASS: revision-status caveat is present but should remain file-specific in Phase 3

- Evidence paths: `PROJECT_MAP.md:41`; `docs/workbook_inspection_report.md:38`; `docs/source_register.md:24,70,99`.
- Evidence: documents state that April–September 2026 monthly files were revised on 12 November 2026.
- Evidence: audit verified August 2026 metadata `Revised: 12th November 2026`; March 2025 and October 2026 metadata show no revision entry.
- Interpretation: the general statement is consistent with inspected examples; Phase 3 should still read revision status per file rather than assume it.

## F. Conclusion and required attention items

### Verdict

**PASS WITH NEEDS ATTENTION.** Phase 2 deliverables are complete, unchanged, and internally consistent at the file and workbook level. The six workbooks claimed as inspected were actually re-inspected by this audit, the monthly XLS primary-source recommendation is supported by arithmetic evidence, and no unauthorized transformation or analysis was found. No fail condition was identified.

### Needs attention before Phase 3 approval

1. Resolve the evidence wording conflict between `docs/source_register.md:19` and `docs/decisions_log.md:7`.
2. Refresh the stale draft status in `docs/data_dictionary.md:3,25-68`.
3. Preserve verbatim official-source prose and its location for the claim at `docs/source_register.md:99`.
4. Record an explicit `<4h` vs `within 4 hours` / `4 hours or less` field-mapping decision, referencing `docs/workbook_inspection_report.md:44,50,87` and `docs/data_dictionary.md:64-68`.
5. Either narrow the April–August 2026 layout claim at `docs/workbook_inspection_report.md:27-31,38` or extend cell-level inspection to those workbooks.

### Plain-English summary

Phase 2 passes the independent check: the 46 downloaded files are present and unchanged, the inspected workbooks match the report, and the monthly A&E XLS provider sheet is a defensible primary source. Five documentation/definition points need tightening before analysis starts. This audit did not start Phase 3.
