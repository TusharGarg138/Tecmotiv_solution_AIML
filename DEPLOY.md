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

The FastAPI-served UI calls `/health` and `/predict` on its own origin. For
local use, run `make api` and open `http://127.0.0.1:8000/`.

GitHub Pages can publish the static files but cannot run the Python API/model.
A Pages-only deployment cannot return live predictions. Deploy the API to a
Python-capable host, set `CORS_ORIGINS` to the exact GitHub Pages origin (for
example, `https://your-user.github.io`), and enter the deployed API's base URL
in the **Prediction API URL** field on the Pages site. The URL is saved in that
browser. Alternatively, deploy the FastAPI application to a Python-capable
host and use its root URL; the frontend and API then share one origin.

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
