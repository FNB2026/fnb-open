# 05 · 常见问题与诊断指南

> [English](./05-diagnostics.en.md) | **中文**
> **读者**：自托管用户、桌面节点运维者、开发者

FNB 的大多数「故障」其实是**状态可见性问题**，而不是玄学 Bug。主节点已经记录了 Worker 是否存活、任务被哪条策略拦下、租约何时过期、结果为何被拒收。本指南按主节点自身的判定顺序排查：健康检查 → Worker 在线状态 → 账号策略 → 租约 → 媒体解码 → 推理引擎 → 结果校验。

---

## 1. 快速分诊

| 现象 | 先查什么 | 常见原因 |
| :--- | :--- | :--- |
| 节点不可达 | `curl -fsS http://127.0.0.1:8090/healthz` | 容器停止、端口未映射、反向代理或隧道中断 |
| 语音记忆一直显示「正在转写…」 | 是否有在线 Worker 宣告 `audio.transcribe` 且 `ffmpeg_ready: true` | 无可用 Worker、策略拦截、租约过期，或正处于退避等待 |
| 语音记忆显示「失败」 | `metadata.transcription.error` 与任务 routing events | `ffmpeg` 解码失败、ASR 端点报错、空转写，或结果校验拒收 |
| Worker 看似在线却领不到任务 | 注册 TTL 与账号算力策略 | 心跳过期、队列/任务类型不匹配、`rules_only`，或委派关系不符 |
| 仿真沙箱 `8099` 不可达 | `colima status` / `docker info` | 容器运行时未启动，或端口转发脚本已失效 |
| 本机 PostgreSQL 或 Compose 启动失败 | `lsof -nP -iTCP:5432 -sTCP:LISTEN` | 另一个 PostgreSQL 实例已占用 `5432` |

---

## 2. 语音记忆卡住或转写失败

### 2.1 排查树

```mermaid
flowchart TD
  A["语音记忆 pending 或 failed"] --> B{"节点 /healthz 返回 200？"}
  B -- 否 --> B1["先修节点进程、端口映射或公网入口"]
  B -- 是 --> C{"有在线 Worker 宣告 audio.transcribe？"}
  C -- 否 --> C1["启动具备 ASR 与 ffmpeg 的 Worker；检查心跳 TTL"]
  C -- 是 --> D{"账号策略允许该 Worker 吗？"}
  D -- 否 --> D1["rules_only 拦截全部远程任务；own_only 拒绝委派 Worker；检查 preferred worker"]
  D -- 是 --> E{"任务处于 processing 且租约有效？"}
  E -- 是 --> E1["等待即可；再次重试只会返回 already_in_progress"]
  E -- 否 --> F{"Worker 日志有 ffmpeg 或 ASR 报错吗？"}
  F -- 是 --> F1["安装 ffmpeg、核对音频格式，或修复 ASR 端点/模型/密钥"]
  F -- 否 --> G{"结果因哈希或 Schema 校验被拒收？"}
  G -- 是 --> G1["修复 Worker 结果契约；等待指数退避或让重试次数耗尽"]
  G -- 否 --> H["收集任务 ID、Worker ID、routing events 与 Worker 日志"]
```

### 2.2 第一步：主节点是否健康

```bash
curl -fsS http://127.0.0.1:8090/healthz
# 预期：{"service":"my-home-node","status":"ok", ...}
```

如果这一步就失败，先不要查转写。检查 `docker compose ps`、`api` 容器日志与宿主机端口映射（容器内 `8080`，宿主机常映射为 `8090`）。公网访问时，用同一路径再测公网域名：`502` / `504` 指向反向代理或隧道，TLS 报错则指向证书或 DNS 配置。

### 2.3 第二步：是否有具备能力的 Worker 在线

```bash
curl -fsS -H "Authorization: Bearer $FNB_ADMIN_API_KEY" \
  "http://127.0.0.1:8090/v1/workers?status=online&queue=ai&task_type=audio.transcribe"
```

