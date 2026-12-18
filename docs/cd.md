# Continuous Deployment (CD)

## Overview

Indecisive uses GitHub Actions to automate application deployment to an AWS EC2 instance.

The deployment pipeline builds the frontend and backend Docker images, publishes them to GitHub Container Registry (GHCR), deploys the corresponding release to EC2 and verifies application availability through automated smoke tests.

Continuous integration and continuous deployment are implemented as separate workflows.

| Workflow | Trigger | Purpose |
|---|---|---|
| `ci.yml` | Pull request | Verify code quality, tests and builds |
| `cd.yml` | Push to `main` | Build, publish and deploy the application |

Branch protection requires passing CI checks and peer approval before changes can be merged into `main`.

## Deployment architecture

```text
Pull request
     |
     v
Automated CI checks + peer approval
     |
     v
Merge into main
     |
     v
Build frontend and backend Docker images
     |
     v
Publish images to GHCR
     |
     v
Authenticate with EC2 over SSH
     |
     v
Transfer Docker Compose configuration
     |
     v
Pull images matching commit SHA
     |
     v
Recreate application containers
     |
     v
Execute smoke tests
```

The production infrastructure is documented separately in [deployment.md](deployment.md).

## Workflow configuration

The deployment workflow is located at `.github/workflows/cd.yml` and is named `Run deployment`.

It executes automatically following a push to `main`.

The workflow consists of two jobs, both running on Ubuntu 22.04.

### Build and publish

The `build-and-publish` job:

1. Checks out the repository.
2. Builds the frontend Docker image.
3. Builds the backend Docker image.
4. Authenticates with GitHub Container Registry.
5. Publishes both images.

The job uses the automatically generated `GITHUB_TOKEN` for registry authentication, with `contents: read` and `packages: write` permissions.

### Deploy

The `deploy` job depends on the successful completion of `build-and-publish`.

It:

1. Checks out the repository.
2. Configures SSH credentials and host verification.
3. Verifies connectivity to EC2.
4. Transfers the Docker Compose configuration.
5. Pulls the images corresponding to the triggering commit.
6. Starts or recreates application containers.
7. Executes automated smoke tests.

If an earlier step fails, subsequent deployment steps do not execute.

## Container registry and versioning

Application images are published to:

- `ghcr.io/toranmarriott/indecisive-frontend`
- `ghcr.io/toranmarriott/indecisive-backend`

Both packages are publicly accessible, allowing EC2 to pull images without additional registry credentials.

Each image is tagged using the full Git commit SHA supplied by GitHub Actions.

For example:

```text
ghcr.io/toranmarriott/indecisive-frontend:<commit-sha>
ghcr.io/toranmarriott/indecisive-backend:<commit-sha>
```

Using commit-specific tags rather than `latest` provides:

- Traceability between deployed images and source code.
- Consistent frontend and backend release versions.
- Explicit selection of releases during deployment.
- The ability to redeploy previously published releases.

Published release tags should not be overwritten with unrelated builds.

As the images are public, credentials and other sensitive information must never be included in Docker images or frontend build output.

## Deployment credentials

Deployment uses a dedicated Ed25519 SSH key pair.

The public key is installed in `~/.ssh/authorized_keys` on EC2. The private key is stored in GitHub Actions repository secrets.

The deployment key is independent of the original team SSH key, allowing automated deployment access to be revoked separately.

### Required repository secrets

Configure these under:

Settings → Secrets and variables → Actions → Repository secrets.

| Secret | Purpose |
|---|---|
| `EC2_HOST` | Public DNS hostname of the EC2 instance |
| `EC2_USER` | SSH username |
| `EC2_SSH_KEY` | Dedicated deployment private key |
| `EC2_KNOWN_HOSTS` | Trusted SSH host key entry |

The workflow creates the necessary SSH files on its temporary runner and restricts private key permissions to `400`.

SSH connections use:

- `BatchMode=yes` to prevent interactive authentication prompts.
- `StrictHostKeyChecking=yes` to enforce server identity verification.
- `IdentitiesOnly=yes` to restrict authentication to the specified key.

Private keys must never be committed, printed in workflow logs or shared through messaging services.

### Host verification

The host key is pinned using the EC2 server identity previously accepted by the deployment maintainer's SSH client.

Independent verification of the original host fingerprint remains outstanding.

An infrastructure maintainer should confirm the fingerprint through a trusted administrative connection:

