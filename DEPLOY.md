# GitHub Pages and API deployment

## What GitHub Pages deploys

GitHub Pages can serve the static frontend in `docs/index.html`. It cannot run
Python, FastAPI, the trained model, or a database. The workflow at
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

## Prediction API requirement

The browser UI calls `/health` and `/predict` on its own origin; it has no API
URL setting. For local use, run `make api` and open `http://127.0.0.1:8000/`.
The FastAPI process serves the UI and model together.

GitHub Pages can publish the static files but cannot run the Python API/model.
Consequently, a Pages-only deployment cannot return live predictions. To host a
working browser UI without asking users for a URL, deploy the frontend and API
together on one origin (for example, deploy this FastAPI application to a
Python-capable host).

Deploy the application to a Python-capable host (for example Render) using:

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn api.main:app --host 0.0.0.0 --port $PORT`

No CORS configuration is needed when the UI and API share an origin. Verify
`/health`, `/docs`, and a `/predict` request against the deployed service. A
local address such as `127.0.0.1:8000` is not reachable by public visitors.

## Verification status

- Local FastAPI API and browser UI: exercised.
- Static GitHub Pages workflow: files added; not yet run on GitHub.
- Public backend deployment and live Pages-to-API request: not completed.
- Docker image build: not verified.
