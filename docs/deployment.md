# Deployment — indecisive on EC2

Deployment architecture for a single free-tier EC2 instance running the
entire stack in Docker Compose.

## Architecture

```
                        EC2 instance (t3.micro, Amazon Linux 2023, eu-north-1)
                        ┌──────────────────────────────────────────────────┐
  Browser ── HTTP :80 ──►  frontend container (nginx)                      │
                        │    ├── serves the Vite build (static files)      │
                        │    ├── /api/*  ──proxy──► backend container      │
                        │    └── SPA fallback → index.html                 │
                        │                                                  │
                        │  backend container (gunicorn, Flask :5000)       │
                        │    └── /api/health                               │
                        │                                                  │
                        │  db container (postgres 17)                      │
                        │    └── named volume: postgres_data               │
                        └──────────────────────────────────────────────────┘
```

Key decisions:

- **Single origin.** nginx proxies `/api/*` to the backend, so the browser
  only ever talks to port 80. This keeps session cookies and CSRF tokens
  same-site, so no cross-origin cookie configuration required. CORS is
  still configured on the backend (via `FRONTEND_ORIGIN`) for direct calls
  and local development.
- **Images built by CD, pulled on EC2.** GitHub Actions builds and publishes
  both application images to GHCR using commit SHA tags, then deploys them
  using the GHCR Compose overlay. The base configuration supports local builds
  without a registry. See [Continuous Deployment](cd.md).
- **Postgres on the same instance** with a named volume (`postgres_data`)
  so data survives container recreation.
- **t3.micro headroom:** ~1 GiB RAM total; gunicorn runs 2 workers × 2
  threads. If memory gets tight, we can reduce to 1 worker.

## Why these components?

### Why gunicorn instead of `python app.py`?

Flask's built-in Werkzeug server is a development server: single process,
single-threaded by default, no supervision, and it auto-reloads on code
changes. gunicorn is the production WSGI (Web Server Gateway Interface) server.
It handles concurrent requests (2 workers × 2 threads), replaces dead workers 
automatically, and supports graceful worker restarts. Replacing containers
during deployment may still interrupt in-flight requests.

The app factory pattern (`create_app()`) makes the swap seamless. Locally,
`python app.py` runs the dev server. In the container gunicorn imports
`app:create_app()` itself and the `__main__` block is never involved.

### Why nginx instead of letting Flask serve the frontend?

Flask can serve static files, but nginx makes more sense because:

- **It implements the single-origin decision** — the `/api/*` proxy is what
  keeps the browser talking to one place (see Key decisions above).
- **It is built for static files** — serving the Vite build costs nginx
  almost nothing, whereas gunicorn would spend worker threads just serving the build.
- **It owns the HTTP-layer concerns** — SPA fallback, asset caching headers,
  real-IP forwarding, and (later) TLS termination. Each is a one-liner in the
  nginx config and each a separate middleware in Flask.
- **It matches standard industry practice** — reverse proxy in front, app server
  behind. Most relevant documentation assumes this format.

The symmetry: Vite's dev server (at :5173) and Werkzeug are just development conveniences. 
Production swaps in purpose-built servers on both sides - nginx for HTTP, gunicorn for Python.

### What about the client IP?

With nginx proxying, the backend no longer sees the user's IP on the socket, 
and instead sees the nginx container's internal address. nginx preserves the real
IP via the `X-Real-IP` / `X-Forwarded-For` headers (set in `nginx.conf`),
so anything that needs it can read the header instead. The backend and db
containers also have no published ports, so their internal IPs are never
exposed to the internet. Only ports 22 and 80 are reachable on the instance.

## Repository layout (deployment files)

| File                      | Purpose                                            |
|---------------------------|----------------------------------------------------|
| `docker-compose.yml`      | Stack definition (frontend, backend, db)           |
| `docker-compose.ghcr.yml` | Overlay swapping in CI-built GHCR images           |
| `.env.example`            | Template for the production `.env` on the instance |
| `backend/Dockerfile`      | python:3.13.8-slim + gunicorn                      |
| `frontend/Dockerfile`     | Multi-stage: node build → nginx                    |
| `frontend/nginx.conf`     | Static serving, `/api` proxy, SPA fallback         |