返回空列表，说明当前没有任何 Worker 同时满足三个筛选条件。查看完整 Worker 列表与元数据：

- `task_types` 必须包含 `audio.transcribe`。
- `metadata.ffmpeg_ready` 必须为 `true`；若为 `false`，说明 Worker 启动时已剔除该能力。
- `metadata.asr_ready` 必须为 `true`，且 `metadata.asr_provider` 与你打算使用的引擎一致。
- `last_heartbeat_at` 加上 `heartbeat_ttl_seconds` 必须仍在未来。

进程还在跑却不宣告转写能力，通常是缺少 `ffmpeg`、缺少 `FNB_ASR_URL`，或两者都缺。补齐依赖后重启 Worker；能力宣告只发生在启动阶段。

### 2.4 第三步：是否被账号策略拦截

先查账号算力策略，再怀疑 Worker：

- `rules_only`：主节点有意不把内容发给任何远程 Worker。任务会停留在 `deferred`，routing event 常见 `user_policy_rules_only`。只有确实符合你的隐私意图时，才改为 `trusted_delegated` 或 `own_only`。
- `own_only`：Worker 的 `owner_user_id` 必须等于账号。即使硬件主人授权了你，被委派 Worker 仍会被拒绝。
- `trusted_delegated`：Worker 归属账号必须等于当前账号，或当前账号出现在 `delegated_user_ids` 中。
- `preferred_worker_id`：一旦设置，路由只会考虑该 Worker。其他 Worker 再健康也领不到这条任务。

同时确认任务 spec 允许远程执行，且 Worker 不处于 `draining`，也没有因前台交互而临时 `yielding`。

### 2.5 第四步：任务在等租约还是等退避

用任务接口区分「还没开始」与「已经在处理」：

```bash
curl -fsS -H "Authorization: Bearer $FNB_ADMIN_API_KEY" \
  "http://127.0.0.1:8090/v1/jobs?job_type=audio.transcribe&aggregate_id=$MEMORY_ID"
```

- `processing` 且 `lease_expires_at` 在未来：Worker 正在转写，不要重复入队。
- `processing` 但租约已过期：下一次领取会用新的 lease epoch 重新接管。
- `deferred` 且 `available_at` 在未来：结果被拒收后正在指数退避。等到计划时间即可，不要反复强制重试。
- `awaiting_verification`：自动校验已通过，但任务的校验模式要求主人或可信节点确认。
- `failed`：终态。记忆元数据里应同时存在 `transcription.status = "failed"` 与错误原因。

### 2.6 第五步：Worker 卡在媒体还是 ASR

围绕任务 ID 查看 Worker 日志。常见报错与病因对应如下：

| Worker 日志 / 错误 | 含义 | 处理 |
| :--- | :--- | :--- |
| `ffmpeg binary not found in PATH` | 启动时已剔除转写能力 | 安装 `ffmpeg`，重启 Worker，确认 `ffmpeg_ready: true` |
| `ffmpeg could not decode transcription audio` | 音频损坏、编码不支持，或没有音轨 | 先确认文件能正常播放；重新录制或转码为支持的格式 |
| `unable to stage bounded transcription audio` | 音频流为空，或压缩输入超过 10 MiB 暂存上限 | 检查上传内容；过长录音请拆分或重新编码 |
| `decoded audio exceeds limits` | 解码后 WAV 超过 32 MiB 安全上限 | 拆分长录音，或改用更紧凑的源文件 |
| `asr <provider> 4xx` | 端点拒绝了请求、模型名或密钥 | 在 Worker 主机上直连测试 ASR；核对 `FNB_ASR_MODEL` 与 `FNB_ASR_API_KEY` |
| `asr <provider> 5xx` / 超时 | ASR 服务崩溃、过载，或超过 60 秒请求超时 | 查看引擎日志，降低并发，或换更快的引擎 |
| `returned an empty transcript` | 端点有响应，但清洗后没有文本 | 检查音量、语种与模型；空结果绝不会被当作成功 |

