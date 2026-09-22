#!/usr/bin/env bash
#
# Launch the whole stack (backend + frontend) with one command.
#
#   ./deploy.sh          build images, start the stack, wait until it's healthy
#   ./deploy.sh down     stop and remove the containers
#   ./deploy.sh logs     follow the logs of both services
#
set -euo pipefail

cd "$(dirname "$0")" || exit 1

BACKEND_URL="http://localhost:8000"
FRONTEND_URL="http://localhost:3000"
HEALTH_TIMEOUT=180

die() { echo "error: $*" >&2; exit 1; }

compose() {
  if docker compose version >/dev/null 2>&1; then
    docker compose "$@"
  elif command -v docker-compose >/dev/null 2>&1; then
    docker-compose "$@"
  else
    die "docker compose is not available. Install Docker Desktop: https://www.docker.com/products/docker-desktop/"
  fi
}

case "${1:-up}" in
  down)
    compose down
    exit 0
    ;;
  logs)
    compose logs -f
    exit 0
    ;;
  up) ;;
  *)
    die "unknown command '$1' (expected: up, down, logs)"
    ;;
esac

command -v docker >/dev/null 2>&1 || die "docker is not installed or not on PATH."
docker info >/dev/null 2>&1 || die "the Docker daemon isn't running. Start Docker Desktop and retry."

# The base model is gated on Hugging Face, so the backend needs a token.
if [ ! -f .env ]; then
  cp .env.example .env
  die ".env created from .env.example — put your Hugging Face token in it (HF_TOKEN=...) and rerun."
fi

HF_TOKEN_VALUE="$(grep -E '^HF_TOKEN=' .env | head -n 1 | cut -d= -f2- | tr -d "\r" | tr -d "\"'" | xargs)"
if [ -z "$HF_TOKEN_VALUE" ] || [ "$HF_TOKEN_VALUE" = "your_hugging_face_token_here" ]; then
  die "HF_TOKEN is not set in .env. Get a token at https://huggingface.co/settings/tokens and add it."
fi

[ -d models/llama-1b-disaster-lora ] || die "models/llama-1b-disaster-lora is missing — the fine-tuned adapter is required."

echo "==> Building images"
compose build

echo "==> Starting services"
compose up -d

echo "==> Waiting for the backend to report healthy (up to ${HEALTH_TIMEOUT}s)"
deadline=$(( $(date +%s) + HEALTH_TIMEOUT ))
until curl -fsS "$BACKEND_URL/health" >/dev/null 2>&1; do
  if [ "$(date +%s)" -ge "$deadline" ]; then
    echo "backend did not become healthy in time. Recent logs:" >&2
    compose logs --tail 40 backend >&2
    exit 1
  fi
  sleep 2
done

echo
echo "Stack is up:"
echo "  Frontend  $FRONTEND_URL"
echo "  Backend   $BACKEND_URL      (docs at $BACKEND_URL/docs)"
echo
echo "The first /predict downloads the base model from Hugging Face (a few GB) and"
echo "will be slow; later requests reuse the cached weights."
echo
echo "Logs:  ./deploy.sh logs      Stop:  ./deploy.sh down"
