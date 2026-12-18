# GitHub Pages and API deployment

## What GitHub Pages deploys

GitHub Pages can serve the static frontend and exported browser model in
`docs/`. It cannot run Python, FastAPI, or a database. The workflow at
`.github/workflows/pages.yml` publishes the `docs/` folder when code is pushed to
the `main` branch or when manually triggered.

### Enable Pages

1. Push the repository to GitHub. On a free GitHub plan, use a public repository
   for GitHub Pages.
2. Open **Repository Settings → Pages**.
3. Set the build and deployment source to **GitHub Actions**.
4. Push to `main`, or manually run **Actions → Deploy static frontend to GitHub
   Pages → Run workflow**.
5. Open the deployed URL shown in the workflow's deployment summary.

The published folder must have an `index.html` at its root; `docs/index.html`
satisfies this because the workflow uploads `docs/` as the Pages artifact.

## GitHub Pages predictions

The static Pages UI runs model inference in the visitor's browser, so it does
not require a separately hosted prediction API or CORS configuration. Inputs
stay in the browser. The trained model is shipped as
`docs/browser_model.json`, which is publicly downloadable with the site.

After retraining the model, regenerate the browser artifact with
`python scripts/export_browser_model.py` before deploying the Pages site. The
`make run` target does this automatically.

For local use, `make api` still runs the FastAPI service and its UI at
`http://127.0.0.1:8000/`. Deploy that service to a Python-capable host only if
you need the API endpoints or Swagger documentation.

If you also want to deploy the API application to a Python-capable host (for
example Render), use:

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn api.main:app --host 0.0.0.0 --port $PORT`

No CORS configuration is needed when the UI and API share an origin. Verify
`/health`, `/docs`, and a `/predict` request against the deployed service. A
local address such as `127.0.0.1:8000` is not reachable by public visitors.

## Verification

The browser model can be parity-tested against the FastAPI endpoint with
`python -m pytest -q tests/test_browser_model.py`. The live Pages site should
also be checked after deploying changes from `main`. The Docker image build has
not been verified.