请在 **Worker 主机**上测试端点，而不是在你的笔记本上。某台机器能访问 `127.0.0.1` 上的服务，不代表另一台机器也能。确认 ASR 地址路径正确：OpenAI 兼容引擎既接受根地址，也接受完整的 `/v1/audio/transcriptions`；whisper.cpp 则使用原生 `/inference`。

### 2.7 第六步：结果是否被校验拒收

每次结果回传都会生成校验报告。被拒收不代表任务丢了，而是主节点不信任这次结果：

- `hash_status: failed`：提交的规范哈希与重新计算的不一致。Worker 必须对实际提交的结果对象与输出引用计算哈希。
- `schema_status: failed`：缺少必填字段或类型错误。`audio.transcribe` 的 `transcript` 必须是非空字符串。
- `output_ref_status: failed`：输出引用无效或不可访问。
- `policy_errors`：超过最大算力积分成本等策略上限。
- `attestation_status: failed`：可选的 Ed25519 证明签名未通过校验。

被拒收后进入有界指数退避：

```
delay = min(30s × 2^(attempt − 1), 10 分钟)
```

默认 `max_attempts = 3`，最后一次拒收后任务进入 `failed`。请在重试预算耗尽前修复 Worker 契约；重新点击「重试」会创建新任务，并获得新的重试预算。

### 2.8 恢复与重试

先修复根因，再使用 App 内的「重试」或：

```bash
curl -fsS -X POST -H "Authorization: Bearer $FNB_ACCESS_TOKEN" \
  "http://127.0.0.1:8090/v1/app/memories/$MEMORY_ID/transcription/retry"
```

返回结果会说明实际发生了什么：

- `retried: false`、`reason: "already_completed"`：记忆已有正文，无需重试。
- `retried: false`、`reason: "already_in_progress"`：已存在 `deferred`、`pending`、`processing` 或 `awaiting_verification` 任务；节点同时会尝试再次路由，不要手工创建重复任务。
- 创建了新任务：旧终态任务原样保留用于审计，新 `audio.transcribe` 任务入队，记忆的 `transcription.status` 回到 `pending`。

不要通过删除任务或手改记忆元数据来「强制重试」。这会破坏审计链，还可能让记忆与任务状态互相矛盾。历史上「任务已失败、记忆仍 pending」的记录会在读取时自动对齐为 `failed`，无需手工修数据即可重试。

---

## 3. `worker_registrations` 里的历史「在线」行

### 3.1 为什么这一行还写着 online

`worker_registrations.online_status` 只是**存储的历史提示**，不是路由判决。Worker 进程退出时，没有任何一方代它写入 `offline`；该行会保留最后一次上报值（通常是 `online`），但 `last_heartbeat_at` 不再前进。

API 与路由器都不信任这一列，而是实时计算：

```
effective_status = online  若 online_status == "online"
                           且 now <= last_heartbeat_at + heartbeat_ttl_seconds
                   offline 其他情况
```

`GET /v1/workers` 返回的是计算后的状态，路由也会跳过一切非 `online` 的 Worker。因此，陈旧行领不到任务，它只是库存展示，不是「僵尸调度器」。

### 3.2 安全清理的前置检查

清理是可选项。真要清理库存，请先同时满足：

1. **Worker 已退役或停止运行**，且其有效状态已离线至少一个完整 TTL。
2. **没有有效租约**：不存在 `locked_by = worker_id`、`status = processing` 且 `lease_expires_at > now()` 的任务。
3. **没有任务在等这个 Worker 的结果**：检查与该 Worker 或其 task spec 关联的 `deferred`、`pending`、`processing`、`awaiting_verification` 任务。
4. **已做数据库快照**，并处于维护窗口内。
5. **接受删除不是 HTTP 操作**：公开 API 提供列表、注册、心跳与状态变更，但不提供删除端点；清理属于直接数据库维护。

