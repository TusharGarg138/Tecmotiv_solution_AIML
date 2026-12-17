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

The Pages frontend needs a separately running public FastAPI backend to produce
predictions. No backend has been publicly deployed yet. Until one is deployed,
the site can load, but the prediction form cannot return live model results.

Deploy the backend to a Python-capable host (for example Render) using:

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn api.main:app --host 0.0.0.0 --port $PORT`

Set the backend environment variable `CORS_ORIGINS` to the Pages **origin**, for
example `https://your-github-username.github.io`. For a project Pages URL, do not
include its repository subpath. Configure the full origin in the deployment
host's environment settings; `.env.example` is only a template.

Then open the Pages site and enter the deployed backend's HTTPS base URL in the
“Prediction API base URL” field. Verify `/health`, `/docs`, and a `/predict`
request against the deployed service. A local address such as
`127.0.0.1:8000` is not reachable by public visitors.

## Verification status

- Local FastAPI API and browser UI: exercised.
- Static GitHub Pages workflow: files added; not yet run on GitHub.
- Public backend deployment and live Pages-to-API request: not completed.
- Docker image build: not verified.
