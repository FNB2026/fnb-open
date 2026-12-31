# 03 · Local AI & Compute Workers

> **English** | [中文](./03-compute-and-ai-workers.zh-CN.md)
> **Audience:** Self-hosters adding local GPU/NPU compute; operators mixing a 24×7 Home Node with laptop or workstation compute

FNB keeps the Home Node small and always-on, and treats heavy inference as **optional, pluggable compute**. The node owns data, policy, leases, and result verification; a worker owns only execution. This guide covers how workers register and stay alive, which engines they can run, the `ffmpeg` startup gate, how the Desktop Launcher reuses models, and how account-level policies and retry backoff decide whether a job ever leaves the node.

---

## 1. Why Split Storage from Compute

| Plane | Typical Host | Always-On | Responsibility |
| :--- | :--- | :--- | :--- |
| **Home Node** | Low-power home server, NAS, or an idle Android phone | Yes | API, database, IM queue, job routing, encryption, media storage, result verification |
| **Compute Worker** | Laptop, workstation, or a server with GPU/NPU headroom | No | LLM, embeddings, speech-to-text, and other CPU/GPU-heavy task execution |
| **Inference Engines** | Same host as the worker | No | Ollama, OpenAI-compatible LLM endpoints, Qwen3-ASR, SenseVoice, whisper.cpp |

```mermaid
flowchart LR
  subgraph Home["Home Node (source of truth)"]
    API["Core API"]
    DB[("PostgreSQL / SQLite")]
    IMW["im-worker"]
    API --> DB
    IMW --> DB
  end

  subgraph Compute["Compute Host (optional)"]
    W["worker"]
    LLM["Ollama / OpenAI-compatible LLM"]
    ASR["Qwen3-ASR / SenseVoice / whisper.cpp"]
    W --> LLM
    W --> ASR
  end

  W -- "outbound: register, heartbeat, claim, fetch input, submit result" --> API
```

The worker never accepts inbound connections, never receives database credentials, and never reads the node's filesystem. It authenticates with a scoped Worker key and talks to the node over outbound HTTP only. That is why a laptop behind NAT can contribute compute without opening a single firewall port.

---

## 2. Worker Lifecycle: Register, Heartbeat, Claim, Submit

### 2.1 Registration

A worker announces itself with `PUT /v1/workers/{worker_id}`. The payload advertises:

| Field | Purpose |
| :--- | :--- |
| `owner_user_id` | The account that owns the hardware |
| `delegated_user_ids` | Other accounts explicitly allowed to send jobs to this hardware |
| `device_type` | Free-form host category (for example `workstation` or `home-server`) |
| `queues` | Queues the worker consumes (`ai`, `asset`, `default`) |
| `task_types` | Concrete capabilities such as `audio.transcribe`, `memory.summarize`, `llm`, `embed` |
| `privacy_zone` / `allows_sensitive` | Whether the host may receive sensitive workloads |
| `heartbeat_ttl_seconds` | How long the registration stays valid without a heartbeat |
| `metadata` | Honest runtime facts: OS, architecture, compute origin, model slots, `ffmpeg_ready`, `asr_ready`, ASR provider and model |

### 2.2 Heartbeat and Liveness

The worker sends `POST /v1/workers/{worker_id}/heartbeat` on a fixed interval. Defaults are deliberately conservative:

| Setting | Default | Meaning |
| :--- | :--- | :--- |
| `FNB_WORKER_POLL_SECONDS` | `3` | How often the worker asks for work |
| `FNB_WORKER_HEARTBEAT_SECONDS` | `30` | Heartbeat interval |
| Heartbeat TTL | `3 × heartbeat` (`90` seconds) | Registration expires if no heartbeat arrives |
| `FNB_WORKER_LEASE_TTL_SECONDS` | `120` | How long a claimed job remains leased |
| `FNB_WORKER_CLAIM_LIMIT` | `4` | Maximum jobs claimed per poll |

