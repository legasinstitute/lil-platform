---
id: m1-containers-with-docker
lang: en
title: "Containers with Docker"
minutes: 180
outcomes:
  - "Explain what a container is and why it helps."
  - "Write a Dockerfile and build an image."
  - "Run the app and its database with Docker Compose."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** 'Works on my machine' ends today

The portal runs on your laptop but setting it up on another machine is fiddly — right Node version, right Postgres, right env. **Containers** package the app with everything it needs so it runs the same anywhere. Containerise the API and run it alongside Postgres with one command.

## Concept

A **container** is your app plus its dependencies and runtime, isolated and portable. You describe how to build its **image** in a `Dockerfile`:

```dockerfile
FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev
COPY . .
EXPOSE 3000
CMD ["node", "server.js"]
```

`docker build -t kfl-api .` builds the image; `docker run -p 3000:3000 kfl-api` runs it. **Docker Compose** runs several containers together — your API and a Postgres — from one file:

```yaml
services:
  db:
    image: postgres:17
    environment: { POSTGRES_PASSWORD: ${DB_PASSWORD} }
    ports: ["5432:5432"]
  api:
    build: .
    environment: { DATABASE_URL: ${DATABASE_URL} }
    ports: ["3000:3000"]
    depends_on: [db]
```

`docker compose up` starts both. Keep images small (alpine base, `npm ci --omit=dev`), never bake secrets into the image (pass them as environment at run time), and add a `.dockerignore` (exclude `node_modules`, `.env`). Podman works the same if you installed it instead.

## Watch it done

Kojo writes the `Dockerfile` and `.dockerignore`, builds the image, and runs it. Then a `compose.yaml` with `db` and `api`; `docker compose up` brings up Postgres and the API together, the API connects via the compose network, and the portal works — on a colleague's machine too, unchanged. He checks the image has no `.env` baked in.

## Lab

1. Write a `Dockerfile` for the API (small base, `npm ci --omit=dev`, copy, expose, CMD) and a `.dockerignore`.
2. Build and run the image; confirm the API answers.
3. Write a `compose.yaml` running the API and a Postgres together; pass secrets as environment (from a git-ignored `.env`, documented in `.env.example` as `CHANGE_ME`). `docker compose up` and use the portal.
4. Commit the Dockerfile, .dockerignore and compose.yaml.

## Your variation

Add a healthcheck to the API service in compose (`test: curl -f http://localhost:3000/health`) so Compose knows when the API is actually ready, and make `api` wait for `db` to be healthy.

## Workplace note

Containers are how modern apps are shipped and run. A junior who can write a clean Dockerfile, keep secrets out of the image, and bring the whole stack up with `docker compose up` removes the single biggest source of 'works on my machine' pain for their team.
