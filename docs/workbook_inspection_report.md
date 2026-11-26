# Workbook Inspection Report — NHS England A&E Sources

Date: 2026-11-17
Stage: Phase 2 source verification and acquisition
Status: structural inspection only; no analytical findings

## Scope and method

- All source files were obtained from official NHS England URLs and preserved unchanged in `data/raw/`.
- Direct page HTML was inaccessible to automated retrieval (AWS WAF). Exact upload URLs were extracted from the official WordPress REST API page records, then downloaded and checksummed.
- `.xls` workbooks were opened read-only with Microsoft Excel COM `16.0` using short temporary filenames; originals were not modified.
- `.xlsx` workbooks were inspected with Python standard-library `zipfile` / `xml.etree`; no packages were installed.
- CSV files were inspected as text. `.gitkeep` excluded.
- Per-file URLs, source pages, HTTP last-modified values, download date, byte sizes and SHA-256 hashes are recorded in `docs/source_manifest.csv`.

## Files inspected

- Monthly A&E Return XLS: `March-2025-AE-by-provider-cAki3.xls`, `August-26-AE-Revised-12.11.26-XLS-423KB-by-provider-AA43hu.xls`, `October-26-AE-by-provider-00Qp3.xls`.
- Monthly A&E CSV: all 20 downloaded CSV files; header and first data row checked.
- England Time Series: `Monthly-AE-Time-Series-October-2026-Es49Qw.xls`.
- ECDS: `ECDS_Activity_Provisional_Oct_2026-11-05_060845_JDRLP9.xlsx`, `ECDS_Performance_Provisional_Oct_2026-11-05_053934_97BJA4.xlsx`.

## Monthly A&E Attendances and Emergency Admissions return (XLS)

### Sheet names

October 2026 and revised April–August 2026 workbooks contain:

`System Level Data | System Mapping | Provider Level Data | Non-Booked Data | Booked Appointments Data | Acute Trust Footprint Data | Acute Trust Mapping | QA`

March 2025 contains the same set except `QA`.

During Phase 2 closeout on 2026-11-18, the eight-sheet list was verified for April, May, June and July 2026 by stdlib OLE/BIFF `BOUNDSHEET` parsing of the original `.xls` files. March 2025, August 2026 and October 2026 were verified earlier with Excel COM. No original files were modified.

### Metadata and layout

- Metadata occupies rows 2–12, including Title, Summary, Period, Source, Basis, Published, Revised, Status and Contact.
- Example metadata:
  - March 2025: `Period: March 2025`; `Source: SDCS data collection - MSitAE`; `Basis: Provider`; `Published: 10th April 2025`; `Status: Published`.
  - October 2026 monthly return: period October 2026; published 12 November 2026. Revised April–August 2026 XLS files contain the text `12th November 2026` in the Workbook stream; `12.11.26` is the page/filename revision marker. Cell-level metadata rows for April–July 2026 were not parsed; treat per-file revision status as a Phase 3 check.
- Grouped headers are in row 15 and exact field labels in row 16; data begin at row 17.
- Row 17 is the England aggregate in both `System Level Data` and `Provider Level Data`; subsequent rows are organisations.

### `System Level Data` columns (row 16, columns B–R)

`Code`, `System`, `Type 1 Departments - Major A&E`, `Type 2 Departments - Single Specialty`, `Type 3 Departments - Other A&E/Minor Injury Unit`, `Total attendances`, `Type 1 Departments - Major A&E`, `Type 2 Departments - Single Specialty`, `Type 3 Departments - Other A&E/Minor Injury Unit`, `Total Attendances < 4 hours`, `Type 1 Departments - Major A&E`, `Type 2 Departments - Single Specialty`, `Type 3 Departments - Other A&E/Minor Injury Unit`, `Total Attendances > 4 hours`, `Percentage in 4 hours or less (all)`, `Percentage in 4 hours or less (type 1)`, `Percentage in 4 hours or less (type 2)`, `Percentage in 4 hours or less (type 3)`, `Emergency Admissions via Type 1 A&E`, `Emergency Admissions via Type 2 A&E`, `Emergency Admissions via Type 3 and 4 A&E`, `Total Emergency Admissions via A&E`, `Other Emergency admissions (i.e not via A&E)`, `Total Emergency Admissions`, `Number of patients spending >4 hours from decision to admit to admission`, `Number of patients spending >12 hours from decision to admit to admission`.

