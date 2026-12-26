---
id: m2-ci-cd-pipeline
lang: en
title: "A CI/CD pipeline"
minutes: 180
outcomes:
  - "Run tests and checks automatically on every push."
  - "Build artifacts and gate merges on green checks."
  - "Deploy automatically when the main branch passes."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Automate the boring, dangerous bits

People forget to run tests, lint, or the build before merging — and broken code reaches `main`. Set up **CI/CD**: on every push, a pipeline runs your tests, type-check and build automatically, and refuses to merge if anything is red. Then, when `main` is green, it deploys. This is exactly how the repository you have been pushing to works.

## Concept

**Continuous Integration (CI)**: every push triggers an automated run of your checks. **Continuous Deployment (CD)**: a green `main` is released automatically. With **GitHub Actions**, a workflow file describes it:

```yaml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: "20" }
      - run: npm ci
      - run: npm run typecheck      # tsc --noEmit
      - run: npm test               # unit + API + component tests
      - run: npm run build          # the front-end build
```

**Pin versions** (`@v4`, `node-version: "20"`) so runs are reproducible. Make these checks **required** so a pull request cannot merge until they pass (branch protection). For **CD**, add a deploy job that runs only on `main` and pushes the built site/image to your host. Secrets (deploy tokens) live in the CI provider's **encrypted secrets**, never in the repo.

## Watch it done

Kojo adds `.github/workflows/ci.yml` with the job above. He opens a pull request; the checks run and show green. He pushes a commit that breaks a test; the PR check goes red and GitHub blocks the merge. He fixes it; green; merge. On `main`, the deploy job publishes the new version. No human has to remember to run anything.

## Lab

1. Add scripts to `package.json`: `typecheck` (`tsc --noEmit`), `test`, `build`.
2. Add a GitHub Actions workflow that, on push and PR, checks out, installs, and runs typecheck + test + build, with versions pinned.
3. Push a branch and open a PR; watch the checks run. Break something to see it go red; fix it to see green.
4. (If your host allows) add a deploy job gated to `main`, with the deploy token in encrypted CI secrets. Commit the workflow.

## Your variation

Add a `lint` step (`npm install -D eslint`, a basic config, `npm run lint`) to the pipeline so style/quality problems are caught automatically too.

## Workplace note

Every serious team gates merges on a green pipeline and deploys from it. Being able to write a CI workflow, pin its versions, make checks required and keep deploy secrets in the CI vault is core DevOps literacy that makes you useful on day one.
