"""Seed local TraceVerity development data.

Run from the repository root with:

    PYTHONPATH=backend python scripts/seed_dev.py
"""

from app.seed import seed


if __name__ == "__main__":
    run_id = seed()
    print(f"Seeded demo research run: {run_id}")

