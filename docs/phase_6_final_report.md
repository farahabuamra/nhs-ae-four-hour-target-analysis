# Phase 6 — Final Research Report

**Investigation:** When metrics become targets: does improvement in reported A&E performance necessarily indicate improvement in healthcare service performance?

**Case study:** NHS England A&E attendances, March 2025–August 2026.

**Status:** Final report for project completion. Built only from the reviewed and approved Phase 5 findings and outputs. No new analysis was introduced.

## Executive answer

**No, not necessarily.** The reported four-hour performance measure moved very little over the whole period: from `74.97982473470782%` in March 2025 to `75.06596913847248%` in August 2026, a net change of `+0.08614440376466348` percentage points, or about **+0.09 pp** after rounding.

That near-flat net change hides a volatile path. Performance fell to `72.4512093324871%` in January 2026, jumped to `77.11148259734108%` in March 2026, then fell back. By August 2026 it was `2.045513458868598 pp` below the March peak and only marginally above the starting point.

The evidence supports a careful answer: the official percentage reliably reflects its stated counts, and the March rebound was mostly within-type improvement rather than a reporting artefact. But the measure is an administrative process indicator, not a direct measure of clinical quality, patient outcomes or patient experience. The data cannot establish that a higher reported percentage means better care.

## 1. Research question and scope

### Core question

> Does improvement in reported A&E performance necessarily indicate improvement in healthcare service performance?

### What this report covers

- The official England monthly four-hour performance series from March 2025 to August 2026.
- Monthly attendance volumes and their relationship with the reported measure.
- The March 2026 peak and what happened afterwards.
- Decomposition of the all-type percentage into within-type, type-mix and interaction effects.
- Differences between A&E department types.
- The limits of the four-hour indicator as a proxy for service quality.

### What this report does not cover

- No new research questions were added in Phase 6.
- No causal claim about financial incentives, policy, payment or target pressure is made.
- No claim is made about clinical quality, patient outcomes, safety or patient experience.
- ECDS data and the monthly Situation Report are not merged.
- September and October 2026 are outside the approved core period and remain untouched.

## 2. Data sources and methodology

### Data sources

- **Primary source:** NHS England monthly A&E Situation Report files, `Provider Level Data` sheet.
- **Approved prepared data:** `data/processed/phase4_provider_monthly.csv`, `data/processed/phase4_national_monthly.csv`, and `data/processed/phase4_monthly_coverage.csv`.
- **Approved analysis outputs:** the reviewed Phase 5 tables in `outputs/tables/phase5_*.csv`, `outputs/tables/phase5_summary.json`, and `docs/phase_5_findings.md`.
- **Context only:** the England Time Series annual series was used in Phase 5 for a clearly labelled historical context table. It was not merged into the monthly analysis.

Source metadata, file hashes and download provenance are recorded in `docs/source_manifest.csv`. Field mapping and definition decisions are recorded in `docs/data_dictionary.md` and `data/interim/phase4_field_mapping.csv`.

### Official indicator wording

The source workbook labels include `Percentage in 4 hours or less (all)`, `Percentage in 4 hours or less (type 1)`, and count groups such as `A&E attendances < 4 hours` and `Total Attendances < 4 hours`. Official prose also uses `within four hours of arrival`.

The exact boundary at four hours remains unresolved because the authoritative definition was not available for text extraction in this project. This report preserves the official wording and does not decide whether a wait of exactly four hours is included in both `within` and `or less`.

### Measures

- **Official all-type performance:** `pct_in_4h_all_official`, numerator `under4_total`, denominator `attendances_total`.
- **Derived check:** `under4_total / attendances_total`. It matched the official value in all 18 months, with a maximum absolute difference of `0`.
- **Type-specific performance:** type 1, type 2 and type 3 percentages use their own attendance denominators.
- **Change:** month-to-month changes are in percentage points; volume changes are in percent.
- **Matched comparison:** the same calendar month in 2025 and 2026, limited to March–August, to reduce seasonal distortion.
- **Zero denominators:** provider cells with a zero denominator are marked `not_applicable_zero_denominator` and excluded from performance statistics. They are never treated as 0% performance.

### Decomposition method

The all-type percentage can be written as a weighted average:

`P = share_type1 × p_type1 + share_type2 × p_type2 + share_type3 × p_type3`

The change between two months is split exactly into:

- **Within-type effect:** how much each type's own percentage changed, weighted by its starting attendance share.
- **Mix effect:** how much the change in attendance shares contributed, using starting type percentages.
- **Interaction effect:** the joint effect of shares and percentages both changing.

This is a descriptive accounting identity, not a causal model.

## 3. Key findings

### 3.1 The headline is near-flat, not a sustained improvement

- March 2025: `74.97982473470782%`.
- August 2026: `75.06596913847248%`.
- Net change: `75.06596913847248 - 74.97982473470782 = 0.08614440376466348 pp`, rounded to **+0.09 pp**.
- The official and independently derived percentages agree exactly in all 18 months.

The headline number therefore faithfully reflects the published counts. It does not, by itself, tell us whether care improved.

