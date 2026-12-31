# 03 · 本地 AI 与分布式算力扩展手册

> [English](./03-compute-and-ai-workers.en.md) | **中文**
> **读者**：需要接入本地 GPU/NPU 算力的自托管用户；采用「24×7 主节点 + 笔记本/工作站算力」混合拓扑的运维者

FNB 让主节点保持轻量与常驻，把重型推理视为**可选、可插拔的算力层**。节点掌握数据、策略、租约与结果校验；Worker 只负责执行。本手册覆盖 Worker 如何注册与保活、支持哪些推理引擎、`ffmpeg` 启动门禁、桌面启动器的模型复用规则，以及账号算力策略与重试退避如何决定一条任务是否会离开主节点。

---

## 1. 为什么把存储与算力拆开

| 平面 | 典型宿主 | 是否常驻 | 职责 |
| :--- | :--- | :--- | :--- |
| **主节点** | 低功耗家庭服务器、NAS，或一台闲置 Android 手机 | 是 | API、数据库、IM 队列、任务路由、加密、媒体存储、结果校验 |
| **算力 Worker** | 笔记本、工作站，或具备 GPU/NPU 余量的服务器 | 否 | 大模型、向量化、语音转写等 CPU/GPU 密集任务 |
| **推理引擎** | 与 Worker 同机 | 否 | Ollama、OpenAI 兼容大模型端点、Qwen3-ASR、SenseVoice、whisper.cpp |

```mermaid
flowchart LR
  subgraph Home["主节点（真相源）"]
    API["核心 API"]
    DB[("PostgreSQL / SQLite")]
    IMW["im-worker"]
    API --> DB
    IMW --> DB
  end

  subgraph Compute["算力主机（可选）"]
    W["worker"]
    LLM["Ollama / OpenAI 兼容大模型"]
    ASR["Qwen3-ASR / SenseVoice / whisper.cpp"]
    W --> LLM
    W --> ASR
  end

  W -- "出站：注册、心跳、领取、拉取输入、回传结果" --> API
```

Worker 不监听任何入站端口，不持有数据库凭证，也不读取主节点的文件系统。它只凭受限的 Worker 密钥，通过**出站 HTTP** 与主节点通信。因此，一台位于 NAT 之后的笔记本无需开放任何防火墙端口，就能贡献算力。

---

## 2. Worker 生命周期：注册、心跳、领取与回传

### 2.1 注册

Worker 通过 `PUT /v1/workers/{worker_id}` 登记自身能力，主要字段包括：

| 字段 | 作用 |
| :--- | :--- |
| `owner_user_id` | 硬件归属账号 |
| `delegated_user_ids` | 显式允许把任务派到这台硬件的其他账号 |
| `device_type` | 主机类别（如 `workstation`、`home-server`） |
| `queues` | 消费的队列（`ai`、`asset`、`default`） |
| `task_types` | 具体能力，如 `audio.transcribe`、`memory.summarize`、`llm`、`embed` |
| `privacy_zone` / `allows_sensitive` | 是否允许接收敏感任务 |
| `heartbeat_ttl_seconds` | 无心跳时注册信息的有效时长 |
| `metadata` | 如实上报：操作系统、架构、算力来源、模型槽位、`ffmpeg_ready`、`asr_ready`、ASR 引擎与模型 |

### 2.2 心跳与在线判定

Worker 按固定间隔调用 `POST /v1/workers/{worker_id}/heartbeat`。默认值刻意保守：

| 配置 | 默认值 | 含义 |
| :--- | :--- | :--- |
| `FNB_WORKER_POLL_SECONDS` | `3` | 轮询领取任务的间隔 |
| `FNB_WORKER_HEARTBEAT_SECONDS` | `30` | 心跳间隔 |
| 心跳 TTL | `3 × 心跳间隔`（`90` 秒） | 超时未心跳即视为离线 |
| `FNB_WORKER_LEASE_TTL_SECONDS` | `120` | 单次任务租约时长 |
| `FNB_WORKER_CLAIM_LIMIT` | `4` | 单轮最多领取任务数 |

