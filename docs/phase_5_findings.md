# Phase 5 — Analytical Investigation Findings

Investigation: does improvement in reported A&E performance necessarily indicate improvement in healthcare service performance?

Core period: March 2025–August 2026 (18 months). Primary data: approved Phase 4 prepared tables only. ECDS was not used. England Time Series appears only in one clearly labelled context table. No raw or prepared file was modified.

Reproduce with `python -B src/analysis/phase5_analysis.py` from `healthcare-performance-investigation/`.

## Metric definitions

Full machine-readable definitions are in `outputs/tables/phase5_metric_definitions.csv`.

- **Official all-type four-hour performance**: `pct_in_4h_all_official` from the national monthly table, displayed in percent. Numerator `under4_total`, denominator `attendances_total`. This is the source-reported measure.
- **Independently derived performance**: `pct_in_4h_all_derived` = `under4_total / attendances_total`. It equals the official value in all 18 months (difference 0), so it is a reproduction, not a competing measure.
- **Type-specific official performance**: `pct_in_4h_typeN_official`, numerator `under4_typeN`, denominator `attendances_typeN`.
- **Attendance volume**: official `attendances_total`; type shares are `attendances_typeN / attendances_total`.
- **Change measures**: month-to-month volume change in percent, month-to-month performance change in percentage points (pp), and matched-calendar-month change (same month suffix in 2026 versus 2025).
- **Not-applicable values**: provider cells with a zero denominator remain blank with status `not_applicable_zero_denominator`; they are excluded from every performance statistic and are never treated as 0% performance.
- **Decomposition**: change in the all-type percentage split into within-type, type-mix and interaction effects using start/end attendance shares. The three components sum to the observed all-type change to floating-point precision (check rows in `phase5_composition_decomposition.csv`).

## Q1 — How did monthly attendance volumes change?

- Official England attendances started at 2,389,064 (March 2025) and ended at 2,344,278 (August 2026), a fall of 1.87%.
- The series was volatile rather than steadily declining. The low was 2,117,450 in February 2026 and the high was 2,487,218 in July 2026.
- February 2026 was 8.70% below January; March 2026 was 14.87% above February. March 2026 is the only month meeting either predefined unusual-period criterion (volume z = 2.73 and outside the 1.5×IQR fence). February 2026 was large but inside the thresholds (z = -1.61), so it is not relabelled as an outlier after the fact.
- Calendar-month-matched comparison: every March–August 2026 month had higher volume than the same month in 2025, from +1.81% (March) to +3.68% (June), mean +2.81%. The headline start-to-end fall therefore depends on which months are compared; it is not a uniform reduction.

Evidence: `phase5_monthly_trends.csv`, `phase5_monthly_changes.csv`, `phase5_matched_months.csv`, `phase5_notable_periods.csv`, `phase5_fig1_monthly_attendances.png`.

## Q2 — How did the official four-hour measure change?

- Official all-type performance started at 74.98%, ended at 75.07% (net +0.09 pp), peaked at 77.11% in March 2026 and was lowest at 72.45% in January 2026.
- Official Type 1 performance started at 60.92%, ended at 61.11% (+0.19 pp), and followed the same pattern (January low 57.32%, March peak 64.09%).
- Matched-calendar-month changes average +0.37 pp all-type and +0.77 pp Type 1, but the sign reverses after May 2026 (March +2.13 pp, April +2.15 pp, May +0.30 pp, then June -0.53 pp, July -1.03 pp, August -0.81 pp).
- Historical context only: the annual England Time Series records 93.6% all-type in 2014-15, 84.2% in 2019-20, 72.1% in 2023-24, 73.9% in 2024-25 and 74.9% in 2025-26. This is a differently adjusted annual series with documented comparability caveats; it is not merged with the monthly analysis.

Evidence: `phase5_monthly_trends.csv`, `phase5_matched_months.csv`, `phase5_historical_context.csv`, `phase5_fig2_four_hour_performance.png`.

## Q3 — Did volume and performance move together?

The relationship is more complex than "more attendances, better performance":

| Level of analysis | n | Pearson r | 95% CI | Reading |
|---|---:|---:|---|---|
| Monthly levels | 18 | 0.374 | -0.112 to 0.716 | Positive but compatible with no association |
| Monthly changes | 17 | 0.352 | -0.155 to 0.712 | Positive point estimate, wide uncertainty; Spearman rho is -0.025 |
| Matched calendar-month changes | 6 | -0.920 | -0.991 to -0.430 | Strong negative in this small subset |
| Provider-month, balanced panel, reported rows | 3,131 | -0.546 | -0.570 to -0.521 | Larger providers tend to report lower percentages |
| Within-provider monthly changes | 2,956 | 0.117 | 0.081 to 0.152 | Weak positive once provider identity is held constant |
| Provider start-to-end changes, reported endpoints | 174 | 0.171 | 0.023 to 0.312 | Weak positive cross-sectional association |

These are not contradictory: they answer different questions. The negative provider-month association is largely a between-provider composition pattern (Type 1 major departments have much lower percentages than Type 3 minor units). Within-provider changes show only a weak positive association. Monthly aggregates are dominated by a small number of unusual months; the rank-based monthly-change estimate is essentially zero. No analysis here establishes that volume changes cause performance changes.