### `Provider Level Data` columns (row 16, columns B–AB)

`Code`, `Region`, `Name`, then the same Type 1/2/3 and total attendance counts, `<4h` counts, `>4h` counts, four percentage fields, emergency admission fields, and `>4h` / `>12h` decision-to-admission counts as the System sheet.

The XLS provider sheet therefore contains both counts and pre-calculated percentage fields. Percentages are stored as decimal fractions, e.g. `0.7396504356859` = 73.965%.

## Monthly A&E CSV structure

- 20 CSV files inspected. First data rows use period labels such as `MSitAE-APRIL-2025`.
- Columns: `Period`, `Org Code`, `Parent Org`, `Org name`, four attendance-count columns, four `Attendances over 4hrs` columns, two decision-to-admission columns, and four emergency-admission columns ending in `Other emergency admissions`.
- CSVs are provider-level count files. They do not include the percentage fields or the full emergency-admission total fields present in the XLS provider sheet.
- CSVs must not be treated as interchangeable with the XLS workbook without an explicit mapping decision.

## England Time Series workbook

File: `Monthly-AE-Time-Series-October-2026-Es49Qw.xls`

Sheets: `Activity | Performance | Booking | Notes | Chart Data | Charts`.

Metadata rows 2–10 include:

- `Title: A&E Attendances & Emergency Admission statistics, NHS and independent sector organisations in England`
- `Summary: The estimated total of booked and non-booked A&E attendances, and emergency admissions by month.`
- `Period: August 2010 - present`
- `Source: Unify2 / SDCS data collections - WSitAE and MSitAE`
- `Basis: Provider`
- `Published: 12th November 2026`
- `Revised: 12th November 2026`
- `Status: Published`

### `Activity`

- 218 used rows x 18 columns; headers rows 13–14; data rows 15–209.
- `Period` is an Excel date serial representing monthly dates, from August 2010 to October 2026.
- Fields include Type 1/2/3 attendances and total, emergency admissions via Types 1/2/3&4, total via A&E, other emergency admissions, total emergency admissions, `>4h` and `>12h` decision-to-admission counts, and a 0.95 operational-standard reference.
- Some early values are fractional, e.g. `1111294.57142857`, consistent with documented weekly-to-monthly apportionment estimates.

### `Performance`

- 212 used rows x 18 columns; headers rows 13–14; data rows 15–206.
- Period coverage: November 2010 to October 2026.
- Fields: `<4h` attendances by Type 1/2/3 and total, `>4h` attendances by type and total, and `Percentage in 4 hours or less (all/type 1/type 2/type 3)`.
- Percentages are decimal fractions.

### `Booking`

- Headers include `A&E Booked Appointment attendances`, `< =4 hours` and `> 4 hours` counts by department type.
- Data begin at row 14; period values are Excel date serials.

### `Notes` sheet — captured caveats

1. Figures from Nov 2010 to May 2015 were estimated from published weekly data by apportioning weeks into calendar months.
2. Field testing for new performance standards (CRS) started in May 2019 and ended in May 2023.
3. Activity data include all providers, but four-hour performance data between May 2019 and May 2023 exclude the fourteen trusts that undertook the CRS trial; comparisons require care.
4. Activity data from August 2020 include booked appointments; comparisons with earlier months require care.
5. Due to a cyber-attack affecting Type 3 providers, total and Type 3 attendances between August 2022 and February 2023 have a shortfall.

## ECDS workbooks

### ECDS Activity