## One-time manual EC2 setup

### 1. Launch the instance

- **AMI:** Amazon Linux 2023
- **Instance type:** t3.micro (free tier eligible)
- **Region:** eu-north-1 (Stockholm)
- **Key pair:** create `indecisive-key` (ed25519), download the `.pem`
- **Storage:** 20 GiB gp3 (within free tier)
- **Network:** auto-assign public IP **Enabled** (the default)
- **Security group** `indecisive-sg`, inbound rules:

  | Port | Protocol | Source    | Purpose         |
  |------|----------|-----------|-----------------|
  | 22   | TCP      | 0.0.0.0/0 | SSH (key-pair auth only) |
  | 80   | TCP      | 0.0.0.0/0 | HTTP (public)   |

  Port 22 is open to the world but only the private key opens the door —
  Amazon Linux key-pair instances have no password login. All five team
  machines share `indecisive-key.pem` (store at `~/.ssh/`, `chmod 400`).
   GitHub Actions uses a separate Ed25519 deployment key authorised on the
   same EC2 user. See [Continuous Deployment](cd.md) for credential setup,
   host verification and rotation.

### 2. Public address

The instance's public DNS name (shown in the console as **Public IPv4 DNS**)
is the public deployment URL and becomes `FRONTEND_ORIGIN`:

```
http://ec2-16-171-174-41.eu-north-1.compute.amazonaws.com
```

No Elastic IP is allocated — EIPs cost ~$3.60/month once detached or when
the instance is stopped.

> ⚠️ **Stop/start caveat:** stopping and starting the instance can assign a
> new public IP *and* DNS name. Follow the infrastructure maintenance
> procedure in [Continuous Deployment](cd.md) to update the GitHub secrets,
> production origin and redeploy the intended release.

### 3. Bootstrap the instance

SSH in:

```bash
chmod 400 ~/.ssh/indecisive-key.pem
ssh -i ~/.ssh/indecisive-key.pem ec2-user@ec2-16-171-174-41.eu-north-1.compute.amazonaws.com
```

On the instance:

```bash
# Docker engine
sudo dnf install -y docker
sudo systemctl enable --now docker
sudo usermod -aG docker ec2-user

# App directory
sudo mkdir -p /opt/indecisive
sudo chown ec2-user:ec2-user /opt/indecisive
```

Log out and back in so the `docker` group membership takes effect.

#### Install the compose and buildx plugins

> ⚠️ **AL2023's `dnf` repos do not carry `docker-compose-plugin` or
> `docker-buildx-plugin`** — `dnf install` fails with "No match for
> argument". Install both from GitHub releases instead. Compose is needed
> to run the stack; buildx is needed for `docker-compose up --build`.

```bash
# Compose (standalone binary; v5.x is the current v2-line release)
sudo curl -L https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m) \
  -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Buildx (required for building images with compose)
sudo mkdir -p /usr/libexec/docker/cli-plugins
sudo curl -SL "https://github.com/docker/buildx/releases/download/v0.39.1/buildx-v0.39.1.linux-amd64" \
  -o /usr/libexec/docker/cli-plugins/docker-buildx
sudo chmod +x /usr/libexec/docker/cli-plugins/docker-buildx

# Make `docker compose` (space) work as well as `docker-compose`
sudo ln -s /usr/local/bin/docker-compose /usr/libexec/docker/cli-plugins/docker-compose
```

Verify:

```bash
docker --version            # Docker version 25.0.14
docker compose version      # Docker Compose version v5.8.1
docker buildx version       # github.com/docker/buildx v0.39.1
```

> **Note on the compose command:** the instance uses `docker-compose`
> (hyphenated) as its primary command. The symlink above also makes
> `docker compose` (space) work, so both forms in this document are valid
> on the instance.