Evidence: `outputs/tables/phase6_headline_metrics.csv`, `outputs/tables/phase5_summary.json`, `outputs/tables/phase5_monthly_trends.csv`.

### 3.2 March 2026 was a real peak in the reported measure, but it did not persist

- January 2026 low: `72.4512093324871%`.
- March 2026 peak: `77.11148259734108%`.
- March 2026 month-to-month change: `+3.0561802289262374 pp`.
- March 2026 Type 1 month-to-month change: `+4.710472732712333 pp`.
- March 2026 volume change: `+14.867977992396519%`.
- March 2026 was the only month flagged by the predefined unusual-period rules.
- By August 2026, performance was `2.045513458868598 pp` below the March peak.

Matched calendar-month comparisons show the same reversal:

| Month | 2025 (%) | 2026 (%) | 2026 minus 2025 (pp) |
|---|---:|---:|---:|
| March | 74.9798 | 77.1115 | +2.1317 |
| April | 74.7838 | 76.9352 | +2.1514 |
| May | 75.4024 | 75.7041 | +0.3017 |
| June | 75.5565 | 75.0296 | -0.5269 |
| July | 76.4078 | 75.3735 | -1.0343 |
| August | 75.8762 | 75.0660 | -0.8102 |

The temporary nature of the peak is central to the answer: a short-lived rise is not evidence of a sustained shift in the underlying process measured by the indicator.

Evidence: `outputs/tables/phase5_monthly_changes.csv`, `outputs/tables/phase5_notable_periods.csv`, `outputs/tables/phase5_matched_months.csv`.

### 3.3 Attendance volume did not move in a simple direction

- Attendances started at `2,389,064` and ended at `2,344,278`, a net fall of `-1.8746253762980003%`.
- The series was volatile: the low was `2,117,450` in February 2026 and the high was `2,487,218` in July 2026.
- All six matched March–August pairs had higher volume in 2026 than in 2025; mean matched volume change was `+2.81466203775463%`.

The start-to-end fall therefore depends on the endpoints chosen. It is not evidence of a steady reduction in demand.

Evidence: `outputs/tables/phase5_summary.json`, `outputs/tables/phase5_monthly_trends.csv`, `outputs/tables/phase5_matched_months.csv`.

### 3.4 Within-type improvement drove the rebound; mix partly offset the net gain

For January 2026 low to March 2026 peak:

| Component | Contribution (pp) |
|---|---:|
| Within-type | `+4.29892666863843` |
| Type mix | `+0.4317608688926643` |
| Interaction | `-0.07041427267710752` |
| Observed total | `+4.660273264853984` |

The rebound was mostly genuine improvement within department types, not just a change in the attendance mix.

For March 2025 to August 2026:

| Component | Contribution (pp) |
|---|---:|
| Within-type | `+0.2789655921368598` |
| Type mix | `-0.1917085729668913` |
| Interaction | `-0.001112615405304347` |
| Observed total | `+0.08614440376466348` |

Over the full period, positive within-type movement was largely offset by an unfavourable change in attendance mix. Type 1 has a lower four-hour percentage and its share rose slightly; that pulls the all-type headline down.

The components reconcile to the observed change with checks of `6.52e-16` and `2.66e-15`, i.e. floating-point precision.

Evidence: `outputs/tables/phase5_composition_decomposition.csv`.

### 3.5 The all-type headline hides large department-type differences

- Type 1 is major A&E departments; Type 2 is single-specialty departments; Type 3 is other A&E or minor injury units.
- Nationally, Type 1 performance was much lower than Type 2 and Type 3 throughout the period.
- In August 2026, the median provider all-type percentage was `77.3369999265495%`, while the median among providers with a defined Type 1 percentage was `60.52566573951163%`.
- Also in August 2026, `30.21978021978022%` of reporting providers reached at least 95% on the all-type measure, compared with `0%` of providers with a defined Type 1 percentage.

These are reported providers only. Type 1 percentages are undefined where Type 1 attendance denominators are zero; those cells were excluded, not treated as failures.

Evidence: `outputs/tables/phase5_monthly_trends.csv`, `outputs/tables/phase5_provider_distribution.csv`, `outputs/tables/phase5_coverage_check.csv`.

### 3.6 Associations depend on the level of analysis

The relationship between volume and reported performance is not a single number:

| Level | n | Pearson r | 95% CI |
|---|---:|---:|---|
| Monthly levels | 18 | +0.374 | -0.112 to 0.716 |
| Monthly changes | 17 | +0.352 | -0.155 to 0.712 |
| Matched-month changes | 6 | -0.920 | -0.991 to -0.430 |
| Provider-month, reported rows | 3,131 | -0.546 | -0.570 to -0.521 |
| Within-provider changes | 2,956 | +0.117 | +0.081 to +0.152 |
| Provider start-to-end changes | 174 | +0.171 | +0.023 to +0.312 |

These results answer different questions. The negative provider-level association is largely a composition pattern: larger major departments tend to report lower percentages than minor units. Within-provider changes show only a weak positive association. None of these associations establishes causation.