```bash
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

Unexpected host key changes must be investigated before updating the `EC2_KNOWN_HOSTS` secret.

Do not disable strict host verification to resolve authentication failures.

### Credential rotation

If the deployment key is compromised or requires replacement:

1. Generate a new dedicated SSH key pair.
2. Authorise the new public key on EC2.
3. Verify authentication using the new key.
4. Update the `EC2_SSH_KEY` repository secret.
5. Remove the old deployment public key from EC2's `authorized_keys`.

Preserve existing administrative access throughout this process.

## Docker Compose configuration

Production uses two Compose files:

| File | Purpose |
|---|---|
| `docker-compose.yml` | Defines application services, networking and persistent storage |
| `docker-compose.ghcr.yml` | Overrides local application builds with published GHCR images |

The overlay removes local build definitions using `build: !reset null` and selects images using the `IMAGE_TAG` environment variable.

The following interpolation syntax ensures that a release tag must be supplied:

```yaml
${IMAGE_TAG:?IMAGE_TAG must be set}
```

The deployment job sets `IMAGE_TAG` to the commit SHA associated with the workflow run.

Both Compose files are transferred to `/opt/indecisive` before deployment.

Application source directories do not need to be transferred because the application code is packaged inside the Docker images.

## Production deployment

The workflow executes the equivalent of the following commands on EC2:

```bash
set -e
cd /opt/indecisive

export IMAGE_TAG=<commit-sha>

docker-compose -f docker-compose.yml -f docker-compose.ghcr.yml pull

docker-compose -f docker-compose.yml -f docker-compose.ghcr.yml up -d --no-build
```

Replace `<commit-sha>` with the actual release SHA when executing these commands manually.

The `pull` command downloads the required images.

The `up -d --no-build` command starts or recreates containers using the downloaded images without building application images on EC2.

The `set -e` command stops remote execution if a command fails.

The production `.env` file is not transferred or overwritten by the workflow.

PostgreSQL data is retained in the existing `postgres_data` named volume.

## Deployment concurrency

The workflow uses a shared concurrency group named `production-deployment`.

```yaml
concurrency:
  group: production-deployment
  cancel-in-progress: false
```

This prevents multiple instances of the deployment workflow from executing simultaneously.

An active deployment is allowed to finish rather than being interrupted by a newer push.

GitHub may replace pending runs with newer runs. Concurrency does not guarantee that every intermediate commit will be deployed or that runs execute in strict chronological order.

Manual deployments must also be coordinated to avoid overlapping with an active workflow.

## Automated smoke tests

Following deployment, GitHub Actions makes HTTP requests to the public application endpoints.

| Endpoint | Purpose |
|---|---|
| `/` | Verify frontend accessibility |
| `/api/health` | Verify backend accessibility through nginx |

The backend health endpoint is expected to return:

```json
{"status": "ok"}
```

Smoke tests use `curl` with HTTP error handling, retries and connection/request timeouts.

Each request allows up to five retries, with a five-second delay between retries. Connection attempts are limited to ten seconds and individual requests to thirty seconds.

If either smoke test fails, the deployment workflow fails.

These checks verify basic HTTP availability. They do not validate every application feature, database operation or external API integration.

## Monitoring deployments

Deployment results are available under the repository's Actions tab.

Select the `Run deployment` workflow and inspect the relevant run.

A successful deployment should contain:

- A successful `build-and-publish` job.
- A successful `deploy` job.
- Successful frontend and backend smoke tests.

The workflow run's commit SHA identifies the release that was intended to be deployed.

To confirm the actual running images, connect to EC2 and execute:

```bash
docker ps
```

The frontend and backend image tags should match the deployed commit SHA.

## Troubleshooting

| Failure | Investigation |
|---|---|
| Docker image build fails | Review the relevant Dockerfile, dependencies and build logs |
| Registry authentication fails | Verify workflow token permissions and package access |
| Image publishing fails | Check package permissions and image naming |
| SSH authentication fails | Verify the deployment key, authorised public key and secret configuration |
| Host verification fails | Verify the hostname and trusted host key entry |
| File transfer fails | Check SSH connectivity and permissions on `/opt/indecisive` |
| Image pull fails | Confirm both images exist for the requested SHA and are publicly accessible |
| Compose fails | Check configuration syntax, image tags and required environment variables |
| Smoke tests fail | Inspect container status, application logs and network accessibility |

Useful diagnostic commands on EC2:

```bash
docker ps -a
docker images
df -h /
docker stats --no-stream

