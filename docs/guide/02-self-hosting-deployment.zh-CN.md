# 02 · 多形态自托管部署指南

> [English](./02-self-hosting-deployment.en.md) | **中文**
> **读者**：自托管用户、家庭服务器运维者

FNB 所有官方节点发行版运行的都是**同一套 Go 核心逻辑**（`api`、认证、信封加密、任务路由），区别仅在于打包形态与底层数据库引擎。

---

## 1. 如何选择部署形态

| 部署形态 | 典型场景 | 数据库 | 是否 24×7 在线 | 推荐时机 |
| :--- | :--- | :--- | :--- | :--- |
| **桌面节点启动器**（macOS / Windows / Linux，Wails v3 原生多窗口） | 个人单机使用，无需懂 Docker 或数据库 | 内嵌 SQLite | 仅电脑唤醒期间 | 快速体验 FNB，或把常用电脑当个人节点 |
| **Linux Docker 节点**（`docker compose`） | 24×7 家庭服务器、NAS 或云主机；支持多用户与高可用 | PostgreSQL 16 + pgvector | **是（24×7）** | 作为主力生产节点，手机随时随地稳定接入 |
| **Pocket Node（旧手机服务端）** | 把闲置 Android 手机改造成静音、低功耗个人节点 | 内嵌 SQLite | **是（插电常驻）** | 不想买 NAS/服务器，又想 24×7 自托管 |

> **选型建议**：如果你已经有 24×7 运行的 Linux Docker 主节点，应继续以它为主节点，而把高性能电脑作为纯**算力 Worker（`cmd/worker`）**接入，不要用桌面启动器替代 24×7 主节点（电脑一合盖休眠，手机就会断连）。

---

## 2. Linux Docker 节点标准拓扑

标准 Linux Docker 部署包含 **4 个必选核心服务** + **2 个按需可选 Profile**：

### 必选核心服务
- **`postgres`**：PostgreSQL 16 + `pgvector`（`pgvector/pgvector:pg16`），挂载持久卷 `fnb_pgdata`。
- **`migrate`**：一次性迁移容器，在 `api` 启动前对 `DATABASE_URL` 执行版本迁移后自动退出（`restart: "no"`）。
- **`api`**：核心 HTTP / WebSocket 服务端（容器内 `8080`，宿主机常映射为 `8090`），挂载持久卷 `/var/lib/fnb/assets`。
- **`im-worker`**：同机后台进程（`/im-worker`），直接消费 Postgres 里的 `im` 队列，将对话沉淀为事件块草稿。

### 按需可选 Profile
1. **`COMPOSE_PROFILES=s3`（MinIO / S3 兼容密文副本）**
   - **何时开启**：需要本地媒体文件自动生成 `AES-256-GCM` 密文副本、按敏感度分流存储、防单盘损坏，或为后续冷热分层做准备。
   - **所需配置**：`FNB_ENCRYPTION_KEY`、`FNB_STORAGE_SYNC_BACKGROUND=1`，以及 `FNB_MINIO_ENDPOINT` / `FNB_MINIO_ACCESS_KEY` / `FNB_MINIO_SECRET_KEY`（或外部 S3 对应参数）。
   - **何时可跳过**：已有完善宿主机/异盘备份的单机环境，不启 `s3` 完全不影响所有核心功能。
2. **`COMPOSE_PROFILES=worker`（同机 `worker` 容器）**
   - **何时开启**：Linux 宿主机本身具备算力余量，或需要 24×7 连接本机/局域网 ASR 与 Ollama 服务。
   - **命名建议**：按实际宿主机角色命名（如 `FNB_WORKER_ID=server-worker` 或 `FNB_WORKER_ID=workstation-worker`），避免多机混淆。
   - **何时可跳过**：低功耗存储型主机（如入门级 NAS），重算力交给独立的高性能工作站/笔记本 Worker 即可。

---

## 3. 最小环境变量模板

将部署模板复制为 `.env`（切勿提交到 git）并填入实际密钥：