在线状态是**计算出来的，不是信出来的**。数据库列 `online_status` 可能仍写着 `online`，但路由在每次读取时都会用 `last_heartbeat_at + heartbeat_ttl_seconds` 重新判定。心跳已过期的 Worker 会被当作离线，不会收到新任务。因此，历史遗留的 `online` 行本身无害，排查方法见 [05 · 常见问题与诊断指南](./05-diagnostics.zh-CN.md)。

### 2.3 领取、租约与结果回传

1. **领取**：`POST /v1/jobs/claim`，携带 `worker_id`、`queue`、`limit`、`lease_ttl_seconds`。节点原子地把匹配任务置为 `processing` 并签发租约。
2. **栅栏**：后续每次调用都必须携带 `(worker_id, lease_id, lease_epoch)`。租约被续期或抢占后，旧 epoch 立即失效；过期调用会收到 `409 stale_job_lease`。
3. **拉取输入**：语音转写通过 `POST /v1/jobs/{id}/transcription-input` 携带租约证明，只返回该任务绑定的音频资产，并可通过 `X-FNB-Whisper-Prompt` 附带本人校对沉淀的词表提示。
4. **回传结果**：`POST /v1/jobs/{id}/results` 提交结果对象、规范 SHA-256、执行日志哈希与租约证明。节点会重新计算哈希、校验任务 Schema 与输出引用，全部通过后才落盘到业务数据。
5. **租约维护**：`POST /v1/jobs/{id}/lease/renew` 续租；`POST /v1/jobs/{id}/lease/release` 主动归还。租约过期不会堵死队列，任务可被重新领取并换发新的栅栏。

### 2.4 一个 Worker 对接多个节点

同一个 Worker 进程可以服务多个主节点：`FNB_NODE_URLS` 用逗号分隔节点地址；当各节点密钥不同时，用 `FNB_WORKER_SECRETS` 按 `url=secret` 逐项覆盖。未列出的节点回退到共享的 `FNB_WORKER_SECRET`。

---

## 3. 引擎矩阵

FNB 不捆绑模型运行时，而是适配你已经在跑的引擎，并把引擎标签写进任务遥测，便于追溯结果由哪条路径产生。

| 能力 | 引擎 | 协议 | 关键环境变量 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| **大模型与向量化** | Ollama | 原生 `/api/tags`、`/api/generate`、`/api/embeddings` | `FNB_OLLAMA_URL`、`FNB_OLLAMA_MODEL`、`FNB_EMBED_MODEL` | 默认 `qwen2.5:7b` 与 `nomic-embed-text`；回环地址归类为 `local_offline` |
| **大模型（远端）** | OpenAI 兼容 API | OpenAI chat/completions 契约 | `FNB_CLOUD_LLM_URL`、`FNB_CLOUD_LLM_API_KEY`、`FNB_CLOUD_LLM_MODEL` | 归类为 `cloud_api`；未经账号策略显式允许不会启用 |
| **语音转写** | Qwen3-ASR | OpenAI 兼容 `/v1/audio/transcriptions` | `FNB_ASR_PROVIDER=qwen3-asr`、`FNB_ASR_URL`、`FNB_ASR_MODEL`、`FNB_ASR_API_KEY` | 引擎标签保留在任务遥测中 |
| **语音转写** | SenseVoice | OpenAI 兼容 `/v1/audio/transcriptions` | `FNB_ASR_PROVIDER=sensevoice`、`FNB_ASR_URL`、`FNB_ASR_MODEL` | 提交前会剥离 `<|zh|>`、`<|NEUTRAL|>` 等控制标签 |
| **语音转写** | whisper.cpp | 原生 `/inference` | `FNB_ASR_PROVIDER=whisper-cpp` 或旧版 `FNB_WHISPER_URL` | 模型在服务端启动时绑定；此处配置的模型仅用于遥测 |
| **语音转写** | 通用 OpenAI 兼容 | `/v1/audio/transcriptions` | `FNB_ASR_PROVIDER=openai-compat` 或留空 | 配置了 ASR 地址但未指定引擎时的默认协议 |

ASR 的共同契约：