docker logs --tail 100 indecisive-frontend-1
docker logs --tail 100 indecisive-backend-1

curl -fsS http://localhost/
curl -fsS http://localhost/api/health
```

Do not expose production environment variables or credentials when sharing diagnostic output.

## Deployment recovery

The pipeline does not perform automatic rollback.

A failed deployment or smoke test requires investigation and, where necessary, manual recovery.

Before performing recovery, confirm that no automated deployment is currently running.

### Redeploy a previous release

Identify the last known working commit SHA from GitHub Actions or previous deployment records.

Confirm that both application images remain available in GHCR.

Connect to EC2 and navigate to the application directory:

```bash
cd /opt/indecisive
```

If the Compose configuration has changed since the target release, restore the corresponding compatible Compose files before continuing.

Set the release tag to the previous working commit:

```bash
export IMAGE_TAG=<previous-working-sha>
```

Pull and deploy the selected release:

```bash
docker-compose -f docker-compose.yml -f docker-compose.ghcr.yml pull

docker-compose -f docker-compose.yml -f docker-compose.ghcr.yml up -d --no-build
```

Verify the recovered application:

```bash
docker ps
curl -fsS http://localhost/
curl -fsS http://localhost/api/health
```

Also verify the application using its public URL.

### Recovery from the initial automated deployment

Before introducing automated deployment, the production application was running locally built images:

| Image | Original image ID |
|---|---|
| `indecisive-frontend:local` | `6eb9a04e884c` |
| `indecisive-backend:local` | `9a29911d7cd5` |

The original Compose configuration was backed up on EC2:

```text
/opt/indecisive/docker-compose.yml.bak
/opt/indecisive/docker-compose.ghcr.yml.bak
```

If the initial automated deployment fails, the original application can be restored using these backups and locally available images.

On EC2:

```bash
cd /opt/indecisive

cp docker-compose.yml.bak docker-compose.yml
cp docker-compose.ghcr.yml.bak docker-compose.ghcr.yml

docker-compose -f docker-compose.yml up -d --no-build --pull never
```

Verify container status and application accessibility after recovery.

This recovery procedure depends on the original images and configuration backups remaining available.

### Database protection

Never execute the following command on production unless database deletion is explicitly intended:

```bash
docker-compose down -v
```

The `-v` flag removes persistent volumes, including the PostgreSQL data volume.

Application rollback does not automatically reverse database schema changes. Future database migrations must include a compatible recovery strategy.

## Infrastructure maintenance

If EC2 is stopped and restarted, its public hostname may change.

In this event:

1. Update the `EC2_HOST` repository secret.
2. Verify the server identity and update `EC2_KNOWN_HOSTS`.
3. Update `FRONTEND_ORIGIN` in the production `.env`.
4. Redeploy the application using the current intended release.
5. Verify the public frontend and backend endpoints.

Docker images accumulate on EC2 over time. Monitor available disk space and remove obsolete images deliberately, retaining images required for recovery.

## Verification record

### Completed before initial production deployment

- [x] Frontend Docker image builds successfully.
- [x] Backend Docker image builds successfully.
- [x] Both images are published to GHCR.
- [x] Published image tags match the triggering commit SHA.
- [x] Dedicated deployment SSH key generated and authorised.
- [x] Manual SSH authentication verified.
- [x] Automated SSH authentication verified from GitHub Actions.
- [x] Remote command execution verified.
- [x] Original production images identified.
- [x] Original Compose configuration backed up.
- [x] Production disk capacity checked.
- [x] Existing backend health endpoint verified.
- [x] CI checks pass against the updated feature branch.

### Outstanding verification

- [ ] Automated Compose file transfer.
- [ ] First automated production deployment.
- [ ] Running image tags match the deployed commit SHA.
- [ ] Automated frontend and backend smoke tests pass.
- [ ] Production environment and persistent storage remain intact.
- [ ] Independent SSH host fingerprint verification.
- [ ] Manual rollback procedure tested.

## Known limitations

- Production runs on a single EC2 instance.
- Container replacement may cause brief application downtime.
- Rollback requires manual intervention.
- Production currently uses HTTP rather than HTTPS.
- Deployment smoke tests verify basic availability only.
- SSH deployment access uses the existing EC2 user rather than a restricted service account.
- The original SSH host fingerprint has not yet been independently verified.

These limitations should be considered when extending the application beyond its current project scope.
