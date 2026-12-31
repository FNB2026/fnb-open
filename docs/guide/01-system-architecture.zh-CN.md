# 01 · 系统全景与组件字典

> [English](./01-system-architecture.en.md) | **中文**
> **读者**：自托管运维者、生态开发者、贡献者

FNB 被设计为一个**本地优先、数据主权归己的个人记忆与关系操作系统**。它没有把存储、消息、后台分析与重型 AI 推理全塞进一个巨型单体进程，而是拆成**四个解耦平面**——让你既可以从一台电脑或旧手机零门槛起步，也可以平滑扩展为「24×7 家庭主节点 + 独立 GPU/NPU 算力机 + 加密对象存储副本」的完整拓扑。

---

## 1. 四个架构平面总览

```mermaid
flowchart LR
  subgraph Client["客户端平面"]
    App["移动 App (iOS / Android)"]
    Desktop["桌面节点启动器 (macOS / Win / Linux)"]
  end

  subgraph Home["主节点平面 (真相源)"]
    API["核心 API (cmd/api)"]
    IMW["IM 队列管家 (cmd/im-worker)"]
    DB[("数据库 (PostgreSQL + pgvector / SQLite)")]
    Vol[("本地私密资产卷 (/var/lib/fnb/assets)")]
    API --> DB
    IMW --> DB
    API --> Vol
  end

  subgraph Replica["存储副本平面 (可选 s3 Profile)"]
    S3[("MinIO / S3 兼容桶 (AES-256-GCM 密文)")]
  end

  subgraph Compute["算力 Worker 平面 (可插拔)"]
    W["分布式算力工人 (cmd/worker)"]
    LLM["本地大模型 (Ollama / OpenAI 兼容)"]
    ASR["本地语音转写 (Qwen3-ASR / SenseVoice / Whisper)"]
    W --> LLM
    W --> ASR
  end

  App -- "HTTPS / WebSocket" --> API
  Desktop -- "HTTPS" --> API
  API -- "后台异步加密同步" --> S3
  W -- "出站 HTTP (轮询、租约、回传)" --> API
```

1. **主节点平面（`api` + 数据库 + `im-worker`）**：24×7 常驻的真相源，负责账号认证、记忆、IM 对话、事件块、节点、任务路由、结果验签与私密媒体流式读取。
2. **算力 Worker 平面（`worker` + LLM / ASR）**：无状态、可插拔的算力执行层，可以部署在任何具备 GPU/NPU/CPU 余量的机器上。Worker 仅通过**出站 HTTP** 连接主节点，算力主机无需开放任何入站端口。
3. **存储副本平面（本地卷 + 可选 `s3`）**：媒体文件默认落盘在主节点本地卷；开启可选 `s3` profile 后，后台会将文件加密同步一份到 MinIO 或外部 S3 兼容桶。
4. **客户端平面（移动 App / 桌面控制台 / Pocket Node）**：本地优先的交互终端与离线可用客户端。桌面节点启动器采用原生多窗口架构（Wails v3），支持统一二维码引导与移动端扫码免密登录。

---

## 2. 核心组件字典

| 组件 | 程序 / 运行时 | 是否直连数据库 | 消费队列 / 协议 | 核心职责 |
| :--- | :--- | :--- | :--- | :--- |
| **核心 API（`api`）** | Go（`cmd/api`） | 是 | HTTP / WebSocket | 认证、记忆、IM、事件块、节点、算力路由、租约与结果校验、媒体流式读取、节点名片与邀请门禁 |
| **IM 队列管家（`im-worker`）** | Go（`cmd/im-worker`） | 是 | `im` 队列（库内） | 同机后台进程，负责对话流分析（`im.flow.analyze`）、事件块草稿生成与节点晋升；必须与 `api` 和数据库同机部署 |
| **分布式算力工人（`worker`）** | Go（`cmd/worker`） | **否**（HTTP + Worker 密钥） | `ai`、`asset`、`default` | 远程或本地算力执行器，负责语音转写（`audio.transcribe`）、LLM 摘要/润色、逻辑复刻、流动性分析与意图提取 |
| **数据库（`postgres` / `sqlite`）** | PostgreSQL 16 + pgvector，或内嵌 SQLite | — | SQL | Linux Docker 节点使用 Postgres；桌面启动器与 Pocket Node 内嵌 SQLite，免额外装库 |
| **迁移执行器（`migrate`）** | Go（`cmd/migrate`） | 是 | 一次性 CLI | 在 `api` 与 `im-worker` 启动前按序应用版本化数据库迁移（`schema_migrations`），完成后正常退出（exit `0`） |
| **加密副本目标（`s3`）** | MinIO 或外部 S3 桶（可选） | 否 | S3 API（`AES-256-GCM`） | 密文多副本冗余、按敏感度分流存储，以及面向未来的冷热分层底座 |

### 为什么 `im-worker` 和 `worker` 是两个独立进程？
- **`im-worker` 是主节点自带的“内部管家”**：它直接连库并共享主节点加密上下文，把原始聊天记录持续整理成结构化事件块草稿。离开它，对话不会自动成块。
- **`worker` 是隔离边界之外的“外部算力工人”**：它不碰数据库，只凭受限的 Worker 密钥通过 HTTP 领取单条带租约的任务，只能按租约拉取该条任务绑定的输入（例如一段语音），计算完回传带规范哈希的结果，由 `api` 独立验签通过后才写入记忆元数据。

---

## 3. 核心数据与控制流

### 3.1 语音记忆与自动转写闭环