### 4. Copy the project and configure the stack

For initial local builds only, copy the source directories and Compose files
to `/opt/indecisive`. The base Compose file references `./backend` and
`./frontend` as build contexts. Routine automated deployments transfer only
the Compose files because application code is packaged in the GHCR images.
For initial setup, run from the repository root on a developer machine:

```bash
rsync -avz -e "ssh -i ~/.ssh/indecisive-key.pem" \
  --exclude node_modules --exclude dist --exclude .venv --exclude __pycache__ \
  --include .env.example --exclude .env --exclude '.env.*' \
  backend frontend docker-compose.yml docker-compose.ghcr.yml .env.example \
  ec2-user@ec2-16-171-174-41.eu-north-1.compute.amazonaws.com:/opt/indecisive/
```

On a fresh instance only, create the real `.env`. Never overwrite an existing
production `.env` during deployment or recovery:

```bash
cd /opt/indecisive
cp .env.example .env

# Generate secrets
openssl rand -hex 32   # POSTGRES_PASSWORD
openssl rand -hex 32   # SECRET_KEY
```

Edit `.env` and set:

- `POSTGRES_PASSWORD` — generated value
- `DATABASE_URL` — must match the postgres credentials above (the password
  appears in **both** places; if you change one, change the other)
- `FRONTEND_ORIGIN=http://ec2-16-171-174-41.eu-north-1.compute.amazonaws.com`
  — the public URL, **no port and no trailing slash** (see Environment
  variables below)
- `SECRET_KEY` — generated value

```bash
chmod 600 .env
```

### Environment variables in production

| Variable          | Dev value                | Prod value              | Notes                                          |
|-------------------|--------------------------|-------------------------|------------------------------------------------|
| `FRONTEND_ORIGIN` | `http://localhost:5173`  | `http://ec2-16-171-174-41.eu-north-1.compute.amazonaws.com` | No port in prod — nginx serves on default :80 |
| `POSTGRES_PASSWORD` | any (local)            | `openssl rand -hex 32`  | Must also appear inside `DATABASE_URL`         |
| `DATABASE_URL`    | local postgres           | `postgresql://user:pass@db:5432/indecisive` | Host is `db` (the compose service name), not `localhost` |
| `SECRET_KEY`      | any (local)              | `openssl rand -hex 32`  | Rotating it logs everyone out (M03 sessions)   |

CORS origin matching is **exact** — scheme, host and port must all match:

- `http://ec2-16-171-174-41.eu-north-1.compute.amazonaws.com` and the same
  URL with `:80` are the same origin (browsers normalise the default port
  away), but adding `:5173` or switching to `https` would be **blocked**.
- The **public IP and the public DNS name are different origins** as far as
  CORS is concerned — always use the DNS name (the one in the console), and
  make sure the team bookmarks and `FRONTEND_ORIGIN` all use the same one.
- Pick one canonical URL for the team and use it consistently.

If a password ever contains special characters (`@`, `:`, `/`), it must be
URL-encoded inside `DATABASE_URL` — `openssl rand -hex 32` produces only
`[0-9a-f]`, so hex passwords are always safe.

### 5. Run it

```bash
# Local builds (initial skeleton deployment)
docker-compose up -d --build

# Alternatively, deploy a specific published release.
# Replace REPLACE_WITH_COMMIT_SHA with the required release SHA.
export IMAGE_TAG="REPLACE_WITH_COMMIT_SHA"

docker-compose -f docker-compose.yml -f docker-compose.ghcr.yml pull

docker-compose -f docker-compose.yml -f docker-compose.ghcr.yml up -d --no-build
```

Routine production deployments are handled automatically by GitHub Actions. Manual deployment should only be performed when required for infrastructure maintenance or recovery.

See [Continuous Deployment](cd.md) for operational procedures.

> ⚠️ **Never run `docker-compose down -v` on the instance** unless you
> intend to wipe the database. Plain `down` removes containers and networks
> but keeps the `postgres_data` volume; the `-v` flag deletes it too.

