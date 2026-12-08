# 04 · 开发者本地环境与仿真沙箱指南

> [English](./04-developer-local-setup.en.md) | **中文**
> **读者**：贡献者、SDK 与插件开发者

FNB 将**日常单元测试**、**PostgreSQL 集成测试**、**移动端/桌面端开发**以及**多账号仿真沙箱**严格隔离在互不冲突的本机端口上，不会影响任何生产主节点。

---

## 1. 本机端口分配地图

| 服务 / 工具 | 默认本机端口 | 用途 | 不用时能否关闭 |
| :--- | :--- | :--- | :--- |
| 本机 Go API（`cmd/api`） | `127.0.0.1:8080` | 后端本地开发调试 | 是 |
| 本机开发库 PostgreSQL（`fnb_dev`） | `127.0.0.1:5432` | Go Postgres 集成与验收测试（`make test-db`） | 是 |
| 本机开发 MinIO（`docker-compose.dev.yml`） | `127.0.0.1:9000` / `9001` | 可选本地 S3 加密副本测试 | 是 |
| 移动端 Metro Bundler（Expo） | `*:8081` | iOS / Android Dev Client 热重载 | 是 |
| Ollama（本机大模型） | `127.0.0.1:11434` | 本地 LLM 推理（可供开发 Worker 或仿真共用） | 不跑 AI 时可关 |
| 本机 ASR 服务 | `127.0.0.1:8178` | 本地语音转写推理 | 不跑转写时可关 |
| 仿真沙箱 API（`fnb-sim-api`） | `127.0.0.1:8099` | 完全隔离的仿真 API | 是 |
| 仿真沙箱 Postgres（`fnb-sim-postgres`） | `127.0.0.1:5439` | 仿真专用数据库 | 是 |
| 仿真沙箱 MinIO（`fnb-sim-minio`） | `127.0.0.1:9009` / `9010` | 仿真专用对象存储 | 是 |

---

## 2. 后端测试：快速单测 vs. PostgreSQL 集成测试

- **快速单元测试（零外部数据库依赖）**：
  - 在 `<repo-root>/server` 执行 `go test ./...` 默认使用内存仓储与内嵌 SQLite，不需要启动 PostgreSQL 或 Docker。
- **PostgreSQL 集成与验收测试**：
  - `server/Makefile` 中的 `db-create`、`migrate`、`run-db`、`test-db`、`acceptance-*` 默认连接 `DATABASE_URL=postgres://localhost/fnb_dev?sslmode=disable`。
  - 这套本机 PostgreSQL 16（macOS 通过 Homebrew 安装，或通过 `deploy/docker-compose.dev.yml` 启动）**只服务于本机 Go 后端开发与集成测试**，与生产节点及桌面节点启动器的内嵌 SQLite 毫无关系。
  - 在 macOS 上，平时不跑 Postgres 集成测试时可直接 `brew services stop postgresql@16` 停掉并取消开机自启，需要时再 `brew services start postgresql@16` 拉起。

---

## 3. 客户端与多端开发链

- **移动端（`app/`）**：
  - 类型检查与全量单测：`npm run typecheck && npm test`。
  - 真机热重载：通过 Metro 在 `8081` 端口提供 Dev Client bundle。
- **桌面节点启动器（`node-launcher/`）**：
  - 基于 Go + Wails 构建跨平台可执行文件与桌面端（`darwin`、`windows`、`linux`），默认内嵌 SQLite，无需额外装数据库。
- **Pocket Node（`pocket-node-android/`）**：
  - 将同一套 Go 服务端核心与 SQLite 打包进 Android 后台服务，构建 APK 需使用 JDK 17 与 Gradle。

---

## 4. 隔离仿真沙箱（Sim Studio）

Sim Studio（`tools/sim-studio/`）用于在完全隔离的合成世界里演练多角色对话、事件块草稿与记忆演化，绝不触碰任何真实账号或生产节点：

- **硬隔离设计**：独立 Compose 项目（`name: fnb-sim`、独立网络 `fnb-sim-net` 与数据卷 `fnb_sim_pgdata` / `fnb_sim_minio`），强制开启 `FNB_SIM_MODE=true` 且硬关闭 `FNB_PEER_SYNC_ENABLED=false`。
- **常用生命周期命令**：
  ```bash
  node tools/sim-studio/cli.mjs up
  node tools/sim-studio/cli.mjs status
  node tools/sim-studio/cli.mjs down
  ```
- **macOS 容器运行时说明（Colima / Docker Desktop）**：
  - **Colima** 是 macOS 上轻量的开源 Docker 容器运行环境（基于轻量 Linux 虚拟机），默认按需启动、**重启电脑后不会自启**。
  - 当 Colima 或 Docker 停止后，所有 `fnb-sim-*` 容器也会随之停摆，不占后台资源；此时若曾开启指向 `127.0.0.1:8099` 的端口转发脚本，建议一并关闭以免空转。

---

## 5. 公开协议与文档脱敏自检

向 `fnb-open` 提交 PR 前，请先运行公开制品校验与文档脱敏门禁：

```bash
# 校验协议 Schema、合成夹具与一致性测试
python3 tools/validate-public-artifacts.py

# 校验公开文档不含私网 IP、本机绝对路径与敏感密钥
python3 tools/check-public-docs-hygiene.py docs/README.md docs/PUBLIC-DOCS-SANITIZATION-SPEC.md docs/guide
```
