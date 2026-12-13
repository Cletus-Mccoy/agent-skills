---
name: docker-compose-service-pattern
description: >-
  Authoring production-grade docker-compose service definitions. Use when writing
  or reviewing a compose file for a long-running service: healthchecks, restart
  policies, depends_on with start-order conditions, resource limits, logging
  caps, secret injection, and the networking/volume conventions that keep a
  service restart-safe and observable. General-purpose; no agent runtime needed.
license: MIT
compatibility:
  - Docker Engine 24+, docker compose v2
metadata:
  area: docker / compose service authoring
allowed-tools:
  - read_file
  - write_file
  - terminal
---

# Docker Compose service pattern

This covers the shape of a compose service that survives reboots, restarts under
load, and is observable without SSH-ing into the host. The goal is a service that
comes back healthy on its own and never silently eats disk.

## When to use

- Writing a new `docker-compose.yml` service for a long-running daemon or API.
- Reviewing an existing service for missing healthcheck, restart, or resource caps.
- Wiring a service that depends on a database or another service being *ready*,
  not merely *started*.

## The minimum viable service

Every long-running service needs all five of these. A service missing any of them
will eventually cause an outage that looks mysterious.

```yaml
services:
  api:
    image: registry.example.com/api:1.4.0   # pinned tag, never :latest
    restart: unless-stopped                  # survive daemon restart + crash
    healthcheck:                             # prove readiness, not just liveness
      test: ["CMD", "curl", "-fsS", "http://localhost:8000/health"]
      interval: 30s
      timeout: 5s
      retries: 3
      start_period: 20s                      # grace for slow boot
    deploy:
      resources:
        limits:
          cpus: "2.0"
          memory: 2g
    logging:
      driver: json-file
      options:
        max-size: "10m"                      # cap log growth
        max-file: "3"
```

### Why each line matters

- **`restart: unless-stopped`** — brings the service back after a crash or a host
  reboot, but respects an explicit `docker compose stop`. Use `always` only when
  you never want it to stay down.
- **`healthcheck`** — the difference between "the process exists" and "the service
  works." `start_period` prevents the healthcheck from killing a slow-booting
  service before it is ready.
- **`deploy.resources.limits`** — a single runaway service must not starve the host.
  Note: `deploy.resources` is honoured by `docker compose up` (v2) even without
  swarm; on legacy `docker-compose` v1 use `mem_limit`/`cpus` instead.
- **`logging.options.max-size`** — unbounded json-file logs fill the disk. Cap size
  and count on every service.

## depends_on with readiness, not just ordering

`depends_on` alone only controls *start order*, not whether the dependency is
*ready*. A service that connects to a database at boot will crash-loop if the
 database is up but not accepting connections. Use the long syntax with a
condition:

```yaml
services:
  api:
    image: registry.example.com/api:1.4.0
    depends_on:
      db:
        condition: service_healthy   # wait for db healthcheck to pass
  db:
    image: postgres:16
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5
```

`condition` accepts `service_started`, `service_healthy`, and `service_completed_successfully`.
Prefer `service_healthy` for anything the service talks to at startup.

## Secrets — never inline in the compose file

Do not put passwords or tokens in `environment:` in a committed file. Two clean
patterns:

**From a host file (bind-mounted secret):**

```yaml
services:
  api:
    secrets:
      - db_password
secrets:
  db_password:
    file: ./secrets/db_password.txt   # mode 0600 on the host, git-ignored
```

The app reads `/run/secrets/db_password`. Keep the secret file out of git and
owned by the service user.

**From an env file (not committed):**

```yaml
services:
  api:
    env_file: ./api.env   # listed in .gitignore
```

Either way the committed `docker-compose.yml` contains no secret material.

## Networking — isolate, do not expose everything

- Put services that only talk to each other on a private network; only the
  service that must be reached from outside gets a published `ports:` mapping.
- Prefer an internal network so a backend (database, queue) is unreachable from
  the host network and the internet:

```yaml
networks:
  backend:   # internal-only, no published ports
    internal: true
  frontend:
services:
  db:
    networks: [backend]
  api:
    networks: [backend, frontend]
    ports:
      - "127.0.0.1:8000:8000"   # bind to loopback; a reverse proxy fronts it
```

Bind published ports to `127.0.0.1` when a reverse proxy on the same host will
front them, rather than `0.0.0.0`, so the service is not directly reachable.

## Volumes — named, not anonymous

Use named volumes for anything that must survive recreation. Anonymous volumes
are orphaned on `down -v`-less recreations and leak disk.

```yaml
volumes:
  db_data:
services:
  db:
    volumes:
      - db_data:/var/lib/postgresql/data
```

## Pitfalls

- **`:latest` tags** — make deploys non-reproducible and rollbacks impossible.
  Pin an explicit tag or digest.
- **`depends_on` without `condition`** — start order is not readiness; the
  dependent service crash-loops against a not-yet-ready database.
- **No log cap** — json-file logs grow until the disk is full. Cap `max-size` and
  `max-file` on every service.
- **`deploy.resources` on compose v1** — silently ignored outside swarm. Verify
  your compose version honours it, or use `mem_limit`/`cpus`.
- **Healthcheck that only checks the PID** — `pgrep`-style checks pass while the
  app is broken. Hit a real health endpoint.
- **Secrets in `environment:`** — they land in `docker inspect` and in the
  committed file. Use secrets or an env file.
