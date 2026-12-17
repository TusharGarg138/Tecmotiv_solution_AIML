# Deployment status

## Current status

The API and browser UI have been run and checked locally. **No public deployment has been completed**, so this project has no live public API URL to submit.

Docker packaging files are present, but a Docker image build has not been verified. A local address such as `127.0.0.1:8000` is not a public deployment.

## Local API

After installing the project dependencies, run:

```powershell
make api
```

Open `http://127.0.0.1:8000/`. If port 8000 is occupied by a healthy instance of this API, the Make target reuses it; select a different port with `make api PORT=8001`.

## Deployment outline (not tested)

For a compatible Render web service, the suggested commands are:

- Build: `pip install -r requirements.txt`
- Start: `uvicorn api.main:app --host 0.0.0.0 --port $PORT`

This is a deployment suggestion only. Before submission, publish the repository, deploy the service, and verify `/health`, `/docs`, and `/predict` using the public URL.
