from pathlib import Path

import fitz
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pytest import MonkeyPatch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.api.v1.research_runs import router
from app.config import settings
from app.db.base import Base
from app.db.session import get_db


def test_download_preserves_wide_text_across_pages(tmp_path: Path, monkeypatch: MonkeyPatch):
    monkeypatch.setattr(settings, "export_dir", str(tmp_path))
    engine = create_engine(f"sqlite:///{tmp_path / 'runs.db'}")
    Base.metadata.create_all(engine)
    sessions = sessionmaker(engine)

    def test_db():
        with sessions() as db:
            yield db

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_db] = test_db
    topic = "https://example.org/" + "W" * 2600 + "/end"
    with TestClient(app) as client:
        run = client.post("/research-runs", json={"topic": topic}).raise_for_status().json()
        exports = f"/research-runs/{run['id']}/exports"
        export = client.post(f"{exports}/pdf").raise_for_status().json()
        response = client.get(f"{exports}/{export['id']}/download").raise_for_status()

    assert response.headers["content-type"] == "application/pdf"
    with fitz.open(stream=response.content, filetype="pdf") as pdf:
        assert len(pdf) > 1
        text = "".join(page.get_text() for page in pdf)
        assert topic in "".join(text.split())
        for page in pdf:
            for word in page.get_text("words"):
                assert word[2] <= page.rect.width - 54 + 0.1