- 端点必须返回 JSON，且 `text` 字段非空。空转写会被当作错误，绝不会写成一条成功的记忆。
- 单次上传上限 **32 MiB**；Worker 的 HTTP 客户端对每次转写请求使用 **60 秒**超时。
- 音频先在本地解码为 **16 kHz 单声道 `pcm_s16le` WAV**，再送给 ASR 端点，确保不同引擎拿到一致格式。

### 算力来源必须如实上报

每个 Worker 会把推理端点归入以下三档：

| 来源 | 典型端点 | 路由权重 |
| :--- | :--- | :--- |
| `local_offline` | `127.0.0.1`、`localhost` | 最高 |
| `lan_trusted` | 私网、`.lan`、`.local`、`.home.arpa`、tailnet 域名 | 中 |
| `cloud_api` | 公网端点 | 最低；需账号策略显式开启 |

`FNB_WORKER_COMPUTE_ORIGIN` 可以在端点并非云端时覆盖自动分类，但**不能把公网云端伪装成本机或局域网**。算力来源会写入 Worker 元数据，并参与路由。

### 3.1 V5 递归记忆推导与长上下文保护

在 V5 三层事件金字塔下，本地 LLM Worker 承担 `L0 → L1 → L2 → L3` 的逐层递归推导任务，路由与执行层额外执行以下护栏：

- **`deferred` 路由与账号隔离**：推导任务统一进入 `deferred` 路由，按账号隔离 `realtime_backlog`（同时保留无主任务兜底），防止单一账号的批量归档阻塞其他成员的实时推导。
- **未就绪 Worker 过滤**：调度前会过滤尚未加载就绪的 Ollama Worker，避免任务被无效领取后反复超时。
- **层级锁定与 `L0 source_refs` 归位**：推导输入与输出校验强制锁定目标层级并保留 `L0 source_refs` 溯源锚点，防止模型跳级或凭空合并；所有推导结果均作为草稿进入用户逐层确认工作台。
- **长上下文与截断护栏**：对 Ollama 显式传递 `num_ctx=16384`，配合输入提示词上限裁剪与输出截断识别，在模型输出被截断时触发受控重试而非写入残缺事件块。

---

## 4. `ffmpeg` 启动门禁

只有真正能解码音频的 Worker 才会宣告语音转写能力。启动时 Worker 会执行等价于 `exec.LookPath("ffmpeg")` 的探测：

- **找到 `ffmpeg`**：若同时配置了 ASR 端点，则把 `audio.transcribe` 加入能力列表。
- **找不到 `ffmpeg`**：打印警告，隐藏 `audio.transcribe`，并在注册元数据中上报 `ffmpeg_ready: false`。即使 `FNB_WORKER_TASK_TYPES` 显式写了 `audio.transcribe`，该能力也会被剔除。

这道门禁避免了一种静默故障：Worker 领走转写任务，却在运行时次次失败，白白消耗重试次数。

### 解码边界

Worker 最多暂存 **10 MiB** 压缩音频，以 **30 秒**超时调用 `ffmpeg`，最多产出 **32 MiB** 解码 WAV。`ffmpeg` 以参数数组直接调用（不经过 shell），并启用 `-protocol_whitelist file` 与 `-format_whitelist mov,mp3,aac,wav`。输出参数为 `-ac 1 -ar 16000 -c:a pcm_s16le`，配合 `+bitexact` 保持 WAV 头规范，从而使时长与 RTF 遥测准确。

### Worker 环境变量参考

