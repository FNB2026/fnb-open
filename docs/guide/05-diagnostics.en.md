# 05 · Diagnostics & Common Issues

> **English** | [中文](./05-diagnostics.zh-CN.md)
> **Audience:** Self-hosters, desktop-node operators, developers

Most FNB failures are **state visibility problems**, not mystery bugs. The node already records whether a worker is alive, which policy blocked a job, when a lease expires, and why a result was rejected. This guide follows the same order the node uses: health, worker liveness, policy, lease, media decoding, inference, then result verification.

---

## 1. Fast Triage

| Symptom | First Check | Typical Cause |
| :--- | :--- | :--- |
| Node unreachable | `curl -fsS http://127.0.0.1:8090/healthz` | Container stopped, port not published, reverse proxy or tunnel down |
| Voice memory stuck on “Transcribing…” | Online worker with `audio.transcribe` and `ffmpeg_ready: true` | No capable worker, policy block, expired lease, or long backoff |
| Voice memory shows “Failed” | `metadata.transcription.error` and job routing events | `ffmpeg` decode error, ASR endpoint error, empty transcript, or verification rejection |
| Worker appears online but gets no jobs | Registration TTL and account policy | Heartbeat stale, wrong queue/task type, `rules_only`, or delegation mismatch |
| Simulation sandbox unreachable on `8099` | `colima status` / `docker info` | Container runtime stopped or stale port forwarding |
| Local PostgreSQL or Compose fails to start | `lsof -nP -iTCP:5432 -sTCP:LISTEN` | Another PostgreSQL instance already owns port `5432` |

---

## 2. Voice Memory Stuck or Failed

### 2.1 Diagnostic Tree

```mermaid
flowchart TD
  A["Voice memory pending or failed"] --> B{"Node /healthz returns 200?"}
  B -- No --> B1["Fix node process, port mapping, or ingress first"]
  B -- Yes --> C{"Online worker advertises audio.transcribe?"}
  C -- No --> C1["Start a worker with ASR + ffmpeg; check heartbeat TTL"]
  C -- Yes --> D{"Account policy permits this worker?"}
  D -- No --> D1["rules_only blocks all remote work; own_only rejects delegated workers; check preferred worker"]
  D -- Yes --> E{"Job is processing with a live lease?"}
  E -- Yes --> E1["Wait; a second retry returns already_in_progress"]
  E -- No --> F{"Worker log shows ffmpeg or ASR errors?"}
  F -- Yes --> F1["Install ffmpeg, verify audio format, or fix ASR endpoint/model/key"]
  F -- No --> G{"Result rejected by hash or schema verification?"}
  G -- Yes --> G1["Fix worker result contract; wait out exponential backoff or let max attempts fail"]
  G -- No --> H["Collect job ID, worker ID, routing events, and worker logs"]
```

### 2.2 Step 1: Is the Node Healthy?

```bash
curl -fsS http://127.0.0.1:8090/healthz
# Expected: {"service":"my-home-node","status":"ok", ...}
```

If this fails, transcription is not the problem yet. Check `docker compose ps`, the `api` container log, and the host port mapping (`8080` inside the container, commonly `8090` on the host). For public access, test the same path through the public hostname; a `502` or `504` points at the reverse proxy or tunnel, while a TLS error points at certificate or DNS configuration.

### 2.3 Step 2: Is a Capable Worker Online?

```bash
curl -fsS -H "Authorization: Bearer $FNB_ADMIN_API_KEY" \
  "http://127.0.0.1:8090/v1/workers?status=online&queue=ai&task_type=audio.transcribe"
```

An empty list means no worker currently satisfies all three filters. Inspect the full worker list and its metadata:

- `task_types` must contain `audio.transcribe`.
- `metadata.ffmpeg_ready` must be `true`; if it is `false`, the worker stripped the capability at startup.
- `metadata.asr_ready` must be `true`, and `metadata.asr_provider` should match the engine you intended to run.
- `last_heartbeat_at` plus `heartbeat_ttl_seconds` must still be in the future.

A worker that is running but not advertising transcription is usually missing `ffmpeg`, missing `FNB_ASR_URL`, or both. Fix the dependency and restart the worker; capability advertisement is decided at startup.

### 2.4 Step 3: Is Policy Blocking the Job?

Check the account's compute policy before touching the worker:

- `rules_only`: the node intentionally never sends content to a remote worker. The job stays `deferred` with a routing reason such as `user_policy_rules_only`. Switch the account to `trusted_delegated` or `own_only` only if that matches your privacy intent.
- `own_only`: the worker's `owner_user_id` must equal the account. A delegated worker is rejected even if its owner authorized you.
- `trusted_delegated`: the worker owner must equal the account, or the account must appear in `delegated_user_ids`.
- `preferred_worker_id`: if set, it narrows routing to that worker. A healthy but non-preferred worker will not receive the job.

