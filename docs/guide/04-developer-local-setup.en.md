# 04 · Developer Local Environment & Simulation

> **English** | [中文](./04-developer-local-setup.zh-CN.md)
> **Audience:** Contributors, SDK & plugin developers

FNB keeps **day-to-day unit testing**, **PostgreSQL integration testing**, **mobile/desktop client development**, and **multi-actor simulation** cleanly separated on dedicated ports so none of them collide with a production Home Node.

---

## 1. Local Port Allocation Map

| Service / Tool | Default Local Port | Purpose | Safe to Stop When Idle? |
| :--- | :--- | :--- | :--- |
| Local Go API (`cmd/api`) | `127.0.0.1:8080` | Local backend development | Yes |
| Local Dev PostgreSQL (`fnb_dev`) | `127.0.0.1:5432` | Go Postgres integration & acceptance tests (`make test-db`) | Yes |
| Local Dev MinIO (`docker-compose.dev.yml`) | `127.0.0.1:9000` / `9001` | Optional local S3 replica testing | Yes |
| Mobile Metro Bundler (Expo) | `*:8081` | iOS / Android Dev Client hot reload | Yes |
| Ollama (local LLM) | `127.0.0.1:11434` | Local LLM inference (shared by dev worker or Sim Studio) | Yes (when not running AI jobs) |
| Local ASR Server | `127.0.0.1:8178` | Local speech-to-text inference | Yes (when not running ASR) |
| Sim Studio API (`fnb-sim-api`) | `127.0.0.1:8099` | Isolated simulation sandbox API | Yes |
| Sim Studio Postgres (`fnb-sim-postgres`) | `127.0.0.1:5439` | Isolated simulation database | Yes |
| Sim Studio MinIO (`fnb-sim-minio`) | `127.0.0.1:9009` / `9010` | Isolated simulation object storage | Yes |

---

## 2. Backend Testing: Fast Unit vs. PostgreSQL Integration

- **Fast Unit Tests (Zero External DB)**:
  - Running `go test ./...` in `<repo-root>/server` exercises the in-memory and embedded SQLite stores without needing PostgreSQL or Docker running.
- **PostgreSQL Integration & Acceptance Tests**:
  - `server/Makefile` targets (`db-create`, `migrate`, `run-db`, `test-db`, `acceptance-*`) default to `DATABASE_URL=postgres://localhost/fnb_dev?sslmode=disable`.
  - This local PostgreSQL 16 instance (installed via Homebrew on macOS or Docker via `deploy/docker-compose.dev.yml`) is **strictly for local backend development/testing**. It is completely separate from production nodes and from the Desktop Node Launcher's embedded SQLite file.
  - On macOS with Homebrew, you can stop it whenever you are not running Postgres tests (`brew services stop postgresql@16`) and start it again on demand (`brew services start postgresql@16`).

---

## 3. Client & Multi-Platform Development Chains

- **Mobile App (`app/`)**:
  - Type check & full test suite: `npm run typecheck && npm test`.
  - Dev Client hot reload: starts Metro on port `8081`.
- **Desktop Node Launcher (`node-launcher/`)**:
  - Go + Wails cross-platform binary & desktop UI (`darwin`, `windows`, `linux`).
  - Embeds SQLite by default so local desktop testing needs no external database.
- **Pocket Node (`pocket-node-android/`)**:
  - Embeds the same Go server core + SQLite inside an Android service; requires JDK 17 + Gradle to build APKs.

---

## 4. Isolated Simulation Sandbox (Sim Studio)

Sim Studio (`tools/sim-studio/`) lets you test multi-actor conversations, block drafts, and memory evolution without touching any real account or production node:

- **Hard Isolation**: Runs under its own Compose project (`name: fnb-sim`, network `fnb-sim-net`, volumes `fnb_sim_pgdata` / `fnb_sim_minio`) with `FNB_SIM_MODE=true` and `FNB_PEER_SYNC_ENABLED=false`.
- **Lifecycle**:
  ```bash
  node tools/sim-studio/cli.mjs up
  node tools/sim-studio/cli.mjs status
  node tools/sim-studio/cli.mjs down
  ```
- **Container Runtime Notes on macOS (Colima / Docker Desktop)**:
  - Lightweight macOS container runtimes like **Colima** run a Linux VM on demand and do **not** auto-start after a host reboot.
  - If Colima or Docker is stopped, all `fnb-sim-*` containers stop cleanly with zero background overhead. Remember to also close any temporary port-forwarding helpers pointing at `127.0.0.1:8099`.

---

## 5. Public Protocol & Documentation Hygiene Checks

Before opening a pull request to `fnb-open`, run the public validation and sanitization gates:

```bash
# Validate schemas, fixtures, and conformance runner
python3 tools/validate-public-artifacts.py

# Verify public docs contain no private IPs, local paths, or secrets
python3 tools/check-public-docs-hygiene.py docs/README.md docs/PUBLIC-DOCS-SANITIZATION-SPEC.md docs/guide
```
