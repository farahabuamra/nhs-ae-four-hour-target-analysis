# Phase 6 — Final Project Status and Reproducibility Guide

**Project status:** complete. Phase 6 final visualizations, research narrative, executive summary, visual capture and final review are complete. No further phase is pending.

## Final deliverables

### Scripts

- `src/visualization/phase6_chart_style.py` — shared typography, colours, source notes and export settings.
- `src/visualization/phase6_build_visuals.py` — reads approved Phase 5 outputs and builds all final charts and presentation tables.
- `src/visualization/phase6_verify.py` — read-only final review of chart values, report statements, source references, file integrity and raw/provenance checks.

### Charts

- `outputs/figures/phase6_fig1_performance_trend.png`
- `outputs/figures/phase6_fig2_volume_and_performance.png`
- `outputs/figures/phase6_fig3_march_peak_reversal.png`
- `outputs/figures/phase6_fig4_decomposition.png`
- `outputs/figures/phase6_fig5_department_types.png`
- `outputs/figures/phase6_fig6_association_levels.png`

All final charts are 2933 × 1650 pixels at 220 dpi, suitable for YouTube editing.

### Final tables

- `outputs/tables/phase6_headline_metrics.csv`
- `outputs/tables/phase6_chart_values.csv`
- `outputs/tables/phase6_chart_manifest.csv`
- `outputs/tables/phase6_claim_evidence.csv`

### Reports

- `docs/phase_6_final_report.md`
- `docs/phase_6_executive_summary.md`
- `docs/phase_6_status_reproducibility.md` — this file.

### Logs

- `logs/phase6_visualization_stdout.txt`
- `logs/phase6_verification_stdout.txt`

## Reproduce Phase 6

Phase 6 requires the already approved Phase 5 outputs. It does not rerun the investigation and does not modify raw, prepared or Phase 5 files.

From `healthcare-performance-investigation/`:

```powershell
$env:PYTHONIOENCODING="utf-8"
$env:PYTHONDONTWRITEBYTECODE="1"
python -B src/visualization/phase6_build_visuals.py
python -B src/visualization/phase6_verify.py
```

No package installation was performed. Python 3.12.10, pandas 3.0.3, numpy 2.4.6, matplotlib 3.11.2 and Pillow 13.0.0 were already available. Pillow was used only to assemble visual-capture GIFs.

## Full workflow context

1. Phase 2 acquired 46 official source files into `data/raw/` with manifest hashes in `docs/source_manifest.csv`.
2. Phase 3 validated integrity, schema, arithmetic and source-family separation.
3. Phase 4 prepared `data/processed/phase4_provider_monthly.csv`, `phase4_national_monthly.csv` and `phase4_monthly_coverage.csv`.
4. Phase 5 produced the approved analysis in `docs/phase_5_findings.md`, `outputs/tables/phase5_*.csv` and `outputs/figures/phase5_fig*.png`.
5. Phase 6 produced the final presentation layer from Phase 5 outputs only.

Do not rerun earlier phases unless deliberately rebuilding the entire project from raw files.

## Data integrity

- Raw files: 46 manifest rows; hashes and sizes verified during the final review.
- Phase 4 outputs: unchanged sizes and modification times.
- Phase 5 outputs: read-only inputs to Phase 6.
- Phase 6 scripts write only to `outputs/tables`, `outputs/figures` and `logs`.

## Visual assets

Captured on 2026-11-18 under `../visual_assets/ongoing_phases/phase_6_final_presentation/`:

- `screenshots/2026-11-18_phase6_generation_log.png`
- `screenshots/2026-11-18_phase6_final_charts_folder.png`
- `screenshots/2026-11-18_phase6_final_tables_folder.png`
- `screenshots/2026-11-18_phase6_report_walkthrough.png`
- `screenshots/2026-11-18_phase6_executive_summary.png`
- `screenshots/2026-11-18_phase6_claim_classification.png`
- `screenshots/2026-11-18_phase6_project_structure.png`
- `screenshots/2026-11-18_phase6_quality_review.png`
- `recordings/2026-11-18_phase6_report_walkthrough.gif`
- `recordings/2026-11-18_phase6_completed_workflow.gif`

These are genuine captures of real project outputs. Console captures are recreated walkthroughs of completed work, not invented execution footage. The final chart PNGs themselves are the highest-quality visual deliverables.

## Final answer in one line

The reported four-hour metric did not necessarily indicate better service performance: the net change was about +0.09 pp, the March 2026 improvement was temporary, within-type improvement drove the rebound, the all-type headline hides weaker Type 1 results, and no outcome or incentive claim is supported by the available data.
