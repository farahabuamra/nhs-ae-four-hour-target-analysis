# When Metrics Become Targets: NHS England A&E Four-Hour Performance Investigation

> **Question:** does an improvement in a reported performance indicator necessarily mean the service itself improved?
> **Short answer:** not necessarily. The reported number was correct, but it was not the whole story.

A reproducible analysis of NHS England's four-hour Emergency Department (A&E) indicator, built on **official provider-level data** (March 2025 to August 2026, 18 months). The project preserves source definitions, keeps incompatible dataset families apart, reproduces the official percentages from published counts, and separates what the data **demonstrates**, **suggests** and **cannot establish**.

*ملخص بالعربية:* مؤشر الأربع ساعات تغيّر 0.09 نقطة بس خلال 18 شهر، لكن تحته قفزة مؤقتة بمارس 2026، وقوتين بتعاكسوا بعض، وقسم رئيسي (Type 1) أداؤه بعيد عن الرقم الإجمالي.

## Key findings

| Finding | Value |
|---|---|
| Official four-hour performance, March 2025 → August 2026 | 74.98% → 75.07% (**+0.09 percentage points**) |
| Peak | 77.11% in March 2026 (+3.06 pp vs February); 2.05 pp below peak by August |
| January → March 2026 rebound (+4.66 pp) | within-type +4.30, mix +0.43, interaction −0.07 |
| Full period (+0.09 pp) | within-type +0.279, mix −0.192, interaction −0.001 |
| August 2026, provider median | 77.34% (all types) vs **60.53%** (Type 1) |
| Providers at 95% or above, August 2026 | 30.22% (all types) vs **0.0%** (Type 1) |
| Volume vs performance | depends on the level of analysis: monthly levels +0.37 (interval includes zero), matched months −0.92 (6 pairs), provider-month −0.55, within-provider +0.12 |

**What this does *not* show:** clinical quality, patient outcomes, safety, patient experience, or any link to financial incentives or policy. The data contains no variables to test those.

![Trend](outputs/figures/phase6_fig1_performance_trend.png)
![Decomposition](outputs/figures/phase6_fig4_decomposition.png)
![Department types](outputs/figures/phase6_fig5_department_types.png)

## How the analysis was done

1. **Source discovery and acquisition:** 46 official files from NHS England (monthly A&E return XLS and CSV, England time series, ECDS), recorded with size, date and SHA-256 in [`docs/source_manifest.csv`](docs/source_manifest.csv).
2. **Validation:** manifest integrity, XLS vs CSV count reconciliation, official percentages reproduced from published counts.
3. **Preparation:** provider-month, national-month and coverage tables. 4,904 percentage cells with a zero denominator are kept as *not applicable*, never as 0%. Type 1 is defined for roughly 120 of about 190 providers per month. A 183-provider balanced panel is used for provider-level work.
4. **Analysis:** trend and volume analysis, shift-share (within-type / mix / interaction) decomposition, department-type and provider-spread comparison, and association analysis at four levels.
5. **Communication:** six final charts, four final tables, a claim-evidence table, and verification scripts.

Datasets that measure different things (for example ECDS vs the monthly return) are **not merged**; they are used only for verification and context.

## Repository structure

```text
.
├── README.md
├── requirements.txt
├── data/
│   ├── README.md          how to obtain the raw files (not committed)
│   ├── interim/           validation and transformation metadata
│   └── processed/         analysis-ready CSVs (provider-month, national-month, coverage)
├── docs/                  charter, registers, data dictionary, phase reports, final report
├── outputs/
│   ├── figures/           final charts
│   └── tables/            result tables (CSV/JSON)
└── src/
    ├── validation/        XLS reader and source validation
    ├── preparation/       analysis dataset builder
    ├── analysis/          phase 5 analysis
    └── visualization/     chart style, builder, final verifier
```

Start with [`docs/phase_6_final_report.md`](docs/phase_6_final_report.md) and [`docs/phase_6_executive_summary.md`](docs/phase_6_executive_summary.md).

## Reproducing

Python 3.12 and the pinned packages in `requirements.txt`. The raw data is not in this repository; see [`data/README.md`](data/README.md) and [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md) before running anything. Documented commands (from the repository root, PowerShell):

```powershell
python -B src/analysis/phase5_analysis.py

$env:PYTHONIOENCODING="utf-8"
python -B src/visualization/phase6_build_visuals.py
python -B src/visualization/phase6_verify.py
```

## Limitations

- 18 months only; the latest months are provisional and can be revised by NHS England.
- No clinical-outcome, patient-experience, staffing, capacity or incentive data.
- The exact boundary wording of the four-hour measure ("4 hours or less" vs "under 4 hours") differs between source files and is recorded rather than resolved.
- Portability beyond Windows (long-path handling) is not established.

## Data and licence

- **Data:** published by NHS England. The source data is public-sector information; check the licence statement on each NHS England source page (normally the Open Government Licence v3.0) and keep the attribution. Raw files are not redistributed here.
- **Code:** MIT (see [`LICENSE`](LICENSE)). Documents and figures: CC BY 4.0 unless stated otherwise.

## Process note

This project was built with AI-assisted tooling under written working protocols. Every figure in the final report is traceable to a table in `outputs/tables/` and checked by `src/visualization/phase6_verify.py`.

## Author

Farah AbuAmra