- Composition decomposition, January 2026 low to March 2026 peak: +4.66 pp total = +4.30 pp within-type improvement, +0.43 pp type-mix, -0.07 pp interaction. The rebound was mostly genuine within-type improvement, not a reporting-mix artefact.
- Composition decomposition, March 2025 to August 2026: +0.09 pp total = +0.28 pp within-type, -0.19 pp type-mix, -0.001 pp interaction. The small net gain is largely offset by an unfavourable change in attendance mix (a slightly larger Type 1 share, which has a lower four-hour percentage).

Evidence: `phase5_relationships.csv`, `phase5_composition_decomposition.csv`, `phase5_fig3_volume_vs_performance.png`.

## Q4 — Notable changes or unusual periods?

Using fixed criteria (|z| >= 2 or outside 1.5×IQR fences on month-to-month changes), March 2026 is flagged on all three metrics: volume +14.87%, all-type performance +3.06 pp, Type 1 performance +4.71 pp. It follows the February volume trough and the January performance low. March and April 2026 are the only months with all-type performance above 76.5%. Performance then fell in May, June and August, returning close to the March 2025 starting level.

Provider coverage changed during the period: 190–201 providers per month, 205 distinct codes overall, 183 present in all 18 months. April 2026 had nine fewer provider codes than March. The official national totals do not depend on provider sums (zero difference in all 18 months in Phase 4 and in `phase5_coverage_check.csv`), so the national trend is not a product of provider entry or exit. Provider-level comparisons use the 183-provider balanced panel, and zero-denominator percentages are excluded rather than imputed.

Evidence: `phase5_notable_periods.csv`, `phase5_coverage_check.csv`, `phase5_provider_distribution.csv`, `phase5_fig4_provider_type1_distribution.png`.

## Q5 — Did the improvement persist?

No. The March 2026 peak was 2.05 pp above August 2026. All-type performance fell in three of the five months after the peak and ended 0.09 pp above its March 2025 starting value. The matched March–August pairs also show the advantage present in March and April 2026 disappearing and reversing from June 2026 onward. The observed improvement was temporary in this window; the data cannot say whether it will return.

## Q6 — What can the evidence establish about reported performance and actual service quality?

Supported:

- The official measure and the independent calculation agree exactly at national level, so the reported percentage faithfully reflects its stated numerator and denominator.
- Within the period, the headline all-type percentage can rise or fall because of genuine within-type changes, changes in the attendance mix, or both. The two decompositions above quantify each component.
- The all-type aggregate masks substantial heterogeneity: in August 2026 the median provider all-type percentage was 77.3%, while the median of the 120 providers with a defined Type 1 percentage was 60.5%. Only 0% of those Type 1 providers reached 95%, compared with 30.2% of providers on the all-type measure.
- A higher four-hour percentage is not by itself evidence of better clinical outcomes, patient experience, safety, or timeliness elsewhere in the pathway. No patient-level outcome, experience, mortality, or waiting-time-beyond-four-hours outcome was analysed.

Not established:

- That a better reported four-hour metric means better actual service quality.
- That changes in volume, mix, or reporting alone explain all movement in the metric.
- That any observed change reflects a change in clinical effort or quality of care.

The measure is an administrative process indicator with a specific boundary ("< 4 hours" / "4 hours or less" / "within 4 hours" wording remains unresolved in the source definitions). It is a partial view of service performance, not a direct quality measure.

## Q7 — Financial incentives?

There is no evidence in this dataset with which to associate any change with financial incentives. The prepared tables contain no payment, tariff, penalty, target-incentive, contract or policy variables. The fact that March/April 2026 coincides with a reporting-year boundary is a temporal coincidence, not evidence of an incentive effect. Any statement that the March 2026 rebound was caused by financial incentives would be an unsupported causal claim and is not made here. Establishing such a link would require explicitly linked incentive or policy data, a defined exposure, and a design that can separate the incentive from seasonality, demand, reporting changes and other simultaneous changes.

## Uncertainty, limitations and alternative explanations

- Eighteen monthly observations give limited statistical power; several confidence intervals include zero.
- Seasonality is not removed by month-to-month analysis; matched-month comparison is the limited corrective used here, with six pairs.
- Provider coverage changes; the balanced panel mitigates but does not eliminate composition effects.
- 4,904 provider-month official percentages are not applicable because of zero denominators, concentrated in Type 2 (2,875) and Type 1 (1,364). Type 1 percentages are defined for only about 120 of roughly 190 providers per month, so Type 1 findings describe a selected subset.
- Revision status is file-specific; later months were revised on 12 November 2026. Whether improved figures survive further revision remains unknown.
- Source definitions and exact four-hour boundary wording remain unresolved.
- Historical context comes from a differently adjusted annual series and is not directly comparable.
- Plausible alternative explanations for the March 2026 peak include seasonal demand patterns, operational recovery from the January trough, changes in attendance mix, and reporting or revision effects. These cannot be separated with the available variables.

## Supported versus unsupported claims

**Supported:** volumes fluctuated with a February trough and March rebound; the net all-type change over the core period is near zero; the March 2026 improvement was not sustained; within-type improvement drove the rebound; the reported official percentage reproduces the stated counts; the all-type headline conceals much weaker Type 1 results.

**Unsupported:** improvement in the headline measure proves better service quality; the March 2026 peak was caused by financial incentives; volume alone determines performance; the current level is a return to pre-2019 performance; any causal attribution to a specific policy or payment.

## Assessment for Phase 6

Analytical outputs, exploratory charts, definitions and caveats are complete for the stated research question. The evidence supports a careful "not necessarily" answer with explicit limits. Phase 5 is ready for review and approval. No Phase 6 presentation, dashboard or final narrative work was started.