Liveness is **computed, not trusted**. The database column `online_status` may still say `online`, but routing evaluates `last_heartbeat_at + heartbeat_ttl_seconds` on every read. A worker whose heartbeat is older than its TTL is treated as offline and receives no new jobs. This is why historical `online` rows are harmless; see [05 · Diagnostics](./05-diagnostics.en.md).

### 2.3 Claim, Lease, and Result Submission

1. **Claim**: `POST /v1/jobs/claim` with `worker_id`, `queue`, `limit`, and `lease_ttl_seconds`. The node atomically moves matching jobs to `processing` and returns a lease.
2. **Fence**: every later call must carry the tuple `(worker_id, lease_id, lease_epoch)`. A renewed or stolen lease invalidates older epochs; stale calls receive `409 stale_job_lease`.
3. **Input fetch**: for transcription, `POST /v1/jobs/{id}/transcription-input` with the lease proof streams only the bound audio asset, plus an optional personal lexicon prompt in `X-FNB-Whisper-Prompt`.
4. **Submit**: `POST /v1/jobs/{id}/results` with the result object, a canonical SHA-256 hash, an execution log hash, and the lease proof. The node recomputes the hash, validates the task schema and output references, and only then materializes the result.
5. **Lease maintenance**: `POST /v1/jobs/{id}/lease/renew` extends a live lease; `POST /v1/jobs/{id}/lease/release` returns work voluntarily. An expired lease never blocks the queue: the job can be reclaimed and fenced.

### 2.4 Multiple Nodes

A single worker process can serve more than one node. Set `FNB_NODE_URLS` to a comma-separated list and, when each node uses a different secret, `FNB_WORKER_SECRETS` to `url=secret` pairs. Nodes not listed in `FNB_WORKER_SECRETS` fall back to the shared `FNB_WORKER_SECRET`.

---

## 3. Engine Matrix

FNB does not bundle a model runtime. It adapts to engines you already run, and keeps the engine label in telemetry so you can tell which path produced a result.

| Capability | Engine | Protocol | Key Environment Variables | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **LLM & embeddings** | Ollama | Native `/api/tags`, `/api/generate`, `/api/embeddings` | `FNB_OLLAMA_URL`, `FNB_OLLAMA_MODEL`, `FNB_EMBED_MODEL` | Defaults: `qwen2.5:7b` and `nomic-embed-text`; loopback endpoint is classified `local_offline` |
| **LLM (remote)** | OpenAI-compatible API | OpenAI chat/completions contract | `FNB_CLOUD_LLM_URL`, `FNB_CLOUD_LLM_API_KEY`, `FNB_CLOUD_LLM_MODEL` | Classified `cloud_api`; blocked unless the account policy explicitly allows it |
| **Speech-to-text** | Qwen3-ASR | OpenAI-compatible `/v1/audio/transcriptions` | `FNB_ASR_PROVIDER=qwen3-asr`, `FNB_ASR_URL`, `FNB_ASR_MODEL`, `FNB_ASR_API_KEY` | Provider label is preserved in job telemetry |
| **Speech-to-text** | SenseVoice | OpenAI-compatible `/v1/audio/transcriptions` | `FNB_ASR_PROVIDER=sensevoice`, `FNB_ASR_URL`, `FNB_ASR_MODEL` | Control tags such as `<|zh|>` or `<|NEUTRAL|>` are stripped before submission |
| **Speech-to-text** | whisper.cpp | Native `/inference` | `FNB_ASR_PROVIDER=whisper-cpp` or legacy `FNB_WHISPER_URL` | The server binds its model at startup; the configured model is telemetry only |
| **Speech-to-text** | Generic OpenAI-compatible | `/v1/audio/transcriptions` | `FNB_ASR_PROVIDER=openai-compat` or unset provider | Default protocol when an ASR URL is present without a provider label |

