#!/usr/bin/env bash
set -euo pipefail

docker compose config >/dev/null
docker compose build backend
docker compose run --rm --no-deps backend ruff check app tests
docker compose run --rm --no-deps backend pytest -q

