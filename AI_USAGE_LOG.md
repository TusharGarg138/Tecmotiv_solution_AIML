# AI usage log

## My direction and review

- I set the requested scope: check SHAP behavior, improve the browser UI, and investigate repeated explanations.
- I reviewed the app's prediction output, shared a screenshot when the SHAP reasons seemed repetitive, and reported that the local browser page did not load.
- I asked for the AI usage log to be checked against the assignment brief and reviewed the resulting changes.

## AI assistance requested

- 2026-12-17 — Asked AI to inspect the existing SHAP implementation, report whether explanations were working, and help improve the explanation logic and tests.
- 2026-12-17 — Asked AI to redesign the existing FastAPI browser UI and help diagnose local-server access.
- 2026-12-17 — Asked AI to investigate repetitive SHAP reasons, group contributions by original input, and show magnitudes.
- 2026-12-17 to 2026-12-18 — Asked AI to compare project documentation with the assignment brief, draft decision answers, and review submission readiness.
- 2026-12-18 — Asked AI to make the Make targets work, troubleshoot dependency and API port conflicts, and align Markdown documentation.
- 2026-12-18 — Shared GitHub Pages constraints and asked AI to prepare a static Pages frontend and deployment workflow while keeping the FastAPI/model backend separate.

This log records the AI-assisted work captured in this conversation. It does not claim that AI completed the entire project. The author should add any AI use from outside this recorded history before submission.

## AI mistakes or incomplete outputs and corrections

1. **SHAP explanations — incomplete explanation.** AI said different input values would produce different explanations, without clarifying that the UI only displays the top three features and their ranking may stay the same when the strongest drivers do not change. It also missed that one-hot columns could appear as duplicate explanations for one input. This was noticed when comparing results in the UI and sharing a screenshot. The explanation code now groups contributions by original input field and includes a SHAP impact magnitude. A regression test checks for unique grouped reasons; the browser prediction flow was also exercised.

2. **UI styling — invalid CSS.** AI initially generated invalid `font` shorthand declarations for form controls and the submit button. A source inspection found them; they were replaced with valid inherited font declarations. The project tests passed, and the page was checked at a mobile viewport.

3. **Batch performance — regression during SHAP grouping.** The first grouped-explanation implementation resolved transformed feature names for every row. The 1,000-row API benchmark caught a run above its 2-second limit (2.24 seconds). Feature-to-input mappings were precomputed once per batch; the benchmark and full test suite then passed.

4. **Local browser preview — incomplete handoff.** AI stopped its temporary preview server after testing, leaving the shared port 8001 page unavailable. This was noticed when the user reported that the browser page did not work. AI started the updated app on port 8002 and verified that a browser submission returned a prediction with the grouped SHAP reasons.

5. **SHAP/XGBoost dependency compatibility — incompatible pins.** The declared SHAP 0.46.0 and XGBoost 3.2.0 combination failed when SHAP parsed XGBoost's vector-formatted `base_score`, producing `ValueError: could not convert string to float: '[2.0446876E-1]'`. Running tests in the project's pinned virtual environment exposed the issue; the newer global environment had initially hidden it. SHAP was updated to 0.51.0 in both dependency files, installed in the virtual environment, and verified with all 12 tests passing through `make test`.

6. **API launch — did not account for an existing listener.** AI first tried to start another Uvicorn process on port 8000 and reported the API as working without resolving the bind error. The user reproduced `WinError 10048` when running `make api`. The Make target now checks `/health`, reuses an existing healthy local API, and reports how to select a different port if another service owns it; both reuse on port 8000 and startup on an alternate port were checked.

7. **Submission documentation — stale and unsupported claims.** During a full Markdown review, AI found an outdated claim that XGBoost was unavailable and logistic regression was champion, an unsupported statement about creating a scaffold, and a README link to a missing `NOT_VERIFIED.md`. The docs were corrected against the model metadata, current source, and available report files; evaluation and deployment limitations were made explicit.