```bash
# 节点标识与公网入口
FNB_NODE_NAME=my-home-node
FNB_SERVICE_NAME=My Home Node
FNB_PORT=8090
FNB_PUBLIC_URL=https://node.example.com
FNB_CORS_ORIGINS=https://node.example.com

# 核心密钥（可用 `cmd/api -generate-key` 生成 32 字节 Base64 密钥）
FNB_DB_PASSWORD=replace-with-strong-db-password
FNB_ENCRYPTION_KEY=replace-with-base64-32-byte-key
FNB_API_KEYS=replace-with-long-random-admin-key
FNB_SECURITY_OTP_PEPPER=replace-with-random-pepper

# 远程算力 Worker 密钥（格式：worker_id:secret，多项逗号分隔）
FNB_WORKER_API_KEYS=compute-worker-1:replace-with-worker-secret

# 节点持久身份（必须落在持久卷内）
FNB_NODE_KEY_PATH=/var/lib/fnb/assets/node_identity.json
FNB_PEER_SYNC_ENABLED=false

# 邮件通知：默认 mock（仅写日志），切生产服务商需补齐发信配置
FNB_MAIL_PROVIDER=mock
```

### 启动与健康检查

```bash
# 启动核心栈（postgres + migrate + api + im-worker）
docker compose -f deploy/docker-compose.yml --env-file deploy/.env up -d --build

# 验证健康状态
curl -fsS http://127.0.0.1:8090/healthz
# 预期返回：{"service":"my-home-node","status":"ok"}
```

---

## 4. 公网接入与注册安全门禁

- **公网入口**：仅通过带 TLS 的反向代理（Caddy / Nginx）或出站隧道（`cloudflared` / Tailscale Funnel）暴露 `api` 端口至 `https://node.example.com`。严禁把 PostgreSQL（`5432`）或 MinIO（`9000/9001`）直接暴露到公网。
- **认主、一码合一与按需邀请门禁**：
  - 节点注册的第一个账号自动成为节点主人；新节点支持双端分流新手引导、首主「一码合一」快速配对，以及手机扫码免密登录桌面端。
  - 认主后默认切为 `owner_invite_only`（仅主人邀请可注册）。
  - 邀请家人或朋友加入时，由主人在 App、桌面控制台或 CLI 签发**限时、单次有效的邀请二维码**。
- **独立隔离节点 vs. 双活互信同步**：
  - 给朋友或测试用的独立节点，保持 `FNB_PEER_SYNC_ENABLED=false`，使用独立数据库、独立卷与独立域名（如 `https://friends.example.com`）。
  - 需要双节点高可用时，开启 `FNB_PEER_SYNC_ENABLED=true`，使用两台节点持久化的 Ed25519 身份完成双向 `pair + trust`。

---

## 5. 备份、升级与回滚规范

1. **升级前备份**：
   - 使用 `pg_dump -Fc` 导出自定义格式数据库快照，并用 `pg_restore --list` 校验归档完整性。
   - 重建前给当前运行中的 `api` 与 `im-worker` 镜像打上时间戳备份标签。
2. **保护持久卷状态**：
   - 常规升级绝不要删除 `fnb_assets` 持久卷——一旦丢失 `node_identity.json`，重启会生成新的创世指纹，导致节点与现有库校验不通过而拒绝启动。
3. **仅改配置时的无构建重启**：
   - 仅修改 `.env`（如调整 Worker 密钥或通知参数）时，直接跳过构建原地重建容器：
     ```bash
     docker compose -f deploy/docker-compose.yml --env-file deploy/.env up -d --no-build api
     ```
4. **分级回滚**：
   - **L1（镜像快速回滚）**：无破坏性 schema 变更时，切回旧镜像标签并重启 `api` / `im-worker`。
   - **L2（全量状态回滚）**：先停 `api` / `im-worker`，用升级前 `pg_dump -Fc` 归档恢复数据库，再拉起旧版本镜像。