Also confirm that the task spec allows remote execution and that the worker is not `draining` or temporarily `yielding` for foreground work.

### 2.5 Step 4: Is the Job Waiting on a Lease or Backoff?

Use the job API to distinguish “not started” from “already being worked on”:

```bash
curl -fsS -H "Authorization: Bearer $FNB_ADMIN_API_KEY" \
  "http://127.0.0.1:8090/v1/jobs?job_type=audio.transcribe&aggregate_id=$MEMORY_ID"
```

- `processing` with a future `lease_expires_at`: a worker is actively transcribing. Do not enqueue a duplicate.
- `processing` with an expired lease: the next claim can reclaim the job with a new lease epoch.
- `deferred` with a future `available_at`: the job is in exponential backoff after a rejected result. Wait for the scheduled time instead of forcing retries.
- `awaiting_verification`: automated checks passed, but the task's verification mode requires the owner or a trusted node to confirm.
- `failed`: terminal. The memory metadata should also carry `transcription.status = "failed"` and an error string.

### 2.6 Step 5: Is the Worker Failing on Media or ASR?

Read the worker log around the job ID. The most common messages map to concrete causes:

| Worker Log / Error | Meaning | Fix |
| :--- | :--- | :--- |
| `ffmpeg binary not found in PATH` | Capability was stripped at startup | Install `ffmpeg`, restart the worker, confirm `ffmpeg_ready: true` |
| `ffmpeg could not decode transcription audio` | Corrupt audio, unsupported codec, or no audio stream | Verify the file plays; re-record or transcode to a supported format |
| `unable to stage bounded transcription audio` | Empty stream or compressed input above the 10 MiB staging limit | Check the upload; shorten or re-encode very long recordings |
| `decoded audio exceeds limits` | Decoded WAV above the 32 MiB safety cap | Split long recordings or use a more compact source |
| `asr <provider> 4xx` | Endpoint rejected the request, model name, or key | Test the ASR endpoint from the worker host; check `FNB_ASR_MODEL` and `FNB_ASR_API_KEY` |
| `asr <provider> 5xx` / timeout | ASR server crashed, overloaded, or exceeded the 60-second request timeout | Check provider logs, reduce concurrency, or use a faster engine |
| `returned an empty transcript` | Endpoint answered but produced no text after sanitization | Check audio level, language, and model; an empty result is never accepted as success |

Run the endpoint test **from the worker host**, not from your laptop. A service reachable on `127.0.0.1` from one machine is not necessarily reachable from another. Confirm the ASR URL includes the correct path; OpenAI-compatible engines accept either a root URL or a full `/v1/audio/transcriptions` URL, while whisper.cpp expects the native `/inference` path.

### 2.7 Step 6: Was the Result Rejected?

Every result submission stores a verification report. A rejection means the node did not trust the result, not that the job was lost:

- `hash_status: failed`: the submitted canonical hash did not match the recomputed hash. The worker must hash exactly the result object and output references it submitted.
- `schema_status: failed`: a required field is missing or has the wrong type. For `audio.transcribe`, `transcript` must be a non-empty string.
- `output_ref_status: failed`: an output reference is invalid or inaccessible.
- `policy_errors`: a limit such as maximum credit cost was exceeded.
- `attestation_status: failed`: the optional Ed25519 signature over the job and result payload did not verify.

Rejected results trigger bounded exponential backoff:

```
delay = min(30s × 2^(attempt − 1), 10 minutes)
```

With the default `max_attempts = 3`, the job becomes `failed` after the final rejection. Fix the worker contract before the retry budget is exhausted; otherwise a fresh retry starts a new job with a new budget.

### 2.8 Recovery and Retry

Fix the root cause first, then use the App's **Retry** action or:

```bash
curl -fsS -X POST -H "Authorization: Bearer $FNB_ACCESS_TOKEN" \
  "http://127.0.0.1:8090/v1/app/memories/$MEMORY_ID/transcription/retry"
```

The response explains what happened:

- `retried: false`, `reason: "already_completed"`: the memory already has text; nothing to retry.
- `retried: false`, `reason: "already_in_progress"`: a deferred, pending, processing, or awaiting-verification job already exists. The node also attempts to route it again; do not create duplicates.
- A fresh job: the old terminal job is left untouched for audit, a new `audio.transcribe` job is created, and the memory's `transcription.status` returns to `pending`.

