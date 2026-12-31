# 02 · Self-Hosting & Deployment Guide

> **English** | [中文](./02-self-hosting-deployment.zh-CN.md)
> **Audience:** Self-hosters, home-server operators

All official FNB node editions run the **exact same Go core logic** (`api`, auth, encryption, job routing). The only differences are packaging and the storage engine underneath.

---

## 1. Choosing the Right Deployment Form

| Deployment Form | Ideal Scenario | Database | Always-On? | Recommended When |
| :--- | :--- | :--- | :--- | :--- |
| **Desktop Node Launcher** (macOS / Windows / Linux, Wails v3 native multi-window) | Personal single-computer setup with zero Docker/DB experience | Embedded SQLite | Only while computer is awake | Trying FNB quickly or running a personal workstation node |
| **Linux Docker Node** (`docker compose`) | 24×7 home server, NAS, or VPS; multi-user households or friends nodes | PostgreSQL 16 + pgvector | **Yes (24×7)** | Primary production personal node with mobile access anywhere |
| **Pocket Node (Android)** | Repurposing an idle Android phone as a silent, low-power personal node | Embedded SQLite | **Yes (plugged in)** | Ultra-low-power 24×7 node without buying a NAS or server |

> **Rule of thumb:** If you already run a 24×7 Linux Docker Home Node, keep it as your primary node and run your laptop/workstation strictly as a **Compute Worker** (`cmd/worker`) rather than replacing the home server with a Desktop Launcher.

---

## 2. Linux Docker Node Standard Topology

A standard Linux Docker deployment consists of **four core services** plus **two optional profiles**:

### Core Services (Always Enabled)
- **`postgres`**: PostgreSQL 16 with `pgvector` (`pgvector/pgvector:pg16`), backed by a persistent volume (`fnb_pgdata`).
- **`migrate`**: One-shot container running `/migrate` against `DATABASE_URL` before `api` starts (`restart: "no"`).
- **`api`**: The main HTTP/WebSocket server (`/api`, exposes port `8080` internally, commonly mapped to `8090` on the host) with persistent volume `/var/lib/fnb/assets`.
- **`im-worker`**: Co-located background process (`/im-worker`) consuming the `im` queue directly from Postgres.

### Optional Profiles (Enable Only When Needed)
1. **`COMPOSE_PROFILES=s3` (`minio` / S3-compatible replica)**
   - **When to enable**: You want encrypted secondary media copies (`AES-256-GCM`), sensitivity-based off-disk redundancy, or preparation for hot/cold storage tiering.
   - **Required env**: `FNB_ENCRYPTION_KEY`, `FNB_STORAGE_SYNC_BACKGROUND=1`, plus `FNB_MINIO_ENDPOINT` / `FNB_MINIO_ACCESS_KEY` / `FNB_MINIO_SECRET_KEY` (or external S3 equivalents).
   - **When to skip**: Single-disk setups already covered by external host/NAS backups work 100% without `s3`.
2. **`COMPOSE_PROFILES=worker` (Co-located `worker` container)**
   - **When to enable**: The Linux host itself has enough CPU/GPU headroom to run 24×7 background compute or connect to a local ASR/Ollama service.
   - **Naming tip**: Give each worker a clear host-oriented ID such as `FNB_WORKER_ID=server-worker` or `FNB_WORKER_ID=workstation-worker` so you never confuse which machine owns which worker.
   - **When to skip**: Low-power NAS hosts that delegate heavy AI/ASR jobs to a separate workstation or laptop worker.

---

## 3. Minimal Environment Configuration Template

Copy the deployment template to `.env` (never commit `.env` to git) and populate the required values:

```bash
# Node identity & public reachability
FNB_NODE_NAME=my-home-node
FNB_SERVICE_NAME=My Home Node
FNB_PORT=8090
FNB_PUBLIC_URL=https://node.example.com
FNB_CORS_ORIGINS=https://node.example.com

# Core secrets (generate 32-byte base64 key with `cmd/api -generate-key`)
FNB_DB_PASSWORD=replace-with-strong-db-password
FNB_ENCRYPTION_KEY=replace-with-base64-32-byte-key
FNB_API_KEYS=replace-with-long-random-admin-key
FNB_SECURITY_OTP_PEPPER=replace-with-random-pepper

# Remote compute worker keys (format: worker_id:secret, comma-separated)
FNB_WORKER_API_KEYS=compute-worker-1:replace-with-worker-secret

# Persistent node identity (must stay on the persistent volume)
FNB_NODE_KEY_PATH=/var/lib/fnb/assets/node_identity.json
FNB_PEER_SYNC_ENABLED=false

# Email notifications: mock (logs only) or configured SMTP/API provider
FNB_MAIL_PROVIDER=mock
```

### Starting and Verifying

```bash
# Start core stack (postgres + migrate + api + im-worker)
docker compose -f deploy/docker-compose.yml --env-file deploy/.env up -d --build

# Verify health
curl -fsS http://127.0.0.1:8090/healthz
# Expected: {"service":"my-home-node","status":"ok"}
```

---

## 4. Public Ingress & Registration Security

- **Public Ingress**: Expose only the `api` port through a TLS-terminating reverse proxy (Caddy / Nginx) or an outbound tunnel (`cloudflared` / Tailscale Funnel) pointed at `https://node.example.com`. Never expose PostgreSQL (`5432`) or MinIO (`9000/9001`) to the public internet.
- **Owner Claim, Unified QR Onboarding & Invite Gate**:
  - The first account registered claims node ownership; fresh nodes support role-split onboarding, unified single-QR owner pairing, and passwordless mobile-to-desktop QR sign-in.
  - By default, `registration_mode` locks to `owner_invite_only` after ownership is claimed.
  - To onboard family or friends, the owner issues a **time-limited, single-use invite QR code** from the App, Desktop Console, or CLI.
- **Multi-Node Isolation vs. Peer Sync**:
  - For an isolated test or friends node, keep `FNB_PEER_SYNC_ENABLED=false` with its own database, volume, and domain (`https://friends.example.com`).
  - For active-active dual-node setups, enable `FNB_PEER_SYNC_ENABLED=true` and complete mutual `pair + trust` using each node's persistent Ed25519 identity.

---

## 5. Safe Backup, Upgrade & Rollback Checklist

1. **Pre-Upgrade Backup**:
   - Take a custom-format PostgreSQL dump (`pg_dump -Fc`) and verify its archive table of contents (`pg_restore --list`).
   - Tag the currently running `api` and `im-worker` images with a timestamp before rebuilding.
2. **Preserve Persistent State**:
   - Never delete the `fnb_assets` volume during routine upgrades — losing `node_identity.json` generates a new genesis fingerprint that will refuse to boot against an existing database.
3. **Config-Only Restart**:
   - When changing only `.env` variables (such as worker keys or notification settings), restart without rebuilding images:
     ```bash
     docker compose -f deploy/docker-compose.yml --env-file deploy/.env up -d --no-build api
     ```
4. **Rollback**:
   - **L1 (Code/Image Rollback)**: Retag the previous image backup and restart `api` / `im-worker` (safe when no incompatible schema migration was applied).
   - **L2 (Full State Rollback)**: Stop `api` / `im-worker`, restore the pre-upgrade `pg_dump -Fc` archive, and bring up the previous image tag.
