# Fixora

Production-oriented **issue tracking** platform: a **Django REST Framework** API with a **React (Vite)** SPA. Authentication uses **JWT** (access + refresh); data lives in **PostgreSQL**. The repo includes **Docker Compose** for local work, **GitLab CI** for quality gates and optional **AWS Elastic Beanstalk** deploys, and the SPA is typically built to static assets for **S3 + CloudFront**.

**What you ship:** a stateless JSON API behind a load balancer and a static SPA that talks to that API over HTTPS with CORS explicitly allowed.

---

## System context

```
                    ┌─────────────────────────────────────────┐
                    │              End users (browser)         │
                    └────────────────────┬────────────────────┘
                                         │ HTTPS
              ┌──────────────────────────┼──────────────────────────┐
              │                          │                          │
              ▼                          ▼                          ▼
    ┌─────────────────┐        ┌─────────────────┐        ┌─────────────────┐
    │  CloudFront /   │        │  EB / ALB       │        │  RDS PostgreSQL │
    │  S3 (static SPA)│        │  Gunicorn+Django│◄──────►│  (managed DB)   │
    └────────┬────────┘        └────────┬────────┘        └─────────────────┘
             │                          │
             │   SPA calls API          │
             └─────────────────────────►│  CORS + JWT
                                        │
```

**Rules of thumb**

- Every **browser origin** that loads the SPA (e.g. `https://xxxx.cloudfront.net`) must be listed in backend **`CORS_ALLOWED_ORIGINS`** (comma-separated, full scheme + host).
- Set **`VITE_API_BASE_URL`** at **frontend build time** to your public API origin (with or without trailing `/api` — the client normalizes to a base ending in `/api` for Axios).

---

## Request flow (auth + API)

```mermaid
sequenceDiagram
    participant B as Browser (SPA)
    participant A as Django API
    participant D as PostgreSQL

    B->>A: POST /api/accounts/login/
    A-->>B: access + refresh (JWT)
    B->>A: GET /api/issues/ (Authorization: Bearer …)
    A->>D: Query
    D-->>A: Rows
    A-->>B: JSON (paginated list)
    Note over B,A: On 401, client may refresh token then retry
```

---

## CI/CD pipeline (GitLab)

High-level stages from [.gitlab-ci.yml](.gitlab-ci.yml):

```
  ┌─────────┐    ┌─────────┐    ┌──────────┐    ┌─────────┐    ┌─────────┐
  │ quality │───►│  test   │───►│ security │───►│  build  │───►│ deploy  │
  │ lint…   │    │ pytest  │    │ optional │    │ images  │    │ EB jobs │
  └─────────┘    └─────────┘    └──────────┘    └─────────┘    └─────────┘
```

Deploy jobs are gated by variables such as `ENABLE_STAGING_DEPLOY` / `ENABLE_PRODUCTION_DEPLOY` and AWS/EB credentials configured in the GitLab project.

---

## Backend architecture (layers)

```
  HTTP Request
       │
       ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│ Views (DRF)  │──►│ Serializers  │──►│   Services   │──►│ Repositories │
│ Auth, CORS   │   │ Validation   │   │ Domain logic │   │ DB access    │
└──────────────┘   └──────────────┘   └──────────────┘   └──────┬───────┘
                                                                  │
                                                                  ▼
                                                          ┌──────────────┐
                                                          │  PostgreSQL  │
                                                          └──────────────┘
```

---

## Features

| Area | Details |
|------|---------|
| **Auth** | Register, login, JWT access/refresh (`djangorestframework-simplejwt`) |
| **Issues** | CRUD, filters (status, priority, assignee, reporter, search, ordering), pagination |
| **Comments** | Discussion on issues (DRF viewset under `/api/comments/`) |
| **Permissions** | Authenticated API; issue updates/deletes enforced via reporter/assignee rules in services |
| **Ops** | Rate limits on login/create, custom exception envelope, Whitenoise/static for prod |

---

## Tech stack

| Layer | Stack |
|-------|--------|
| **API** | Django 4.2.x, DRF 3.14+, SimpleJWT, django-filter, django-cors-headers, Gunicorn |
| **DB** | PostgreSQL 16 (Docker / RDS) |
| **SPA** | React 19, TypeScript, Vite 7, React Router 7, Axios |
| **CI/CD** | GitLab CI (quality, test, build, deploy to EB) |
| **Containers** | Docker Compose: `db`, `backend`, optional `frontend` / `backend-prod`+`frontend-prod` profiles |

---

## Prerequisites

| Tool | Typical use |
|------|-------------|
| Python 3.11+ | Backend, CI image |
| Node.js 20+ | Frontend dev/build |
| Docker & Compose | Local DB + API (+ optional SPA) |
| PostgreSQL 14+ | If running backend without Docker |

---

## Repository layout

```
fixora/
├── backend/
│   ├── accounts/            # Auth, users, JWT views
│   ├── issues/              # Issues API, services, repositories
│   ├── comments/            # Comments API
│   ├── common/              # Pagination, exceptions, throttling
│   ├── config/              # settings (development, production, test), urls, wsgi
│   ├── manage.py
│   ├── requirements.txt
│   ├── Procfile             # EB: Gunicorn
│   └── .ebextensions/       # EB hooks (migrate, collectstatic, …)
├── frontend/
│   ├── src/
│   │   ├── api/             # Axios client, issues, auth, accounts, comments
│   │   ├── pages/           # Issues, login, register, profile, …
│   │   ├── components/      # Shared UI, protected routes
│   │   └── router/
│   ├── package.json
│   └── vite.config.ts
├── docker-compose.yml
├── .gitlab-ci.yml
└── README.md
```

---

## Quick start

### Docker (backend + DB)

