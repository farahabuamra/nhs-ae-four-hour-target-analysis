# Decisions Log

Format: date | decision | reason.

- 2026-11-17 | Keep HRRP entirely deferred | Initial implementation is restricted to NHS England A&E data.
- 2026-11-17 | Use no new packages without approval | openpyxl is absent and package installation is not authorized.
- 2026-11-17 | Treat search-cached NHS page text as discovery evidence only | Direct official pages returned AWS WAF challenges, so direct links and file contents are unverified.
- 2026-11-17 | Keep Situation Report and ECDS datasets separate | Definitions, coverage, denominators, and provisional status may differ.
- 2026-11-17 | Stop before data audit approval | Advanced analysis is explicitly deferred by the project owner.
- 2026-11-17 | Use official WordPress REST API page records for URL discovery | Direct HTML is WAF-blocked but official page records expose exact upload links.
- 2026-11-17 | Use Excel COM read-only for `.xls` inspection | No Python `.xls` reader is installed and package installation is not authorized.
- 2026-11-17 | Use monthly A&E XLS `Provider Level Data` as primary source | It contains counts plus official percentage fields; the CSV export does not.
- 2026-11-17 | Keep ECDS and time-series outputs separate from monthly provider files | Provisional/experimental status and documented comparability caveats differ.
- 2026-11-18 | Use direct official WordPress REST API page records as evidence for publication metadata and official-source wording | Page records for IDs `117590` and `39152` were retrieved directly; earlier search cache remains discovery-only.
- 2026-11-18 | Preserve verbatim official source wording instead of the paraphrase "official source for four-hour performance and activity data" | Audit finding D4 required an exact quote and location; official wording says "which remains the official source of A&E reporting".
- 2026-11-18 | Use stdlib OLE/BIFF parsing for April–July 2026 sheet-list verification | Excel COM was unreliable and no `.xls` reader package is installed; `BOUNDSHEET` records were read directly from original files without modification.
- 2026-11-18 | Define one prepared row as one provider code in one reporting month | This preserves the monthly workbook grain without inventing provider continuity or deduplicating codes.
- 2026-11-18 | Keep the official England row in a separate national table | The provider table must not replace the published national aggregate with a reconstructed sum.
- 2026-11-18 | Limit the core prepared table to 2025-03 through 2026-08 | This matches the stated investigation window; September and October 2026 remain untouched in `data/raw`.
- 2026-11-18 | Preserve official four-hour percentages and label derived columns separately | Official values remain authoritative; derived values are comparison/validation aids only.
- 2026-11-18 | Treat `-` or blank percentage cells with zero denominators as `not_applicable_zero_denominator` | The monthly XLS uses `-` for these cases; they are not missing data and must not be imputed.
- 2026-11-18 | Reuse `src/validation/xls_reader.py` for Phase 4 preparation | The stdlib parser is already validated against all 20 monthly workbooks and no package installation is authorized.
- 2026-11-18 | Treat duplicate provider codes, arithmetic mismatches and provider-sum mismatches as pipeline failures | Phase 3 showed zero such issues; any future occurrence must be investigated rather than silently corrected.
- 2026-11-18 | Keep ECDS and England Time Series outside the primary provider-month dataset | Their coverage, denominators and caveats are not equivalent to the monthly Situation Report.
- 2026-11-18 | Stop at prepared tables and post-transformation validation | Statistical analysis, trend interpretation and attribution are not part of Phase 4.
- 2026-11-18 | Use approved Phase 4 prepared tables only for Phase 5 | Core period 2025-03 to 2026-08; raw and prepared files were not modified.
- 2026-11-18 | Use installed pandas, numpy and matplotlib; reuse stdlib OLE/BIFF reader for context data | No new package installation was authorized; Pillow was already installed and used only for GIF assembly.
- 2026-11-18 | Treat zero-denominator percentages as not applicable in all statistics | They are not zero performance and must not be imputed.
- 2026-11-18 | Use matched calendar months, within-provider first differences and predefined unusual-period thresholds | Limit seasonality and composition effects without relabelling months after seeing the result.
- 2026-11-18 | Decompose all-type change into within-type, type-mix and interaction components | Distinguish genuine within-type improvement from attendance-mix effects.
- 2026-11-18 | Use England Time Series only as separately labelled historical context | Different adjustments and comparability caveats make direct merging invalid.
- 2026-11-18 | Make no financial-incentive or causal claim | No incentive, tariff, penalty, contract or policy variable exists in the prepared data.
- 2026-11-18 | Stop after Phase 5 findings and exploratory visual assets until explicitly approved | User instruction at that stage; superseded later the same day by explicit Phase 6 approval.
- 2026-11-18 | Proceed with Phase 6 using approved Phase 5 outputs only | No new research question, no Phase 5 rerun and no raw or prepared file modification.
- 2026-11-18 | Build six final charts and four final presentation tables | Make the YouTube visual story publish-ready while keeping every plotted value machine-readable.
- 2026-11-18 | Preserve the official four-hour wording and boundary ambiguity | Do not resolve `<4h` versus `within 4 hours` or imply a stronger inclusion rule than the source states.
- 2026-11-18 | Exclude causal, financial-incentive, service-quality, patient-outcome and patient-experience claims | The available data do not measure those constructs.
- 2026-11-18 | Capture genuine final outputs and label recreated walkthroughs honestly | No invented footage; initial unusable duplicate chart-viewer frames were discarded and recaptured from working console/File Explorer windows.
- 2026-11-18 | Final review passed and stop for user review | All 214 chart values reconciled, raw/prepared/Phase 5 outputs stayed unchanged, and no separate new phase was started.
