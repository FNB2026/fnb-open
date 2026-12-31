# 01 · System Architecture & Component Map

> **English** | [中文](./01-system-architecture.zh-CN.md)
> **Audience:** Self-hosters, ecosystem developers, contributors

FNB is designed as a **local-first, sovereign personal memory and relationship operating system**. Rather than bundling storage, messaging, and heavy AI inference into a single monolithic server, FNB separates responsibilities across **four decoupled planes** so you can start on one laptop or phone and later scale to a 24×7 home server with dedicated GPU/NPU compute.

---

## 1. The Four Architectural Planes

```mermaid
flowchart LR
  subgraph Client["Client Plane"]
    App["Mobile App (iOS / Android)"]
    Desktop["Desktop Launcher (macOS / Win / Linux)"]
  end

  subgraph Home["Home Node Plane (Source of Truth)"]
    API["Core API (cmd/api)"]
    IMW["IM Queue Worker (cmd/im-worker)"]
    DB[("Database (PostgreSQL + pgvector / SQLite)")]
    Vol[("Local Asset Volume (/var/lib/fnb/assets)")]
    API --> DB
    IMW --> DB
    API --> Vol
  end

  subgraph Replica["Storage Replica Plane (Optional s3 Profile)"]
    S3[("MinIO / S3-Compatible Bucket (AES-256-GCM Ciphertext)")]
  end

  subgraph Compute["Compute Worker Plane (Pluggable)"]
    W["Distributed Worker (cmd/worker)"]
    LLM["Local LLM (Ollama / OpenAI-Compat)"]
    ASR["Local ASR (Qwen3-ASR / SenseVoice / Whisper)"]
    W --> LLM
    W --> ASR
  end

  App -- "HTTPS / WebSocket" --> API
  Desktop -- "HTTPS" --> API
  API -- "Async Encrypted Sync" --> S3
  W -- "Outbound HTTP (Poll, Lease, Submit)" --> API
```

1. **Home Node Plane (`api` + Database + `im-worker`)**: The always-on source of truth. Owns user authentication, memories, IM rooms, blocks, nodes, job scheduling, result verification, and private media streaming.
2. **Compute Worker Plane (`worker` + LLM / ASR)**: Stateless, pluggable compute workers running on any machine with CPU/GPU/NPU headroom. Workers connect **outbound** to the Home Node over HTTP — compute hosts never need inbound firewall ports.
3. **Storage Replica Plane (Local Volume + Optional `s3`)**: Primary media lives on the Home Node's local volume. When the optional `s3` profile is enabled, encrypted copies are asynchronously replicated to MinIO or any S3-compatible bucket.
4. **Client Plane (Mobile App / Desktop Console / Pocket Node)**: Local-first user surfaces that cache state, record media, and sync with the Home Node. The Desktop Launcher uses a native multi-window architecture (Wails v3) with unified QR onboarding and passwordless mobile-to-desktop QR sign-in.

---

## 2. Core Component Dictionary

| Component | Binary / Runtime | Direct DB Access? | Queues / Protocol | Core Responsibility |
| :--- | :--- | :--- | :--- | :--- |
| **Core API (`api`)** | Go (`cmd/api`) | Yes | HTTP / WebSocket | Auth, memories, IM, blocks, nodes, compute router, lease & result verification, media streaming, node profile & invites |
| **IM Queue Worker (`im-worker`)** | Go (`cmd/im-worker`) | Yes | `im` queue (in-DB) | Co-located background worker for conversation flow analysis (`im.flow.analyze`), block draft generation, and node promotion. Must run alongside `api` and the database. |
| **Distributed Worker (`worker`)** | Go (`cmd/worker`) | **No** (HTTP + Worker Key) | `ai`, `asset`, `default` | Remote or local compute executor for `audio.transcribe`, LLM summarization/refinement, logic replay, fluidity analysis, and intent extraction. |
| **Database (`postgres` / `sqlite`)** | PostgreSQL 16 + pgvector, or embedded SQLite | — | SQL | Linux Docker nodes use PostgreSQL; Desktop Launcher and Pocket Node embed SQLite with zero external DB setup. |
| **Migration Runner (`migrate`)** | Go (`cmd/migrate`) | Yes | One-shot CLI | Applies versioned schema migrations (`schema_migrations`) before `api` and `im-worker` start, then exits with code `0`. |
| **Encrypted Replica Target (`s3`)** | MinIO or external S3 bucket (optional) | No | S3 API (`AES-256-GCM`) | Secondary encrypted media replica, sensitivity-based routing, and foundation for hot/cold storage tiering. |

### Why `im-worker` and `worker` Are Separate
- **`im-worker`** is the Home Node's internal housekeeper: it shares the database and encryption keys with `api` to turn raw chat streams into structured block drafts. Without it, chats remain raw messages.
- **`worker`** is an untrusted-boundary compute executor: it never touches the database, authenticates with a scoped Worker Key, fetches only lease-bound inputs (such as a single audio file for transcription), and submits canonical-hashed results that `api` independently verifies before writing back.

---

## 3. Core Data & Control Flows

### 3.1 Voice Memory & Auto-Transcription Closed Loop