### 6. Verify

```bash
# On the instance
docker-compose ps                                   # all three Up, db healthy
curl -i http://localhost/api/health                 # 200, {"status":"ok"}

# From a dev machine (tests the security group + public DNS)
curl -i http://ec2-16-171-174-41.eu-north-1.compute.amazonaws.com/
curl -i http://ec2-16-171-174-41.eu-north-1.compute.amazonaws.com/api/health
```

If localhost works but the public curls fail, check the security group
inbound rules (port 80 from `0.0.0.0/0`).

## Automated CI/CD

Continuous integration and continuous deployment are implemented using separate GitHub Actions workflows.

Pull requests are verified by `ci.yml`, while changes merged into `main` trigger `cd.yml`.

The deployment workflow builds and publishes frontend and backend Docker images to GHCR using commit SHA tags, transfers the Compose configuration to EC2 and deploys the corresponding release.

The workflow also executes automated smoke tests against the public frontend and backend health endpoint.

See [Continuous Integration](ci.md) and [Continuous Deployment](cd.md) for workflow configuration, credentials, troubleshooting and recovery procedures.

The `docker-compose.ghcr.yml` overlay replaces local build definitions with published GHCR images using `build: !reset null`. It requires Compose v2.24 or later.

An explicit `IMAGE_TAG` environment variable must be supplied when using the GHCR overlay. The automated deployment workflow supplies this value automatically.

## Operational notes & gotchas

### Data persistence (`postgres_data` volume)

The `db` service mounts the named volume `postgres_data` at Postgres's data
directory. The volume is managed by Docker and lives outside any container,
so data survives normal container recreation and application redeployments.
Routine production deployments use both Compose files and an explicit release
SHA, as documented in [Continuous Deployment](cd.md). Do not use the base
configuration alone to restart a GHCR release.

Inspect the volume without modifying it:

```bash
docker volume ls
docker volume inspect indecisive_postgres_data
```

Removing containers does not normally remove named volumes. Never use
`docker-compose down -v` for routine production maintenance.

### Port map

| Port | Where              | Purpose                                    |
|------|-------------------|--------------------------------------------|
| 22   | EC2 host           | SSH                                        |
| 80   | EC2 host           | Public entry point (nginx)                 |
| 5000 | backend container  | gunicorn — internal only, reached via `backend:5000` |
| 5432 | db container       | postgres — internal only                   |
| 5173 | dev laptop only    | Vite dev server — never runs in production |

`EXPOSE` in a Dockerfile is documentation only; actual reachability comes
from compose `ports:` (published to the host) or the compose network
(reachable by service name). The backend binds `0.0.0.0:5000` so nginx can
reach it across the network — binding `127.0.0.1` would make it reachable
only from inside its own container (symptom: 502 through the proxy).

### `!reset` in `docker-compose.ghcr.yml`

`build: !reset null` is a Compose v2.24+ YAML tag meaning "remove the value
defined by the base file." Some IDE YAML schemas (`compose-spec.json`) don't
recognise the tag yet and show a false-positive *"Unresolved tag"* warning.
To verify image resolution, supply a release SHA and use
`docker-compose -f docker-compose.yml -f docker-compose.ghcr.yml config --images`.
Avoid sharing full Compose configuration output, which may contain secrets.

### Backend env var precedence

`app.py` calls `load_dotenv(backend/.env)` at startup. By default,
`load_dotenv()` does not override existing environment variables. Compose
explicitly supplies `FRONTEND_ORIGIN`, `DATABASE_URL` and `SECRET_KEY`
under `environment:`, so production values take precedence over local
`.env` defaults.

## Future considerations

- **Tailscale:** can be added later as an extra compose service (sidecar
  container) without changing anything above.
- **HTTPS:** drop a certificate + 443 listener into the frontend nginx
  container when a domain is available.
- **Migrations:** Postgres schema management arrives with M03 repositories;
  a one-shot `migrate` compose service or a gunicorn startup hook are both
  viable.
