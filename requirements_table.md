# Assignment requirements and status

Statuses describe the current project artifacts. “Partial” and “Not verified” items must not be presented as complete.

| Assignment requirement | Evidence | Status and qualification |
|---|---|---|
| Audit the data and exclude post-completion leakage | `src/data_audit.py`, `src/preprocessing.py`, `reports/data_audit.json`, `reports/leakage_experiment.csv` | Implemented; leakage columns are listed with rationale in `decisions.md`. |
| Compare random, temporal, and tenant-grouped validation | `src/train.py`, `reports/model_comparison.csv`, `reports/results_table.md` | Comparisons are generated. Production model selection still chooses the champion using random-split cost; the month-separated Jan–Apr/May/June design is not implemented as the production evaluation path. |
| Evaluate at least three model families against a baseline and by cost | `src/models.py`, `src/train.py`, `reports/results_table.md` | Implemented; current saved champion is XGBoost. |
| Calibrate probabilities and report Brier score, ECE, and reliability | `src/train.py`, `reports/calibration_metrics.csv`, `reports/reliability_diagram.png` | Calibration and reporting implemented. The current before/after metrics worsen, and both are measured on the same validation partition; this is not independent calibration evidence. |
| Derive the cost-based alert threshold and support review/abstention | `src/decision_engine.py`, `api/main.py`, `decisions.md` | Implemented. The validation review share is 0/8,000 (0.0%) on the random holdout; support metadata is derived from the full training file, so this is not an independent future-support estimate. |
| Produce unlabeled drift comparisons | `src/drift.py`, `drift_report.py`, `reports/drift_report.csv`, `reports/drift_summary.json` | Implementation and report files exist. The report is a warning signal, not a measure of accuracy decline; review unseen-category severity before relying on the generated severity labels. |
| Return top feature-contribution explanations | `src/explain.py`, `api/main.py`, `tests/test_prediction.py` | Implemented with SHAP; transformed contributions are grouped by original field, with magnitudes shown. |
| Serve single and batch prediction API | `api/main.py`, `scripts/run_api.py`, `tests/test_api_contract.py` | Local API/UI tested. The 1,000-row API benchmark is included in tests; no public deployment is claimed. |
| Publish a static frontend with GitHub Pages | `docs/index.html`, `docs/browser_model.json`, `.github/workflows/pages.yml` | Static frontend and exported browser model are committed for Pages deployment; predictions run locally without a hosted API. |
| Connect the browser frontend to live predictions | `docs/model_runtime.js`, `scripts/export_browser_model.py`, `tests/test_browser_model.py` | Browser inference matches the FastAPI model probabilities and decisions; regenerate the exported artifact after retraining. |
| Generate required future CSV columns | `src/predict.py`, `future.csv`, `pred.csv` | Implemented and exercised with the simulated local `future.csv`; the assignment's hidden future set was not available. |
| Provide project setup and container files | `requirements.txt`, `requirements-lock.txt`, `.env.example`, `Makefile`, `Dockerfile`, `.dockerignore` | Files and Make targets are present. Docker image build is not verified. |
| Submit a public repository and usable prediction UI | `DEPLOY.md`, `.github/workflows/pages.yml` | GitHub Pages is configured; verify the latest browser-inference build after it is deployed from `main`. The Pages UI does not expose a public HTTP API. |
| Verify clean-clone reproducibility | `README.md` | Not verified in a fresh clone/environment. |
| Document decisions, assumptions, and AI use | `decisions.md`, `stand_ins_and_assumptions.md`, `AI_USAGE_LOG.md` | Documentation is present; review and complete any personal AI-use history not captured before submission. |
