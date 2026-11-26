# When Metrics Become Targets — Project Charter

## Purpose

Investigate whether improvements in healthcare performance indicators necessarily reflect improvements in actual healthcare service quality.

## Primary case study

NHS England Emergency Department (A&E) performance.

## Central research question

Does meeting a performance target necessarily mean the healthcare system is performing better?

## Scope boundary

The US Hospital Readmissions Reduction Program (HRRP) is a secondary case study only. It is deferred and excluded from the initial implementation. Its datasets and conclusions must not be mixed with the NHS England case study.

## Initial research questions

1. How have A&E attendance volumes changed over time?
2. How has four-hour performance changed over the same period?
3. Are there periods where attendance volumes increase while performance also improves?
4. Does March 2026 show an unusual performance improvement?
5. Is there sufficient evidence to associate any improvement with financial incentives?
6. Did the apparent improvement persist in subsequent months?

These are research questions, not predetermined conclusions.

## Proposed stack

- Python for acquisition, cleaning, validation, and analysis.
- Pandas for data manipulation.
- DuckDB for local analytical storage and SQL transformations.
- SQL for analytical investigation.
- Matplotlib for exploratory visualizations.
- Git for version control.

No additional frameworks or dependencies will be introduced without approval.

## Working principles

- Preserve original source files.
- Record publication and revision dates.
- Distinguish NHS Situation Report and ECDS datasets.
- Document differences in definitions, coverage, and denominators.
- Never combine incompatible metrics.
- Never invent missing values or figures.
- Distinguish observations, hypotheses, and causal claims.
- Explain important analytical decisions.
- Ask before decisions that materially change research scope.
- Do not install packages or modify global configurations without approval.
- Do not begin advanced analysis until the data audit is reviewed and approved.

## Current status

Initialization and source-discovery stage only. No analytical results are claimed.