```mermaid
sequenceDiagram
  participant App as Mobile App
  participant API as Home Node API
  participant DB as Database
  participant W as Compute Worker (ffmpeg + ASR)

  App->>API: POST /v1/app/memories/audio (audio + sha256)
  API->>DB: Atomic insert memory (transcription=pending), asset, job (deferred)
  API-->>App: 201 Created
  W->>API: POST /v1/jobs/claim (queue=ai)
  API->>DB: Route deferred job & grant lease (lease_id, lease_epoch)
  API-->>W: Leased audio.transcribe job
  W->>API: POST /v1/jobs/{id}/transcription-input (lease proof)
  API-->>W: Audio stream + optional lexicon prompt
  W->>W: Decode via ffmpeg (16 kHz mono WAV) + run ASR
  W->>API: POST /v1/jobs/{id}/results (result + canonical hash)
  API->>API: Automatic hash & schema verification
  alt Verified
    API->>DB: Write transcript & status=completed to memory metadata
  else Rejected (max attempts reached)
    API->>DB: Mark job failed & write status=failed to memory metadata
    App->>API: POST /v1/app/memories/{id}/transcription/retry
    API->>DB: Enqueue fresh deferred job & reset status=pending
  end
```

Key design invariants:
- **Lease fencing**: Every worker input fetch and result submission must carry a valid `(worker_id, lease_id, lease_epoch)` before lease expiry.
- **Automatic schema verification**: `audio.transcribe` enforces a required `transcript` string field. Missing `ffmpeg` or ASR errors cannot silently corrupt a memory's text.
- **No infinite "Transcribing..." loops**: Terminal failures write `status: "failed"` back to `memories.metadata.transcription` (and reads reconcile any legacy pending rows whose latest job is already `failed`), enabling one-tap retry from the App.

### 3.2 Encrypted Object Storage Sync (`s3` Profile)
1. Uploaded media is persisted first to the Home Node's private local volume (`/var/lib/fnb/assets`) — core features work 100% even with `s3` disabled.
2. When `s3` is enabled (`FNB_STORAGE_SYNC_BACKGROUND=1` + `FNB_ENCRYPTION_KEY`), `StorageSyncService` evaluates the owner's `StoragePolicy` (`AllowedProviders`, `Sensitivity`, `AllowExternal`).
3. Before leaving the Home Node, the payload is encrypted with `AES-256-GCM` (`replica_encryption: aes-256-gcm-v1`) as opaque `application/octet-stream` bytes.
4. After writing to MinIO or an external S3 bucket, the node **reads back, decrypts, and verifies the original SHA-256** before recording the replica in `data_locations`.

This turns S3 into a **zero-trust encrypted staging & redundancy layer**: protecting against single-disk failure, enforcing sensitivity boundaries, and laying the groundwork for future hot/cold media tiering.

### 3.3 Same-Node Physical Deduplication (CAS Pool & Hard Links)
When multiple household accounts share a Home Node, identical photos, voice recordings, or attachments frequently appear across rooms and accounts. The Home Node maintains a local content-addressed storage (CAS) pool for **SHA-256** physical deduplication:
- **Strict logical isolation, shared physical blocks**: Per-account metadata, permissions, and logical paths remain completely isolated, while identical payloads share read-only-hardened hard links on disk with streaming pass-through for large files.
- **Zero-overhead stats & overnight two-phase GC**: Deduplication metrics are served from a lightweight cache, and unreferenced physical blobs are reclaimed safely by a throttled overnight two-phase garbage collector without disrupting daytime I/O.

### 3.4 Dual-Track Universal Import Engine
FNB separates ingestion into a **real-time capture track** (live chats, voice notes, photos) and a **batch historical archive track** (chat exports, photo libraries, historical call recordings):
- The desktop Import Center and CLI expose dual-track throughput/progress metrics alongside OS-specific permission guidance (macOS / Windows).
- Imported archives, offline photo scene indexes, and face-label calibrations feed into the same traceable asset pipeline and automatically queue into the account-isolated V5 memory derivation pipeline.

---

## 4. Storage Backend Matrix (PostgreSQL vs. SQLite)

| Dimension | PostgreSQL 16 + pgvector | Embedded SQLite |
| :--- | :--- | :--- |
| **Used By** | Linux Docker Home Nodes, local dev integration tests (`fnb_dev`) | Desktop Node Launcher (macOS / Windows / Linux), Pocket Node (Android) |
| **Operational Footprint** | Separate container (`postgres`), supports `pg_dump -Fc` snapshots | Single local database file, zero external dependencies |
| **Multi-User & Concurrency** | High write concurrency (`FOR UPDATE SKIP LOCKED` job leases) | Single-host / small-household concurrency (serialized write lock) |
| **Vector Search** | Native `pgvector` extension | Application-level fallback |
| **Domain Parity** | Identical HTTP API, encryption envelope, job routing, and auth semantics | Identical HTTP API, encryption envelope, job routing, and auth semantics |

Both backends implement the same repository contract so clients cannot tell — and do not need to care — whether a Home Node runs on a Docker server, a desktop computer, or a repurposed phone.