Do not delete a job or hand-edit memory metadata to force a retry. That removes the audit trail and can leave the memory and job in contradictory states. Legacy rows whose latest job is already `failed` are reconciled to `failed` on read, so they become retryable without manual repair.

---

## 3. Historical “Online” Rows in `worker_registrations`

### 3.1 Why the Row Still Says Online

`worker_registrations.online_status` is a **stored hint**, not the routing verdict. When a worker process exits, nothing writes `offline` on its behalf. The row keeps the last reported value, often `online`, while `last_heartbeat_at` stops advancing.

The API and router do not trust that column. They compute:

```
effective_status = online  if online_status == "online"
                            and now <= last_heartbeat_at + heartbeat_ttl_seconds
                   offline otherwise
```

`GET /v1/workers` returns the computed status, and routing skips any worker whose effective status is not `online`. A stale row therefore cannot receive jobs. It is cosmetic inventory, not a zombie scheduler.

### 3.2 Safe Cleanup Preconditions

Cleanup is optional. If you want to prune inventory, satisfy **all** of these first:

1. **The worker is retired or stopped**, and its effective status has been offline for at least one full TTL.
2. **No active lease exists** for that worker: no `processing` job with `locked_by = worker_id` and `lease_expires_at > now()`.
3. **No job is awaiting this worker's result**: check `deferred`, `pending`, `processing`, and `awaiting_verification` jobs associated with the worker or its task specs.
4. **You have a database snapshot** and are inside a maintenance window.
5. **You accept that deletion is not an HTTP operation**. Public APIs expose list, register, heartbeat, and status changes, but no delete endpoint; pruning is direct database maintenance.

Prefer the safe status path first: mark the worker `draining` (stop assigning new work), wait for leases to finish, then mark it `offline`. Deletion is only for inventory hygiene. With a full admin API key, include the operator's `actor_id` in the body; an actor-scoped session supplies it automatically.

```bash
curl -fsS -X POST -H "Authorization: Bearer $FNB_ADMIN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"actor_id":"actor_example","status":"draining","reason":"retiring compute host"}' \
  "http://127.0.0.1:8090/v1/workers/compute-worker-1/status"
```

Read-only checks on a PostgreSQL node:

```sql
-- Effective liveness and TTL deadline
SELECT worker_id, online_status, last_heartbeat_at, heartbeat_ttl_seconds,
       last_heartbeat_at + make_interval(secs => heartbeat_ttl_seconds) AS effective_until
FROM worker_registrations
WHERE worker_id = 'compute-worker-1';

-- Any live lease still owned by this worker
SELECT id, status, lease_expires_at
FROM jobs
WHERE locked_by = 'compute-worker-1'
  AND status = 'processing'
  AND lease_expires_at > now();
```

If the checks above are clean, a guarded delete can be used:

```sql
DELETE FROM worker_registrations w
WHERE w.worker_id = 'compute-worker-1'
  AND w.last_heartbeat_at + make_interval(secs => w.heartbeat_ttl_seconds) < now()
  AND NOT EXISTS (
    SELECT 1 FROM jobs j
    WHERE j.locked_by = w.worker_id
      AND j.status = 'processing'
      AND j.lease_expires_at > now()
  );
```

The `NOT EXISTS` clause makes the delete fail safe if a lease appears between your check and the statement. Desktop and Pocket Node deployments use SQLite; do not paste PostgreSQL syntax there. When in doubt, leave the row in place — it is harmless.

---

## 4. Local Container Runtime and Port Conflicts

### 4.1 Colima / Docker Is Not Running

The simulation sandbox (`fnb-sim-*`) and local development MinIO only exist while the container runtime is running. On macOS, lightweight runtimes such as **Colima** start a Linux VM on demand and do not auto-start after a reboot.

```bash
colima status
docker context ls
docker info
```

If Colima is stopped, start it and retry. If the runtime is healthy but `127.0.0.1:8099` is still unreachable, inspect the published ports:

```bash
docker ps --format '{{.Names}}\t{{.Status}}\t{{.Ports}}' | grep fnb-sim
node tools/sim-studio/cli.mjs status
```

Also close any stale SSH tunnel or port-forward helper that was pointing at `8099`; a dead forwarder can occupy the local port while the container is healthy.

### 4.2 Port `5432` Is Already in Use

`5432` is the default PostgreSQL port, and it is common to have two legitimate owners on one development machine: a native PostgreSQL service and a Docker-published database. Only one process can listen on the host port.

```bash
# Who owns the host port?
lsof -nP -iTCP:5432 -sTCP:LISTEN

# Docker-published ports
docker ps --format '{{.Names}}\t{{.Ports}}'

# macOS background services, if PostgreSQL was installed natively
brew services list | grep postgres
```