Sheets: `Overview | Summary | Age | Age T1 | Gender | Gender T1 | Ethnicity | Ethnicity T1 | Chief Complaint | Chief Complaint T1 | Frailty | Frailty T1`.

`Summary` metadata:

- `Title: ECDS Activity Summary`
- `Period: October 2026`
- `Source: Emergency Care Dataset (ECDS)`
- `Basis: Site, Provider, System, Regional & National`
- `Published: 12th November 2026`
- `Revised: N/A`
- `Status: Provisional`

Header row 15: `Parent Organisation`, `Organisation`, `Organisation Code`, `Type 1 & 2 Attendances`, `Type 1 & 2 Admitted Attendances`, `All Type Attendances`, `All Type Admitted Attendances`.

### ECDS Performance

Sheets: `Overview | 4 Hour Performance | 12 Hour Performance | Mental Health | Paediatric Performance`.

`4 Hour Performance` metadata:

- `Title: A&E Type 1 & 2  4 Hour Performance Summary`
- `Summary: Type 1 & 2 4 hour performance shown by Discharge Destination Group.`
- `Period: October 2026`
- `Source: Emergency Care Dataset (ECDS)`
- `Basis: Site, Provider, System, Regional & National`
- `Status: Provisional`
- Note: published as experimental; published as received from providers with no further data quality checks.

Header row 15 groups columns under `Total Type 1 & 2 Attendances`, `Total Type 1 & 2 Attendances Over 4 Hours`, and `Percentage of Type 1 & 2 Attendances Admitted, Transferred or Discharged within 4 Hours`, with detail columns `Admitted`, `Non-Admitted`, `Other`, `Unknown`, `Total`.

### ECDS disclosure and coverage notes (both Overview sheets)

- Sites with fewer than 100 attendances within the month are excluded.
- Type 1 and Type 2 metrics are shown together.
- All-type ECDS attendance outputs are experimental because of Type 3 / Urgent Treatment Centre coverage.
- Counts from 1–7 are suppressed as `*`, zeroes remain, other counts are rounded to the nearest 5 at each geography, so totals may not equal the sum of parts.
- ECDS is explicitly a supporting dataset for the Monthly A&E publication, not a replacement.

## Recommended primary dataset

- Use the **Monthly A&E Attendances and Emergency Admissions XLS files**, specifically the `Provider Level Data` sheet, as the primary source for provider-level investigation of the four-hour standard over March 2025–August 2026.
- Use `System Level Data` in the same XLS files for system-level aggregates where required.
- Use the **Monthly England Time Series XLS** only for long-run context and for reading official caveats; do not mix it silently with monthly provider files.
- Treat CSVs as a secondary provider-count export, not the canonical source for percentages.
- Keep ECDS Activity and ECDS Performance separate as provisional/experimental supporting evidence.

## Phase 2 closeout structural verification (2026-11-18)

- April, May, June and July 2026 monthly XLS files were read with a stdlib-only OLE/BIFF parser; each has the eight-sheet list shown above.
- The parser read `BOUNDSHEET` records from the `Workbook` stream only. It did not parse cell-level metadata or row 16 headers for these four files.
- `12th November 2026` text is present in the Workbook stream of each of the four files; the exact metadata cell location was not verified.
- No additional files were downloaded and no original files were modified.

## Remaining limitations

- The `QA` sheet exists in revised 2026 workbooks but not in the March 2025 workbook; its contents were not fully reviewed.
- `Non-Booked Data`, `Booked Appointments Data`, `Acute Trust Footprint Data`, `Acute Trust Mapping`, `Chart Data` and `Charts` were not exhaustively inspected.
- Workbook metadata and HTTP `Last-Modified` values were recorded, but a full per-month publication-date table from page prose was not reconstructed; the manifest uses server `Last-Modified` plus the verified latest/revision dates.
- Excel COM was required for `.xls`; this is a local desktop dependency, not a packaged Python reader.
- No data audit has been approved; no transformation, reconciliation, statistical analysis or dashboard work was performed.