优先走安全的状态路径：先标记 `draining`（停止派新任务），等租约结束，再标记 `offline`。删除只用于库存卫生。使用全权限 Admin API Key 时，请在请求体中带上操作者的 `actor_id`；Actor 级会话会自动填充。

```bash
curl -fsS -X POST -H "Authorization: Bearer $FNB_ADMIN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"actor_id":"actor_example","status":"draining","reason":"retiring compute host"}' \
  "http://127.0.0.1:8090/v1/workers/compute-worker-1/status"
```

PostgreSQL 节点上的只读检查：

```sql
-- 有效期与 TTL 截止时间
SELECT worker_id, online_status, last_heartbeat_at, heartbeat_ttl_seconds,
       last_heartbeat_at + make_interval(secs => heartbeat_ttl_seconds) AS effective_until
FROM worker_registrations
WHERE worker_id = 'compute-worker-1';

-- 该 Worker 是否仍持有有效租约
SELECT id, status, lease_expires_at
FROM jobs
WHERE locked_by = 'compute-worker-1'
  AND status = 'processing'
  AND lease_expires_at > now();
```

上述检查都干净后，可使用带保护的删除：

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

`NOT EXISTS` 子句让删除在「检查后突然出现租约」时自动失败。桌面端与 Pocket Node 使用 SQLite，不要把这段 PostgreSQL 语法照搬过去。拿不准时，保留该行即可——它本身无害。

---

## 4. 本机容器运行时与端口冲突

### 4.1 Colima / Docker 没有运行

仿真沙箱（`fnb-sim-*`）与本机开发 MinIO 只在容器运行时活跃时存在。在 macOS 上，**Colima** 这类轻量运行时按需启动 Linux 虚拟机，**重启电脑后不会自启**。

```bash
colima status
docker context ls
docker info
```

Colima 停止时，启动后重试。运行时健康但 `127.0.0.1:8099` 仍不可达，检查端口发布：

```bash
docker ps --format '{{.Names}}\t{{.Status}}\t{{.Ports}}' | grep fnb-sim
node tools/sim-studio/cli.mjs status
```

同时关闭任何指向 `8099` 的陈旧 SSH 隧道或端口转发脚本；失效的转发器可能占着本地端口，而容器本身是健康的。

### 4.2 `5432` 端口已被占用

`5432` 是 PostgreSQL 默认端口，一台开发机上同时存在两个合法占用者很常见：本机原生 PostgreSQL 服务与 Docker 发布的数据库。宿主机端口只能有一个监听者。

```bash
# 谁占用了宿主机端口
lsof -nP -iTCP:5432 -sTCP:LISTEN

# Docker 发布的端口
docker ps --format '{{.Names}}\t{{.Ports}}'

# 若通过原生方式安装 PostgreSQL，查看 macOS 后台服务
brew services list | grep postgres
```

二选一：

- 启动 Compose 数据库前，停掉不用的原生服务（`brew services stop postgresql@16`）。
- 或保留原生服务，把 Compose 的宿主端口改为空闲端口（例如 `55432:5432`），再让本机工具连接新端口。
- 绝不要让两个 PostgreSQL 引擎指向同一数据目录，也绝不把 `5432` 暴露到公网。

Compose 报「port is already allocated」，几乎总是因为容器启动前宿主端口已被其他监听者占用。改映射或停掉另一个监听者；反复重启容器不会解决问题。

### 4.3 本机端口参考

| 端口 | 归属 | 用途 |
| :--- | :--- | :--- |
| `8080` | 本机 Go API | 后端直接开发 |
| `8090` | Docker `api` | 容器内 `8080` 的常用宿主映射 |
| `5432` | PostgreSQL | 本机开发库或 Compose 数据库；绝不公网暴露 |
| `8081` | Expo Metro | 移动端 Dev Client 打包 |
| `8099` | `fnb-sim-api` | 隔离仿真 API |
| `5439` | `fnb-sim-postgres` | 隔离仿真数据库 |
| `9000` / `9001` | MinIO | S3 API 与控制台 |
| `9009` / `9010` | 仿真 MinIO | 隔离仿真对象存储 |
| `11434` | Ollama | 本机大模型与向量端点 |
| `8178` | 本机 ASR | 本机语音转写端点 |