| 变量 | 默认值 | 作用域 |
| :--- | :--- | :--- |
| `FNB_WORKER_ID` | `mac-worker-1`（开发默认） | 身份标识；必须与主节点 `FNB_WORKER_API_KEYS` 中同 ID 的密钥一致 |
| `FNB_WORKER_SECRET` | —（必填） | 共享 Worker 密钥 |
| `FNB_WORKER_SECRETS` | — | 按 `url=secret` 覆盖各节点密钥 |
| `FNB_NODE_URL` / `FNB_NODE_URLS` | `http://127.0.0.1:8080` | 单节点，或逗号分隔的多节点 |
| `FNB_WORKER_OWNER_USER_ID` | 空 | 硬件归属账号 |
| `FNB_WORKER_DELEGATED_USER_IDS` | 空 | 获准派单的其他账号 |
| `FNB_WORKER_DEVICE_TYPE` | `GOOS-GOARCH` | 遥测中展示的主机类别 |
| `FNB_WORKER_QUEUES` | `ai,asset,default` | 消费的队列 |
| `FNB_WORKER_TASK_TYPES` | 由引擎推导 | 显式能力白名单 |
| `FNB_WORKER_MODEL_SLOTS` | `fast`（云端另加 `heavy`） | 对外宣告的模型槽位 |
| `FNB_WORKER_RUN_POLICY` | `always_on` | `always_on`、`idle_yield` 或 `follow_session` |
| `FNB_WORKER_PRIVACY_ZONE` | `private` | 隐私分区标签 |
| `FNB_WORKER_ALLOWS_SENSITIVE` | `true` | 是否允许敏感任务落到本机 |
| `FNB_WORKER_POLL_SECONDS` | `3` | 轮询间隔 |
| `FNB_WORKER_HEARTBEAT_SECONDS` | `30` | 心跳间隔 |
| `FNB_WORKER_LEASE_TTL_SECONDS` | `120` | 任务租约时长 |
| `FNB_WORKER_CLAIM_LIMIT` | `4` | 单轮领取上限 |
| `FNB_WORKER_COMPUTE_ORIGIN` | 自动分类 | 如实声明来源（不能把云端降级为本地） |
| `FNB_OLLAMA_URL` / `FNB_OLLAMA_MODEL` | — / `qwen2.5:7b` | 本机大模型 |
| `FNB_EMBED_MODEL` | `nomic-embed-text` | 本机向量模型 |
| `FNB_ASR_PROVIDER` | 由 URL 推导 | `qwen3-asr`、`sensevoice`、`whisper-cpp` 或 `openai-compat` |
| `FNB_ASR_URL` / `FNB_ASR_MODEL` / `FNB_ASR_API_KEY` | — | ASR 端点、模型与可选 Bearer 密钥 |
| `FNB_WHISPER_URL` | — | 旧版 whisper.cpp 别名；与 `FNB_ASR_URL` 同时存在时后者优先 |
| `FNB_WORKER_LOCAL_AUDIO_ROOT` | 空 | 仅服务旧版 `audio_path` 任务；作为本地文件沙箱根目录 |

---

## 5. 桌面启动器的运行中探测与 SHA-256 复用

桌面启动器管理三个模型槽位：`llm`、`embed`、`asr`。切换槽位坚持「先探测、再切换」，而不是切换后祈祷。

### 运行中服务探测

- **大模型 / 向量模型**：请求 Ollama `/api/tags`；模型在列表中即视为可用。若不在列表中，再用一次极短的 `/api/generate` 推理兜底探测。
- **ASR**：合成 1 秒 WAV，发起一次真实转写请求。返回 HTTP 200 但转写为空的端点会被标记为「可达但未产出文本」；真正执行任务时，Worker 仍会把空转写当作错误拒绝。
- **本地模型文件**：校验文件存在且为普通文件；若该槽位记录了哈希，再校验 SHA-256 与清单一致。
- `SkipProbe` 只用于明确的离线配置，不是正常切换时绕过故障端点的手段。

### SHA-256 复用边界

模型复用刻意做得窄而确定：

1. 启动器按清单布局计算目标路径：有版本号时为 `<models-root>/<slot>/<name>-<version>/<name>`，否则为 `<models-root>/<slot>/<name>/<name>`。
2. 发起网络请求前，**只对这一个目标文件**做 `stat` 与 SHA-256 计算。
3. 哈希与签名清单一致则跳过下载；不一致则重新下载。中途失败保留 `.part` 以支持 Range 续传；哈希不匹配时删除 `.part` 再尝试下一个镜像。
4. 下载完成后，产物哈希必须与签名清单一致，才允许切换槽位。

这里**没有全盘扫描**。你手动移动到其他目录、共享缓存或外接硬盘的模型不会被自动发现。若要坚持手工管理模型，请保持 `models_root` 下的清单目录结构；或改用端点模式（`endpoint_url` + `model_id`），不要走产物下载模式。