Choose one:

- Stop the unused native service (`brew services stop postgresql@16`) before starting the Compose database.
- Or keep the native service and change the Compose host mapping to a free port (for example `55432:5432`), then point local tools at the new host port.
- Never point two PostgreSQL engines at the same data directory, and never expose `5432` to the public internet.

A Compose “port is already allocated” error almost always means another listener owned the host port before the container started. Fix the host mapping or stop the other listener; restarting the container repeatedly will not help.

### 4.3 Local Port Reference

| Port | Owner | Purpose |
| :--- | :--- | :--- |
| `8080` | Local Go API | Direct backend development |
| `8090` | Docker `api` | Common host mapping for the container's `8080` |
| `5432` | PostgreSQL | Local dev database or Compose database; never public |
| `8081` | Expo Metro | Mobile Dev Client bundling |
| `8099` | `fnb-sim-api` | Isolated simulation API |
| `5439` | `fnb-sim-postgres` | Isolated simulation database |
| `9000` / `9001` | MinIO | S3 API and console |
| `9009` / `9010` | Simulation MinIO | Isolated simulation object storage |
| `11434` | Ollama | Local LLM and embedding endpoint |
| `8178` | Local ASR | Local speech-to-text endpoint |

---

## 5. Health and Heartbeat Quick Reference

| Check | Request | Healthy Signal | If It Fails |
| :--- | :--- | :--- | :--- |
| Local node health | `GET http://127.0.0.1:8090/healthz` | HTTP 200 with `"status":"ok"` | Check `api` container, process, and host port mapping |
| Public node health | `GET https://node.example.com/healthz` | HTTP 200 through TLS | Check DNS, certificate, reverse proxy, or tunnel |
| Worker inventory | `GET /v1/workers?status=online` | Expected worker appears with fresh heartbeat | Check worker process, secret, node URL, and heartbeat interval |
| Transcription capability | `GET /v1/workers?status=online&queue=ai&task_type=audio.transcribe` | At least one worker | Install `ffmpeg`, configure ASR, restart worker |
| Worker heartbeat | `POST /v1/workers/{id}/heartbeat` | HTTP 200; `last_heartbeat_at` advances | Check Worker key, worker ID, and network path |
| Effective liveness | `last_heartbeat_at + heartbeat_ttl_seconds` | Deadline is in the future | Restart worker or investigate clock skew |
| Job state | `GET /v1/jobs?job_type=audio.transcribe` | `processing`, `deferred`, `awaiting_verification`, `succeeded`, or `failed` | Inspect `last_error`, `available_at`, and `attempt_count` |
| Lease renewal | `POST /v1/jobs/{id}/lease/renew` | HTTP 200 | `409 stale_job_lease` means the lease expired or was stolen |
| Routing history | `GET /v1/jobs/routing-events?job_id={id}` | Assignment or explicit unmatched reason | Fix policy, capability, or liveness |
| Retry | `POST /v1/app/memories/{id}/transcription/retry` | New job or an explicit `already_in_progress` reason | Fix the worker first; do not duplicate jobs manually |

Notes:

- `/healthz` is intentionally unauthenticated so monitors and reverse proxies can probe it. It reports process liveness, not database readiness or worker availability. It also exposes basic node metadata; if that matters on a public host, restrict the path at the proxy.
- Admin API calls use `Authorization: Bearer <admin key>`; `$FNB_ADMIN_API_KEY` below is a shell placeholder for one of the keys in `FNB_API_KEYS`, not a literal secret. Worker calls use `Authorization: Worker <worker secret>`. Mixing the two produces authentication failures that look like routing failures.
- Heartbeat timestamps are UTC. A large clock skew between the node and a worker can make a healthy worker look expired.
- A `409 stale_job_lease` is expected after a lease expires; the job is reclaimable. It is not evidence of data loss.

---

## 6. What to Collect Before Escalating

A useful report contains:

1. Node version and deployment form (Docker, desktop, or Pocket Node).
2. Local and public `/healthz` results, with the timestamp.
3. The affected job ID, worker ID, and memory ID (use placeholders in public tickets).
4. The job's status, `attempt_count`, `max_attempts`, `last_error`, and `available_at`.
5. Routing events for the job and the worker's registration metadata.
6. The verification report for the latest result.
7. A short worker log excerpt around the job.

Redact `FNB_WORKER_SECRET`, API keys, access tokens, personal filesystem paths, and raw audio before sharing. A diagnosis should never require copying production secrets into a chat or an issue tracker.
