# Data

## What is committed
- `processed/`: the analysis-ready tables built in phase 4 (provider-month, national-month, coverage).
- `interim/`: validation and transformation metadata.

## What is not committed
`raw/` holds 46 original source files from NHS England (monthly A&E return XLS and CSV, England time series, ECDS). They are public and re-downloadable, so they are not stored in git. Every file is listed with its size, date and SHA-256 in [`../docs/source_manifest.csv`](../docs/source_manifest.csv).

## Getting the raw files
1. Open the NHS England pages listed in [`../docs/source_register.md`](../docs/source_register.md) (monthly A&E return, England time series, ECDS).
2. Download the files named in the manifest into `data/raw/` without renaming or editing them.
3. Check each file's SHA-256 against the manifest. Files that were revised later by NHS England will differ; record that rather than overwriting.

Note: NHS England's site blocks direct page scraping (web application firewall). The original acquisition read the official page records through the site's REST API; no downloader script is included.