Evidence: `outputs/tables/phase5_relationships.csv`.

## 4. Visual evidence

| Chart | What it communicates |
|---|---|
| `outputs/figures/phase6_fig1_performance_trend.png` | The near-flat net result, January low, March peak and August endpoint. |
| `outputs/figures/phase6_fig2_volume_and_performance.png` | Attendance volume and performance on aligned but separately scaled panels; bars start at zero. |
| `outputs/figures/phase6_fig3_march_peak_reversal.png` | The March 2026 peak, subsequent fall and matched-month reversal. |
| `outputs/figures/phase6_fig4_decomposition.png` | Within-type, mix and interaction contributions for both comparisons. |
| `outputs/figures/phase6_fig5_department_types.png` | National type-specific performance and the August 2026 provider spread for all versus Type 1. |
| `outputs/figures/phase6_fig6_association_levels.png` | Volume-performance correlations by level of analysis, with 95% intervals. |

Machine-readable plotted values are in `outputs/tables/phase6_chart_values.csv`; chart purposes and sources are in `outputs/tables/phase6_chart_manifest.csv`.

## 5. Interpretation

### What the data demonstrates

- The official percentage reproduces the stated numerator and denominator.
- The headline change over the approved period was approximately +0.09 pp.
- The March 2026 rise was followed by a decline of just over 2 pp from the peak.
- The January-to-March rebound was mainly within-type improvement.
- The all-type aggregate conceals substantially lower reported Type 1 performance.
- Provider zero-denominator cells were excluded rather than imputed.

### What the data suggests

- A short-lived improvement in the reported measure should not be treated as a durable change.
- Attendance mix can offset genuine within-type improvement at the all-type level.
- A single correlation between volume and performance is misleading unless the level of analysis is specified.
- The four-hour measure is a partial view of A&E activity, not a complete picture of service performance.

### What cannot be established

- That better reported four-hour performance means better clinical quality, patient outcomes, safety or patient experience.
- That the March 2026 rebound was caused by financial incentives, target pressure or policy.
- That no incentives existed; the prepared data simply contain no variables with which to test that claim.
- That volume, mix or reporting changes fully explain all movement in the metric.
- Whether the observed improvement would survive later revisions.

No causal attribution is made. The prepared tables contain no payment, tariff, penalty, contract or policy variables.

## 6. Limitations

1. **Boundary ambiguity.** The exact four-hour boundary is unresolved. Source labels vary between `<4 hours`, `4 hours or less` and `within four hours`. This report preserves those labels.
2. **Short series.** Eighteen monthly observations limit statistical power; several confidence intervals include zero.
3. **Seasonality.** Month-to-month analysis does not remove seasonality. Matched-month comparison is a limited corrective with only six pairs.
4. **Coverage changes.** Provider counts ranged from 190 to 201 per month; 205 distinct codes appeared and 183 were present in all months. Provider-level comparisons use the balanced panel where appropriate.
5. **Zero denominators.** 4,904 provider-month percentage cells are not applicable because their denominators are zero. They are excluded, never treated as 0%.
6. **Revision status.** Later months were revised on 12 November 2026. Whether figures survive further revision is unknown.
7. **Different source families.** ECDS and the England Time Series have different coverage, denominators and caveats; they were not merged with the monthly Situation Report.
8. **No outcome data.** No patient-level outcome, experience, mortality or broader waiting-time measure was analysed.
9. **Context is not comparable.** Annual historical context uses a differently adjusted series and is not directly comparable with the monthly analysis.

## 7. Conclusions

The reported A&E four-hour percentage did improve markedly for a short period in early 2026, but the improvement did not persist. Over the full March 2025–August 2026 window, the net change was only about +0.09 pp. The March rebound was mostly within-type improvement, but the small net gain was partly offset by attendance-mix change. The all-type headline also conceals much weaker Type 1 results.

The investigation therefore answers the central question with **not necessarily**. The measure is useful for describing one aspect of A&E performance against a published process standard. It is not a direct measure of healthcare quality, patient outcomes or patient experience, and the available evidence cannot support causal claims about incentives or quality improvement.

## 8. Source references

- `docs/project_charter.md` — research questions and scope.
- `docs/source_manifest.csv` — source files, hashes, sizes and provenance.
- `docs/workbook_inspection_report.md` — workbook structure and official labels.
- `docs/data_dictionary.md` — field mapping, official wording and definition risks.
- `data/interim/phase4_field_mapping.csv` — applied field mapping.
- `data/interim/phase4_post_validation.json` — Phase 4 validation checks.
- `docs/phase_5_findings.md` — approved analytical findings.
- `outputs/tables/phase5_*.csv` and `outputs/tables/phase5_summary.json` — approved analytical evidence.
- `outputs/tables/phase6_*.csv` — final presentation tables and chart source values.
- `outputs/figures/phase6_fig*.png` — final charts.

## 9. Reproducibility

See `docs/phase_6_status_reproducibility.md` for the final project status, exact commands and file inventory. Phase 6 reads Phase 5 outputs only; it does not rerun the investigation or modify raw or prepared data.