---

## 5. 健康检查与心跳速查表

| 检查项 | 请求 | 健康信号 | 失败时 |
| :--- | :--- | :--- | :--- |
| 本机节点健康 | `GET http://127.0.0.1:8090/healthz` | HTTP 200 且 `"status":"ok"` | 检查 `api` 容器、进程与宿主端口映射 |
| 公网节点健康 | `GET https://node.example.com/healthz` | 经 TLS 返回 HTTP 200 | 检查 DNS、证书、反向代理或隧道 |
| Worker 库存 | `GET /v1/workers?status=online` | 预期 Worker 出现且心跳新鲜 | 检查 Worker 进程、密钥、节点地址与心跳间隔 |
| 转写能力 | `GET /v1/workers?status=online&queue=ai&task_type=audio.transcribe` | 至少一个 Worker | 安装 `ffmpeg`、配置 ASR、重启 Worker |
| Worker 心跳 | `POST /v1/workers/{id}/heartbeat` | HTTP 200，`last_heartbeat_at` 前进 | 检查 Worker 密钥、Worker ID 与网络路径 |
| 有效在线判定 | `last_heartbeat_at + heartbeat_ttl_seconds` | 截止时间在未来 | 重启 Worker 或排查时钟偏差 |
| 任务状态 | `GET /v1/jobs?job_type=audio.transcribe` | `processing`、`deferred`、`awaiting_verification`、`succeeded` 或 `failed` | 查看 `last_error`、`available_at` 与 `attempt_count` |
| 租约续期 | `POST /v1/jobs/{id}/lease/renew` | HTTP 200 | `409 stale_job_lease` 表示租约过期或被抢占 |
| 路由历史 | `GET /v1/jobs/routing-events?job_id={id}` | 明确的派单或未匹配原因 | 修复策略、能力或在线状态 |
| 重试 | `POST /v1/app/memories/{id}/transcription/retry` | 创建新任务，或明确返回 `already_in_progress` | 先修 Worker，不要手工复制任务 |

补充说明：

- `/healthz` 故意不要求认证，方便监控与反向代理探活。它只代表进程存活，不代表数据库可写或 Worker 可用；它还会暴露基础节点元数据，若公网环境介意，可在代理层限制该路径。
- 管理端 API 使用 `Authorization: Bearer <admin key>`；下文 `$FNB_ADMIN_API_KEY` 是 shell 占位变量，取值为 `FNB_API_KEYS` 中的某个管理密钥，不是字面密钥。Worker 调用使用 `Authorization: Worker <worker secret>`。两者混用会造成「看起来像路由失败」的认证失败。
- 心跳时间戳为 UTC。节点与 Worker 之间时钟偏差过大，会让健康 Worker 被判定为过期。
- `409 stale_job_lease` 是租约过期后的正常结果，任务可被重新领取，不代表数据丢失。

---

## 6. 升级求助前应收集什么

一份有用的报告应包含：

1. 节点版本与部署形态（Docker、桌面端或 Pocket Node）。
2. 本机与公网 `/healthz` 的结果及时间戳。
3. 受影响的任务 ID、Worker ID 与记忆 ID（公开工单中用占位符）。
4. 任务的 `status`、`attempt_count`、`max_attempts`、`last_error` 与 `available_at`。
5. 该任务的 routing events 与 Worker 注册元数据。
6. 最近一次结果的校验报告。
7. 任务时间点附近的 Worker 日志片段。

分享前请脱敏：`FNB_WORKER_SECRET`、API 密钥、访问令牌、个人文件系统路径与原始音频。诊断不应以「把生产密钥贴进聊天或工单」为代价。