Shared ASR contract:

- The endpoint must return JSON with a non-empty `text` field. An empty transcript is an error, never a successful memory update.
- One upload is capped at **32 MiB**; the worker's HTTP client uses a **60-second** timeout per transcription request.
- Audio is decoded locally to **16 kHz mono `pcm_s16le` WAV** before it reaches the ASR endpoint, so engines always receive a predictable format.

### Compute Origin Is Reported Honestly

Every worker classifies its inference endpoint into one of three tiers:

| Origin | Typical Endpoint | Routing Weight |
| :--- | :--- | :--- |
| `local_offline` | `127.0.0.1`, `localhost` | Highest |
| `lan_trusted` | Private LAN, `.lan`, `.local`, `.home.arpa`, tailnet names | Medium |
| `cloud_api` | Public internet endpoint | Lowest; requires an explicit policy opt-in |

`FNB_WORKER_COMPUTE_ORIGIN` can override the auto-classification when the resolved endpoint is not cloud, but a public cloud endpoint can never be relabeled as local or LAN. Compute origin is stored in worker metadata and used by the router.

### 3.1 V5 Recursive Memory Derivation & Context Guardrails

Under the V5 tiered event pyramid, local LLM workers execute layer-by-layer recursive derivation (`L0 → L1 → L2 → L3`) with dedicated scheduling and output guardrails:

- **`deferred` routing & account isolation**: Derivation jobs route through the `deferred` queue with per-account `realtime_backlog` isolation (plus unowned fallback), preventing one account's historical archive backfill from starving another member's live derivation.
- **Unready Ollama worker filtering**: The router skips Ollama workers that are not yet ready before dispatching derivation jobs, avoiding avoidable claim-and-timeout churn.
- **Tier locking & `L0 source_refs` anchoring**: Both prompt framing and result validation lock the target tier and keep `L0 source_refs` anchored so models cannot skip levels; every derived output lands in the user's review workbench as a draft before becoming canonical.
- **Context sizing & truncation detection**: Ollama requests explicitly set `num_ctx=16384`, paired with prompt budget truncation and output-truncation detection so truncated generations trigger controlled retries rather than writing partial blocks.

---

## 4. The `ffmpeg` Startup Gate

Transcription is only advertised when the worker can actually decode audio. At startup the worker calls the equivalent of `exec.LookPath("ffmpeg")`:

- **`ffmpeg` present**: `audio.transcribe` is added to the advertised task types when an ASR endpoint is configured.
- **`ffmpeg` missing**: the worker logs a warning, omits `audio.transcribe`, and reports `ffmpeg_ready: false` in its registration metadata. Even if `FNB_WORKER_TASK_TYPES` explicitly lists `audio.transcribe`, the capability is stripped.

This gate prevents a silent failure mode where a worker accepts transcription jobs, fails every one at runtime, and burns retry attempts.

### Decode Boundary

The worker stages at most **10 MiB** of compressed input, decodes with a **30-second** timeout, and accepts at most **32 MiB** of decoded WAV. `ffmpeg` is invoked directly (no shell), with `-protocol_whitelist file` and `-format_whitelist mov,mp3,aac,wav`. Output is `-ac 1 -ar 16000 -c:a pcm_s16le` with `+bitexact`, which keeps the WAV header canonical and makes duration/RTF telemetry exact.

### Worker Environment Reference

