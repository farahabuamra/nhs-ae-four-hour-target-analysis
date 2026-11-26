# Reproducibility notes

- The documented commands cover **phase 5 and phase 6 only**. No invocation commands are documented for acquisition, validation or preparation, and none are invented here.
- `data/raw/` is immutable in the original workspace and hash-checked. It is not committed; see `data/README.md`.
- `src/visualization/phase6_verify.py` was written for the original workspace: it checks specific file sizes and modification times of the phase 4 and phase 5 outputs. A fresh clone changes modification times, so the verifier can report differences that are not data differences. Compare `outputs/tables/` values instead, or rerun the phases in a clean checkout.
- Windows extended paths were used for long filenames. Behaviour on other systems is untested.
- Phase 6 logs were UTF-16 LE; earlier logs were UTF-8. Logs are not committed.
- Source URLs in the registers are recorded strings, not re-verified live responses.
