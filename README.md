# fastapi-cicd-demo

[![CI/CD](https://github.com/b-jagan-18/fastapi-cicd-demo/actions/workflows/ci-cd.yml/badge.svg?branch=main)](https://github.com/b-jagan-18/fastapi-cicd-demo/actions/workflows/ci-cd.yml)

A small FastAPI service with a production-style CI/CD pipeline on GitHub Actions: lint, test, build a Docker image, **smoke-test and vulnerability-scan that exact image**, and only then push it to GitHub Container Registry.

📖 **Full walkthrough:** [From git push to container registry: CI/CD for a FastAPI app with GitHub Actions and Docker](https://dev.to/moon_knight/from-git-push-to-container-registry-cicd-for-a-fastapi-app-with-github-actions-and-docker-4kkj)

## The pipeline

```
push / PR
   │
   ▼
Lint & test ── ruff, pytest (Python 3.15)
   │
   ▼
Build image once (loaded locally, not pushed)
   │
   ▼
Smoke test ── container starts, /health answers, reports the right commit
   │
   ▼
Trivy scan ── fail on fixable CRITICAL vulnerabilities
   │
   ▼
Push the verified image to GHCR   (pushes to main only, never PRs)
   tags: sha-<short-sha>, latest
```

If any step fails, every later step is skipped, so a broken or vulnerable image never reaches the registry.

**Other features:**
- **Every action is pinned to a full commit SHA**, and Dependabot keeps the pins, Python packages and base image up to date.
- **Least-privilege permissions:** only the build job can write packages.
- **Fast reruns:** pip and Docker layer caching. A warm run takes about 70 seconds from push to published image.
- **Secure image:** multi-stage build, non-root user, and a `HEALTHCHECK`.

## Run it

**From the registry:**

```bash
docker run --rm -p 8000:8000 ghcr.io/b-jagan-18/fastapi-cicd-demo:latest
curl http://localhost:8000/health
# {"status":"ok","version":"<commit SHA>"}
```

For anything beyond trying it out, use an immutable `sha-` tag instead of `latest`.

**Locally:**

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
ruff check .
pytest -v
uvicorn app.main:app --reload
```

Interactive API docs: http://localhost:8000/docs

## API

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Health check, with the commit the image was built from |
| `GET` | `/tasks` | List tasks |
| `POST` | `/tasks` | Create a task: `{"title": "...", "done": false}` |
| `GET` | `/tasks/{id}` | Get a task |
| `DELETE` | `/tasks/{id}` | Delete a task |

Tasks are stored in memory and reset when the app restarts. The app exists to demonstrate the pipeline.

## Project layout

```
.github/
  workflows/ci-cd.yml   # the pipeline
  dependabot.yml        # weekly updates for actions, pip and Docker
app/main.py             # FastAPI app
tests/test_main.py      # pytest tests
Dockerfile              # multi-stage, non-root image
requirements.txt        # runtime dependencies
requirements-dev.txt    # test and lint tools
```