```mermaid
sequenceDiagram
  participant App as 移动 App
  participant API as 主节点 API
  participant DB as 数据库
  participant W as 算力 Worker (ffmpeg + ASR)

  App->>API: POST /v1/app/memories/audio (音频 + sha256)
  API->>DB: 原子写入 memory (transcription=pending)、asset、job (deferred)
  API-->>App: 201 Created
  W->>API: POST /v1/jobs/claim (queue=ai)
  API->>DB: 路由 deferred 任务并签发租约 (lease_id, lease_epoch)
  API-->>W: 返回已租用的 audio.transcribe 任务
  W->>API: POST /v1/jobs/{id}/transcription-input (附带租约证明)
  API-->>W: 返回音频流 + 可选个人词表提示
  W->>W: 调用 ffmpeg 解码为 16 kHz 单声道 WAV 并送入 ASR
  W->>API: POST /v1/jobs/{id}/results (结果 + 规范哈希)
  API->>API: 自动执行哈希与 Schema 校验
  alt 校验通过
    API->>DB: 回写转写正文与 status=completed 到 memory metadata
  else 连续拒收达到上限 (终态 failed)
    API->>DB: 标记任务 failed 并回写 status=failed 到 memory metadata
    App->>API: POST /v1/app/memories/{id}/transcription/retry
    API->>DB: 新建 deferred 任务并重置 status=pending
  end
```

关键不变量：
- **租约栅栏（Lease Fencing）**：Worker 拉取音频输入和提交结果都必须持有未过期的 `(worker_id, lease_id, lease_epoch)`。
- **自动 Schema 强校验**：`audio.transcribe` 强制要求返回非空字符串字段 `transcript`，缺少 `ffmpeg` 或推理报错绝不会把错误文本写进记忆正文。
- **杜绝永久“正在自动转写…”**：任务进入终态 `failed` 时，服务端自动回写 `status: "failed"`（读取时也会自动对齐历史卡在 `pending` 但任务已失败的旧记录），App 端可直接点击「重试」重新入队。

### 3.2 加密对象存储同步（`s3` Profile）
1. 上传的媒体文件始终先落盘在主节点本地私密卷（`/var/lib/fnb/assets`）——**不开 `s3` 所有核心功能照常可用**。
2. 当启用 `s3`（`FNB_STORAGE_SYNC_BACKGROUND=1` + `FNB_ENCRYPTION_KEY`）时，`StorageSyncService` 按用户 `StoragePolicy`（`AllowedProviders`、`Sensitivity`、`AllowExternal`）判定是否允许同步。
3. 文件离开主节点前，先用 `AES-256-GCM`（`replica_encryption: aes-256-gcm-v1`）加密为不透明二进制流（`application/octet-stream`）。
4. 写入 MinIO 或外部 S3 桶后，主节点会**回读密文、解密并核对原始 SHA-256**，全部通过才在 `data_locations` 记账。

因此 `s3` 在 FNB 里扮演的是**零信任加密中转与冗余层**：既能防单盘损坏，也能按敏感度管控出域边界，并为未来大文件冷热分层打底。

### 3.3 同节点物理去重（CAS 池与硬链接）
对于家庭多成员共用一台主节点的场景，同一份照片、语音或附件往往会在多个账号或对话房间中重复出现。主节点在本地资产卷中维护内容寻址存储池（CAS），按 **SHA-256** 执行跨账号、跨房间的物理去重：
- **逻辑严格隔离，物理共享块**：每个账号与房间的元数据、权限和逻辑路径完全独立，底层仅通过只读加固的硬链接指向同一份物理对象，大文件支持流式穿透写入。
- **低开销统计与夜间两阶段 GC**：容量节省统计通过零开销缓存提供；当逻辑引用全部删除后，由夜间节流的两阶段垃圾回收（GC）安全回收无引用物理块，避免白日 I/O 抖动。

### 3.4 双轨制通用导入引擎
FNB 将数据摄取明确拆分为**实时流轨道**（日常聊天、即时语音、拍照随记）与**批量历史归档轨道**（聊天记录导出包、相册图库、历史通话录音）：
- 桌面端与 CLI 提供双轨导入中心，展示实时吞吐与归档进度指标，并按操作系统（macOS / Windows）提供对应的目录与权限引导。
- 历史归档与离线相册场景索引、人脸标注校准共享同一套可溯源资产管线，导入完成后自动按账号隔离进入 V5 记忆推导队列，无需人工手工同步。

---

## 4. 存储后端对比（PostgreSQL vs. SQLite）

| 维度 | PostgreSQL 16 + pgvector | 内嵌 SQLite |
| :--- | :--- | :--- |
| **适用形态** | Linux Docker 家庭主节点、本机开发集成测试（`fnb_dev`） | 桌面节点启动器（macOS / Windows / Linux）、旧手机 Pocket Node |
| **运维体量** | 独立数据库容器，支持 `pg_dump -Fc` 在线快照 | 单文件本地库，零外部依赖 |
| **并发与多用户** | 高并发写入（`FOR UPDATE SKIP LOCKED` 任务租约抢占） | 单机 / 小家庭并发（串行写锁） |
| **向量检索** | 原生 `pgvector` 扩展 | 应用层回退检索 |
| **协议与业务一致性** | 同一套 HTTP API、信封加密、任务路由与鉴权语义 | 同一套 HTTP API、信封加密、任务路由与鉴权语义 |

两套后端实现同一份仓储接口，移动端和桌面端无需关心主节点底层是 Docker Postgres、桌面 SQLite 还是旧手机 Pocket Node。