| Variable | Default | Scope |
| :--- | :--- | :--- |
| `FNB_WORKER_ID` | `mac-worker-1` (development default) | Identity; must match `FNB_WORKER_API_KEYS` on the node |
| `FNB_WORKER_SECRET` | — (required) | Shared Worker secret |
| `FNB_WORKER_SECRETS` | — | Per-node overrides as `url=secret` pairs |
| `FNB_NODE_URL` / `FNB_NODE_URLS` | `http://127.0.0.1:8080` | One node, or several comma-separated nodes |
| `FNB_WORKER_OWNER_USER_ID` | empty | Hardware owner account |
| `FNB_WORKER_DELEGATED_USER_IDS` | empty | Accounts allowed to delegate work |
| `FNB_WORKER_DEVICE_TYPE` | `GOOS-GOARCH` | Host category shown in telemetry |
| `FNB_WORKER_QUEUES` | `ai,asset,default` | Consumed queues |
| `FNB_WORKER_TASK_TYPES` | engine-derived | Explicit capability allowlist |
| `FNB_WORKER_MODEL_SLOTS` | `fast` (plus `heavy` for cloud) | Advertised model slots |
| `FNB_WORKER_RUN_POLICY` | `always_on` | `always_on`, `idle_yield`, or `follow_session` |
| `FNB_WORKER_PRIVACY_ZONE` | `private` | Privacy zone label |
| `FNB_WORKER_ALLOWS_SENSITIVE` | `true` | Whether sensitive jobs may land here |
| `FNB_WORKER_POLL_SECONDS` | `3` | Poll interval |
| `FNB_WORKER_HEARTBEAT_SECONDS` | `30` | Heartbeat interval |
| `FNB_WORKER_LEASE_TTL_SECONDS` | `120` | Claimed lease duration |
| `FNB_WORKER_CLAIM_LIMIT` | `4` | Jobs per claim |
| `FNB_WORKER_COMPUTE_ORIGIN` | auto-classified | Honest origin override (cannot downgrade cloud to local) |
| `FNB_OLLAMA_URL` / `FNB_OLLAMA_MODEL` | — / `qwen2.5:7b` | Local LLM |
| `FNB_EMBED_MODEL` | `nomic-embed-text` | Local embedding model |
| `FNB_ASR_PROVIDER` | derived from URL | `qwen3-asr`, `sensevoice`, `whisper-cpp`, or `openai-compat` |
| `FNB_ASR_URL` / `FNB_ASR_MODEL` / `FNB_ASR_API_KEY` | — | ASR endpoint, model, optional bearer key |
| `FNB_WHISPER_URL` | — | Legacy whisper.cpp alias; `FNB_ASR_URL` wins when both are set |
| `FNB_WORKER_LOCAL_AUDIO_ROOT` | empty | Only for legacy `audio_path` jobs; sandbox root for local files |

---

## 5. Desktop Launcher Probing and SHA-256 Reuse

The Desktop Launcher manages three model slots: `llm`, `embed`, and `asr`. A slot switch is probe-first, not hope-first.

### Running-Service Probe

- **LLM / embedding**: query Ollama `/api/tags`; if the model is listed, the endpoint is usable. If it is not listed, run a very short `/api/generate` inference as a fallback probe.
- **ASR**: synthesize one second of WAV and send a real transcription request. An endpoint that answers HTTP 200 with an empty transcript is reported as reachable but unproductive; at job time, the worker still rejects an empty transcript as an error.
- **Local artifact**: verify the file exists and is a regular file, and verify its SHA-256 when the slot has a recorded hash.
- `SkipProbe` exists only for deliberately offline configuration; it is not a way to bypass a failing endpoint during normal switching.

### SHA-256 Reuse Boundary

Model reuse is intentionally narrow and deterministic:

1. The launcher computes the destination from the manifest layout: `<models-root>/<slot>/<name>-<version>/<name>` when a version is present, or `<models-root>/<slot>/<name>/<name>` otherwise.
2. Before any network request, it performs `stat` and SHA-256 hashing **only on that exact destination file**.
3. If the hash matches the signed manifest, download is skipped. If it differs, the file is re-downloaded; a partial `.part` file is kept for range resume, and a hash mismatch deletes the `.part` before trying the next mirror.
4. After download, the artifact hash must match the signed manifest before the slot is switched.

