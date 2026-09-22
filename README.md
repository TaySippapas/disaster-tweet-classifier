# Disaster Tweet Classifier

Classifies whether a tweet describes a real, ongoing disaster or emergency —
as opposed to a joke, a metaphor, or something unrelated. Built around a
LoRA-fine-tuned `llama-3.2:1b`, served behind a FastAPI backend with a React
frontend, containerized and CI-tested.

Trained on the Kaggle ["NLP Getting Started"](https://www.kaggle.com/competitions/nlp-getting-started)
dataset.

## How it works

- **Model**: `unsloth/Llama-3.2-1B-Instruct` fine-tuned with a rank-16 LoRA
  adapter (`models/llama-1b-disaster-lora/`) on the training split, loss
  computed only on a `YES`/`NO` answer token. See `notebooks/eda.ipynb` for
  data exploration and `notebooks/model.ipynb` for training/evaluation.
- **Backend**: FastAPI app (`backend/`) that loads the base model + adapter
  and exposes `POST /predict`.
- **Frontend**: React + Vite + TypeScript app (`frontend/`) — paste a tweet,
  get a verdict.
- **Docker**: a Dockerfile per service, wired together with
  `docker-compose.yml`.
- **CI**: GitHub Actions lints and tests both services on every push/PR to
  `main` (`.github/workflows/ci.yml`).

## Project layout

```
backend/          FastAPI app, tests
  app/
    api/          route handlers (/predict, /health)
    core/         settings (env vars)
    models/       loads the base model from Hugging Face
    schemas/      request/response types
    services/     ClassifierService — prompt, inference, answer parsing
  tests/          unit + integration tests (mocked classifier, no model load)
frontend/         React + Vite + TypeScript app
  src/
    components/   PredictForm, ResultCard
    lib/          API client
    pages/        Home
data/             train.csv / test.csv (Kaggle dataset)
models/           trained LoRA adapter weights
notebooks/        EDA and model training/evaluation
deploy.sh         one-command launcher for the whole stack
```

## Run it

### Option A — one command (closest to production)

Requires [Docker Desktop](https://www.docker.com/products/docker-desktop/)
and a Hugging Face token (the base model is gated).

```bash
./deploy.sh
```

On a fresh clone this creates `.env` from `.env.example` and stops so you can
paste in your `HF_TOKEN`; rerun it and it builds both images, starts the stack,
and waits until the backend reports healthy.

```bash
./deploy.sh logs    # follow both services
./deploy.sh down    # stop and remove the containers
```

- Frontend: http://localhost:3000
- Backend: http://localhost:8000 (interactive docs at `/docs`)

`docker compose up --build` does the same thing without the preflight checks.
The frontend waits on the backend's healthcheck before it starts.

The first `/predict` request downloads the base model from Hugging Face
(a few GB) — subsequent requests reuse it via a persisted cache volume, and
survive container rebuilds.

### Option B — Local dev (faster iteration)

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Needs `HF_TOKEN` available via a `.env` file at the repo root.

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```
Opens at http://localhost:5173, calling the backend at
`http://localhost:8000` (override with `VITE_API_URL`).

## Test it

```bash
# backend: lint + unit/integration tests (no model download needed)
cd backend && ruff check . && pytest

# frontend: lint + unit/component tests + build
cd frontend && npm run lint && npm run test -- --run && npm run build
```

Backend tests cover the settings, request/response schemas, the prompt builder
and score calculation, the model loader's device/dtype selection (weights
mocked out), and the API itself — `/health`, `/predict` on valid input, and the
422 on empty input — against a stubbed classifier, so nothing downloads a
model. Frontend tests cover the API client, `ResultCard`, `PredictForm`, and
the `Home` page end to end with `fetch` stubbed.

CI runs both suites plus a third job that shellchecks `deploy.sh`, validates
`docker-compose.yml`, and builds both images.

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Massive wildfire spreading near the highway, evacuations underway"}'
# {"text": "...", "is_disaster": true, "label": "disaster"}
```
