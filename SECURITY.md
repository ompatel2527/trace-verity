# Security Policy

## Reporting a vulnerability

Please do not open a public issue for a suspected vulnerability. Use GitHub's
private vulnerability reporting feature for this repository instead.

Include the affected component, reproduction steps, impact, and any suggested
mitigation. Do not include live credentials, personal data, or secrets in an
issue, pull request, test fixture, or log.

## Credential handling

- Keep local credentials in `.env`; the file is ignored by Git.
- Treat `.env.example` values as development-only placeholders.
- Use deployment-platform secret stores for production values.
- Rotate a credential immediately if it is ever committed, even if the commit
  is later removed from Git history.

## Supported versions

Until the first tagged release, security fixes are applied to the latest commit
on `main`.