There is **no full-disk scan**. The launcher will not discover a model you moved to another folder, a shared cache, or an external drive. If you manage models manually, either keep the manifest layout under `models_root`, or use endpoint mode (`endpoint_url` + `model_id`) instead of artifact mode.

---

## 6. Account Compute Policies

Routing is gated by both sides: the account decides which workers may receive its private content, and the worker decides which accounts it accepts. The default account policy is `trusted_delegated`.

| Mode | Routes To | Never Routes To | Typical Use |
| :--- | :--- | :--- | :--- |
| `trusted_delegated` | Workers owned by the account, plus workers whose owner listed the account in `delegated_user_ids` | Unrelated workers; cloud workers unless explicitly selected | Household or trusted-friends compute sharing |
| `own_only` | Only workers owned by the account; an optional `preferred_worker_id` narrows to one | Delegated workers and all other owners' workers | Strict personal-device-only inference |
| `rules_only` | Deterministic node-side rules only | Every remote worker, including the account's own | Maximum privacy; accept reduced AI quality |
| `cloud_opt_in` | Explicitly permitted cloud API workers, still subject to outbound blocklist checks | Anything blocked by never-leave-local rules | Deliberate, per-account cloud acceleration |

The worker-side gate is equally important: a registration with an owner accepts that owner plus explicitly delegated accounts. A legacy registration with neither an owner nor a delegation list keeps the pre-v35 shared behavior, which is why new deployments should always set `FNB_WORKER_OWNER_USER_ID` and delegation explicitly.

Capability matching then filters by queue, task type, requested `model_slot`, liveness, `allows_remote`, and yielding/draining state. Ties are resolved by compute-origin priority (`local_offline` > `lan_trusted` > `cloud_api`), then by current load, with `preferred_worker_id` taking precedence when set.

Common routing-event reasons include `user_policy_rules_only`, `remote_policy_disallowed`, `remote_worker_capability_matched`, and `automated_result_verification_failed`. They are the fastest way to explain why a job did or did not move.

---

## 7. Verification, Backoff, and Terminal Failure

Result submission is not self-certifying. The node:

1. Recomputes the canonical result hash and compares it with the submitted `result_hash`.
2. Validates the task's result schema (for `audio.transcribe`, a non-empty `transcript` string is mandatory).
3. Validates output references and policy limits such as maximum credit cost.
4. Optionally verifies an Ed25519 worker attestation over the job ID, lease ID, lease epoch, result hash, and execution log hash.

Based on the task's verification mode, the result becomes `verified`, `awaiting_verification`, or `rejected`. A rejected result is never written into memory or chat metadata. Instead, the job returns to `deferred` with a bounded exponential backoff:

```
delay = min(30s × 2^(attempt − 1), 10 minutes)
```

With the default `max_attempts = 3`, a persistently bad worker cannot loop forever: after the final rejection the job becomes `failed`. For transcription, that terminal state also writes `metadata.transcription.status = "failed"` with the error, worker ID, job ID, and result ID, which enables the App's one-tap retry. A successful verified transcription writes the transcript and `status = "completed"` in the same transaction.

Operational checks:

```bash
# Node is healthy
curl -fsS http://127.0.0.1:8090/healthz

# At least one online worker advertises transcription
curl -fsS -H "Authorization: Bearer $FNB_ADMIN_API_KEY" \
  "http://127.0.0.1:8090/v1/workers?status=online&queue=ai&task_type=audio.transcribe"
```

Here `$FNB_ADMIN_API_KEY` is a shell variable holding one of the admin keys configured in `FNB_API_KEYS`; it is a placeholder, not a literal secret. When a worker is online but jobs still fail, inspect its registration metadata first (`ffmpeg_ready`, `asr_ready`, `asr_provider`, `compute_origin`), then the worker log for `ffmpeg` or ASR HTTP errors, then the job's routing events and verification report. The full symptom-to-cause tree lives in [05 · Diagnostics](./05-diagnostics.en.md).
