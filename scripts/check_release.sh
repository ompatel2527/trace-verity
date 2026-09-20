#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

docker compose run --rm --no-deps backend ruff check app tests
docker compose run --rm --no-deps backend pytest -q
docker compose run --rm --no-deps frontend npm test
docker compose run --rm --no-deps frontend npm run build
docker compose run --rm --no-deps worker python -m unittest discover tests
docker compose build backend worker frontend
docker compose config --quiet
