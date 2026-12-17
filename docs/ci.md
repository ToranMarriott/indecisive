# Continuous Integration (CI)

## Overview

indecisive. uses GitHub Actions to automatically verify code quality and application stability before changes are merged into the default branch.

The CI pipeline ensures that frontend and backend tests pass, frontend code meets linting requirements, and the frontend can be successfully built for production.

## Workflow configuration

The workflow is defined in `.github/workflows/ci.yml` and is named **Run checks**.

The workflow automatically runs whenever a pull request is opened, reopened or updated. It applies to pull requests targeting any branch.

The workflow consists of two independent jobs, `frontend` and `backend`, which execute in parallel.

## Frontend checks

The frontend job performs the following steps:

1. Checks out the repository.
2. Configures Node.js using `frontend/.nvmrc`.
3. Installs dependencies using `npm ci`.
4. Executes Vitest tests.
5. Runs ESLint.
6. Verifies the production build.

Dependencies are installed using `npm ci` to ensure consistent, reproducible installations based on the committed lockfile.

Vitest runs in non-watch mode to ensure the test process terminates automatically.

The production build includes TypeScript compilation and Vite bundling.

## Backend checks

The backend job performs the following steps:

1. Checks out the repository.
2. Configures Python 3.13.8.
3. Installs dependencies from `backend/requirements.txt`.
4. Executes the Pytest test suite.

The Python version matches the version specified in the backend Dockerfile.

The backend runner is pinned to Ubuntu 22.04 to ensure compatibility with the required Python version.

A Python virtual environment is not required because each GitHub-hosted runner provides an isolated, temporary execution environment.

## Branch protection

The default branch is protected using a GitHub branch ruleset.

The following requirements must be satisfied before a pull request can be merged:

- The frontend CI job must pass.
- The backend CI job must pass.
- At least one peer approval must be obtained.
- The feature branch must be up to date with the default branch.
- Changes must be submitted through a pull request.

Force pushes and deletion of the default branch are also prohibited.

These protections ensure that changes are reviewed and validated against the latest version of the codebase before merging.

## Failure handling

If a command returns a non-zero exit code, GitHub Actions marks the corresponding step and job as failed.

Subsequent steps within the failed job are skipped. Other independent jobs continue executing.

A failed required status check prevents the pull request from being merged.

To investigate a failure:

1. Open the relevant pull request on GitHub.
2. Navigate to the failed check and select **Details**.
3. Identify the failed job and step.
4. Inspect the execution logs.
5. Reproduce and resolve the issue locally.
6. Commit and push the correction.

Pushing additional commits automatically triggers a new workflow run.

## Running checks locally

Developers are encouraged to run the relevant checks locally before pushing changes.

### Frontend

From the `frontend` directory:

```bash
npm ci
npm run test -- --run
npm run lint
npm run build
```

### Backend

From the `backend` directory, using an activated local Python virtual environment:

```bash
pip install -r requirements.txt
python -m pytest
```

## Maintenance

When updating the CI pipeline:

- Keep runtime versions aligned with development and production environments.
- Ensure GitHub Actions versions remain supported.
- Verify runner compatibility when changing Python versions.
- Commit dependency lockfiles and requirements files.
- Never commit credentials or production secrets.
- Ensure automated tests remain independent of production services and live external APIs.
- Update required status checks if workflow job identifiers change.

Changes to the workflow should be tested through a pull request before merging.

## Verification

The CI pipeline was verified during implementation using both successful and deliberately failing test runs.

The following behaviours were confirmed:

- Frontend and backend jobs execute independently.
- Valid code passes all configured checks.
- A failing frontend test causes the frontend job to fail.
- Subsequent linting and build steps are skipped following a test failure.
- The backend job continues independently.
- Failed required checks prevent merging.
- Peer approval is required before merging.
- Outdated branches must be updated before merging.
- Correcting a failing test restores a successful workflow.

All deliberately introduced test failures were corrected following verification.