```bash
cp backend/.env.example backend/.env   # configure SECRET_KEY, DB if needed
docker compose up -d
# API: http://localhost:8000
```

### Optional: SPA dev (profile `frontend`)

```bash
docker compose --profile frontend up -d
# Vite: http://localhost:3000  (VITE_API_BASE_URL → http://localhost:8000)
```

### Local backend (no Docker)

```bash
cd backend
python -m venv .venv && .venv\Scripts\activate   # Windows
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser   # optional, for Django admin
python manage.py runserver
```

### Frontend (local)

```bash
cd frontend
npm install
# Optional: echo VITE_API_BASE_URL=http://localhost:8000 > .env.development
npm run dev
```

**Production build:** set `VITE_API_BASE_URL` at **build** time (see [frontend/.env.production.example](frontend/.env.production.example)), then:

```bash
npm run build
# Deploy contents of frontend/dist/ to S3 (or your static host)
```

---

## API surface (high level)

| Method | Path | Purpose |
|--------|------|---------|
| `POST` | `/api/accounts/register/` | Sign up |
| `POST` | `/api/accounts/login/` | Tokens |
| `POST` | `/api/accounts/token/refresh/` | Refresh access |
| `GET` | `/api/accounts/me/` | Current user |
| `GET` | `/api/accounts/users/` | User list (assignees) |
| `GET`/`POST` | `/api/issues/` | List / create |
| `GET`/`PUT`/`PATCH`/`DELETE` | `/api/issues/{id}/` | Detail / update / delete |
| *ViewSet* | `/api/comments/` … | Comments CRUD (router) |

**Example (login):**

```bash
curl -s -X POST https://your-api-host/api/accounts/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"you","password":"secret"}'
```

> Tokens are stored in the SPA (`localStorage`); logout clears client-side tokens (no server `logout` route in this API).

**List issues (paginated):** responses use DRF pagination (`count`, `next`, `previous`, `results`) unless the view returns a raw list.

---

## Configuration highlights

| Variable | Where | Purpose |
|----------|--------|---------|
| `SECRET_KEY` | Backend | Django signing |
| `DJANGO_SETTINGS_MODULE` | Backend | e.g. `config.settings.production` on EB |
| `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` | Backend | Host / CSRF for HTTPS proxies |
| `CORS_ALLOWED_ORIGINS` | Backend | **Must include** every SPA origin (e.g. `https://xxxx.cloudfront.net`) |
| `VITE_API_BASE_URL` | Frontend **build** | API host; client appends `/api` internally |
| `DB_*` or `RDS_*` | Backend | PostgreSQL; settings fall back to AWS-style `RDS_*` names where configured |

---

## AWS deployment (summary)

1. **API (Elastic Beanstalk)** — `Procfile` + `.ebextensions` for migrate/collectstatic; set `DJANGO_SETTINGS_MODULE=config.settings.production`, `SECRET_KEY`, database credentials, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`.
2. **Database** — RDS PostgreSQL (or external Postgres); point `DB_HOST` / `RDS_HOSTNAME` (per [backend/config/settings/base.py](backend/config/settings/base.py)) at the instance.
3. **Frontend (S3 + CloudFront)** — upload `frontend/dist`; configure **custom error responses** so SPA routes (e.g. `/login`) return `index.html` with 200 where appropriate; invalidate cache after deploys if needed.
4. **GitLab CI** — set `AWS_DEFAULT_REGION`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `EB_APP_NAME`, `EB_S3_BUCKET`, `EB_ENV_STAGING`, `EB_ENV_PRODUCTION`, URLs, and enable flags in `.gitlab-ci.yml` when ready.

**SPA ↔ API path convention:** the Axios client uses a `baseURL` that already ends with `/api`. Request paths in code must **not** repeat `/api` (e.g. `/issues/` not `/api/issues/`). Duplicating `/api` produces `/api/api/...`, broken routes, and hard-to-debug SPA crashes if responses are not the expected JSON shape.

---

## Production checklist (SPA + CloudFront)

| Check | Action |
|-------|--------|
| CORS | Add exact CloudFront URL(s) to `CORS_ALLOWED_ORIGINS` on EB |
| API URL in bundle | Rebuild frontend whenever the API hostname changes; `import.meta.env` is compile-time |
| HTTPS | Use `https://` origins in CORS and `CSRF_TRUSTED_ORIGINS` |
| CloudFront SPA | Ensure deep links serve `index.html` (403/404 → `index.html` or equivalent) |
| Secrets | Never commit `.env`; use EB/GitLab masked variables |

---

## Troubleshooting (short)

| Symptom | Likely cause |
|---------|----------------|
| Login works on EB URL but not from CloudFront | Missing CloudFront origin in `CORS_ALLOWED_ORIGINS` |
| Network error / wrong host in DevTools | `VITE_API_BASE_URL` not set at build, or points to `localhost` |
| Blank page or React error after login | API paths doubled (`/api/api/...`) or non-JSON body; align Axios paths with `baseURL` |
| 401 loops then redirect to login | Expired refresh token or clock skew; clear `localStorage` and sign in again |

---

## Development

```bash
cd backend
pytest
pytest --cov=. --cov-report=html
flake8 .
```

Optional: install dev tooling from `requirements-dev.txt` if your workflow uses it.

---

## Security notes (production)

- Keep `DEBUG=False` in production; use a strong `SECRET_KEY`.
- Prefer TLS end-to-end; production settings support `SECURE_PROXY_SSL_HEADER` for TLS-terminated load balancers.
- Review throttling defaults (`THROTTLE_*` in env) for public-facing APIs.

---

## Contributing

1. Branch from the default branch  
2. Add or update tests  
3. Keep CI green (lint + pytest)  
4. Open a merge request  

---

## License / team

Internal / team project — adjust this section for your org’s policy.