---

## 6. 账号算力策略

路由需要两侧同时放行：账号决定哪些 Worker 可以接收自己的私密内容，Worker 决定自己接受哪些账号。账号默认策略为 `trusted_delegated`。

| 模式 | 允许派往 | 绝不允许派往 | 典型场景 |
| :--- | :--- | :--- | :--- |
| `trusted_delegated` | 账号自有 Worker，以及硬件主人在 `delegated_user_ids` 中显式授权的 Worker | 无关 Worker；未显式选择的云端 Worker | 家庭或可信朋友间的算力共享 |
| `own_only` | 仅账号自有 Worker；可用 `preferred_worker_id` 收窄到一台 | 被委派 Worker 及其他所有者的 Worker | 严格只用自己的设备推理 |
| `rules_only` | 仅主节点确定性规则 | 所有远程 Worker，包括自己的 | 隐私优先，接受 AI 效果下降 |
| `cloud_opt_in` | 显式允许的云端 API Worker，仍受出站黑名单约束 | 被「绝不离开本地」规则拦截的内容 | 按账号主动开启的云端加速 |

Worker 侧的闸门同样重要：带 owner 的注册只接受 owner 与显式委派账号；既无 owner 也无委派列表的历史注册会保留 v35 之前的共享行为。因此，新部署应始终显式设置 `FNB_WORKER_OWNER_USER_ID` 与委派列表。

能力匹配随后按队列、任务类型、请求的 `model_slot`、在线状态、`allows_remote` 以及 yielding/draining 状态过滤。平局时按算力来源优先级（`local_offline` > `lan_trusted` > `cloud_api`）排序，再参考当前负载；设置了 `preferred_worker_id` 时优先使用该 Worker。

常见的路由事件原因包括 `user_policy_rules_only`、`remote_policy_disallowed`、`remote_worker_capability_matched` 与 `automated_result_verification_failed`。它们是解释「任务为什么动了/没动」的最快入口。

---

## 7. 结果校验、退避与终态失败

结果回传不是自证可信。主节点会依次执行：

1. 重新计算规范结果哈希，与提交的 `result_hash` 比对。
2. 校验任务结果 Schema（`audio.transcribe` 必须返回非空字符串 `transcript`）。
3. 校验输出引用与策略上限（例如最大算力积分成本）。
4. 可选校验 Worker 的 Ed25519 证明签名，覆盖任务 ID、租约 ID、租约 epoch、结果哈希与执行日志哈希。

根据任务的校验模式，结果会进入 `verified`、`awaiting_verification` 或 `rejected`。被拒收的结果绝不会写入记忆或聊天元数据，而是让任务回到 `deferred`，并执行有界指数退避：

```
delay = min(30s × 2^(attempt − 1), 10 分钟)
```

默认 `max_attempts = 3`，所以持续失败的 Worker 不会无限循环：最后一次拒收后任务进入 `failed`。对语音转写而言，终态失败还会写入 `metadata.transcription.status = "failed"`，并带上错误、Worker ID、任务 ID 与结果 ID，App 端可据此一键重试。校验通过的转写会在同一事务中写入正文与 `status = "completed"`。

运维速查：

```bash
# 主节点健康
curl -fsS http://127.0.0.1:8090/healthz

# 至少有一个在线 Worker 宣告语音转写能力
curl -fsS -H "Authorization: Bearer $FNB_ADMIN_API_KEY" \
  "http://127.0.0.1:8090/v1/workers?status=online&queue=ai&task_type=audio.transcribe"
```

这里的 `$FNB_ADMIN_API_KEY` 是 shell 变量，取值为 `FNB_API_KEYS` 中配置的某个管理密钥，只是占位符，不是字面密钥。如果 Worker 在线但任务仍失败，先看注册元数据（`ffmpeg_ready`、`asr_ready`、`asr_provider`、`compute_origin`），再看 Worker 日志中的 `ffmpeg` 或 ASR HTTP 报错，最后看任务的 routing events 与 verification report。完整的症状到病因排查树见 [05 · 常见问题与诊断指南](./05-diagnostics.zh-CN.md)。
