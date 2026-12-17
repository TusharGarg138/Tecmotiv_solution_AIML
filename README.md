# IMDX Transfer Failure Early-Warning System

Track 3 (AI/ML) assignment project. The application estimates transfer-failure risk from information available at job start and returns a decision plus feature-based explanations. It includes a CSV prediction command, a FastAPI endpoint and browser UI, model evaluation reports, and drift-analysis utilities.

## Requirements

- Python 3.11
- GNU Make for the `make` commands
- Docker Desktop or Docker Engine, running, for `make docker`

The Makefile uses `.venv` automatically when it exists. On Windows, install GNU Make if the `make` command is unavailable.

## Setup (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the project

```powershell
make run
make test
make predict
make api
```

`make run` audits the supplied training data, trains and evaluates models, and generates evidence files. It can take several minutes.

`make predict` reads `future.csv` and writes `pred.csv`. Specify another input/output with:

```powershell
make predict INPUT=path\to\input.csv OUTPUT=path\to\predictions.csv
```

`make api` starts the API and browser UI on port 8000. Open <http://127.0.0.1:8000/> for the UI or <http://127.0.0.1:8000/docs> for Swagger. If a healthy instance already uses the selected port, the target reports that and exits successfully. Choose another port with `make api PORT=8001`.

Build the Docker image, when Docker is installed and running:

```powershell
make docker
```

## GitHub Pages frontend

The static frontend is in `docs/index.html`. The workflow in `.github/workflows/pages.yml` publishes the `docs/` folder to GitHub Pages whenever changes are pushed to `main`.

To enable it:

1. Push this repository to GitHub and make it public if required by your plan.
2. In the repository, open **Settings → Pages** and set the build/deployment source to **GitHub Actions**.
3. Push to `main` or run **Actions → Deploy static frontend to GitHub Pages → Run workflow**.
4. Open the Pages URL shown in the workflow deployment output.

For local use, start `make api` and open <http://127.0.0.1:8000/>; the FastAPI app serves both the UI and model. GitHub Pages can publish the static files but cannot run the Python API/model, so it requires a separately deployed API to make predictions. Enter that service's base URL in the Pages UI's **Prediction API URL** field; the setting is saved in that browser. Configure the API's `CORS_ORIGINS` to allow the exact Pages origin. Alternatively, host the FastAPI app and UI together on one origin. No public backend deployment is currently configured.

## Outputs and evaluation

- Model comparison: `reports/results_table.md` and `reports/model_comparison.csv`
- Reliability diagram: `reports/reliability_diagram.png`
- Before/after calibration metrics: `reports/calibration_metrics.csv`
- Data audit and drift evidence: `reports/`
- Project decisions and limitations: `decisions.md`, `requirements_table.md`, and `stand_ins_and_assumptions.md`
- AI disclosure: `AI_USAGE_LOG.md`

The simulated `future.csv` is only a local smoke-test input; it is not the assignment's hidden future set. The production training path currently uses a random validation split for model selection and calibration, with additional temporal and tenant-group comparisons. The before/after calibration scores are measured on the same validation partition and did not improve; see `stand_ins_and_assumptions.md` for limitations.

The API and UI have been exercised locally; the GitHub Pages workflow has not yet been run on GitHub, and the backend is not publicly deployed. The Docker image build and clean-clone setup have not been verified. See `DEPLOY.md` and `stand_ins_and_assumptions.md` before treating these as complete.

Predictions have the CSV columns `job_id,p_fail,decision`, with `1=Alert`, `0=OK`, and `-1=Review` for unsupported input. The model uses seed 42. Direct dependencies are pinned in `requirements.txt` and `requirements-lock.txt`.
