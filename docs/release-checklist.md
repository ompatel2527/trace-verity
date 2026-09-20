# Release Checklist

Use this checklist before tagging an MVP release.

- [ ] `docker compose up --build` starts all services.
- [ ] `GET /health` returns `ok`.
- [ ] A demo research run can be created.
- [ ] `Run Pipeline` completes or shows a clear failure state.
- [ ] Report sections are editable.
- [ ] Source panel contains source metadata.
- [ ] Citation panel contains evidence or citation text.
- [ ] `Verify` records verification statuses.
- [ ] `Export PDF` downloads a valid PDF.
- [ ] `./scripts/check_release.sh` passes.
- [ ] GitHub Actions CI passes on `main`.
- [ ] Production environment variables are configured.
- [ ] Frontend can reach the backend with CORS configured.
- [ ] Launch notes are reviewed.
