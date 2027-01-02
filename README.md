# FNB Open

[![Official site](https://img.shields.io/badge/site-fnbapp.net-111315)](https://www.fnbapp.net/)
[![Protocol status](https://img.shields.io/badge/protocol-v0.1.0--preview.1-D9532F)](./docs/protocol-preview-status.md)
[![Repository Hygiene](https://github.com/FNB2026/fnb-open/actions/workflows/repository-hygiene.yml/badge.svg)](https://github.com/FNB2026/fnb-open/actions/workflows/repository-hygiene.yml)

<p align="center">
  <b>English</b> | <a href="#fnb-open-中文">简体中文</a> | <a href="./docs/i18n/README.zh-Hant.md">繁體中文</a> | <a href="./docs/i18n/README.ja.md">日本語</a> | <a href="./docs/i18n/README.ko.md">한국어</a> | <a href="./docs/i18n/README.de.md">Deutsch</a> | <a href="./docs/i18n/README.fr.md">Français</a> | <a href="./docs/i18n/README.es.md">Español</a> | <a href="./docs/i18n/README.ru.md">Русский</a><br />
  <a href="./docs/i18n/README.hi.md">हिन्दी</a> | <a href="./docs/i18n/README.my.md">မြန်မာဘာသာ</a> | <a href="./docs/i18n/README.vi.md">Tiếng Việt</a> | <a href="./docs/i18n/README.th.md">ภาษาไทย</a> | <a href="./docs/i18n/README.id.md">Bahasa Indonesia</a> | <a href="./docs/i18n/README.ar.md">العربية</a> | <a href="./docs/i18n/README.fa.md">فارسی</a> | <a href="./docs/i18n/README.he.md">עברית</a>
</p>

---

FNB is developing a **local-first relationship and memory operating system for the
post-platform AI era**.

Its design centers on relationships governed by their participants, memories with
traceable sources, and AI inferences that people can review and correct.

Rather than leaving personal knowledge trapped in static files or handing chat context over to opaque cloud assistants, your local FNB node keeps memory alive—enforcing your privacy boundaries locally while collaborating with external AI agents, MCP clients, CLIs, and cloud models on your terms.

This repository contains the public manifesto, domain model, protocol artifacts, synthetic examples, and community governance documents.

**The official product is in development and validation.** Its implementation remains private until the security, privacy, and beta readiness gates are complete. Public protocol evidence is available in the [preview status and verification notes](./docs/protocol-preview-status.md).

> **Current stage:** Primary engineering is validating the V5 tiered memory & local-worker recursive derivation loop, native multi-window Desktop Launcher (Wails v3), cross-account CAS physical deduplication, and dual-track archive import across iOS, Android, desktop, and Pocket Node. Public desktop downloads (macOS / Windows / Linux) and a 1:1 interactive mobile web demo are live at [fnbapp.net/#downloads](https://www.fnbapp.net/#downloads) and [fnbapp.net/demo](https://www.fnbapp.net/demo/). The frozen `v0.1.0-preview.1` schemas and `object-exchange-v1.0.0-preview.1` contract remain byte-exact and unchanged, while unfrozen `v0.2` draft discussions (`RFC-0005`, `RFC-0006`, `specs/v0.2/`) are open for review.

---

## What is FNB?

FNB is built on the belief that:

- **Users own their data** — not platforms, not AI models
- **Every AI inference should have evidence** — no black-box relationship decisions
- **Every relationship should be user-governed** — not algorithm-defined
- **Every memory should have a source** — traceable, verifiable, auditable
- **Every correction should be preserved** — users can confirm, reject, or rewrite
- **Local-first, cloud optional** — your data lives on your device

## What FNB is Not

- Not a traditional social feed or content platform
- Not a generic notes or journaling app
- Not a CRM
- Not a blockchain speculation project
- Not a data-harvesting AI assistant
- Not a clone of any existing messenger or cloud workspace

## Core Concepts

| Concept | Description |
|---------|-------------|
| **Flow** | Event stream / runtime — the continuous flow of life |
| **Node** | Actor, entity, message, or compute unit — stable objects in the flow |
| **Block** | Aggregated state, knowledge block, or asset block — structured from flow |
| **Memory** | First-class domain object with source, score, lifecycle, and visibility |
| **Asset** | File, image, audio, or variant — unified media infrastructure |
| **Event** | Append-only operation log — the source of audit truth |
| **Relationship** | Evidence-backed, user-governed connections between actors |
| **Permission** | Granular access control matrix with ownership and policy |
| **Audit** | Immutable trail of data access and mutation |
| **Correction** | User-controlled PATCH with full undo/redact support |
| **AIInference** | Structured record of every model judgment |
| **Explanation** | Human-readable rationale for every AI decision |

## Current Public Boundary

### Public Now
- [FNB Constitution](./CONSTITUTION.en.md) ([中文](./CONSTITUTION.md)) and [Manifesto](./MANIFESTO.en.md) ([中文](./MANIFESTO.zh-CN.md))
- Public desktop downloads: [FNB Node Launcher](https://www.fnbapp.net/#downloads) (macOS / Windows / Linux) & [Interactive Web Demo](https://www.fnbapp.net/demo/)
- Domain model, self-hosting, and operator guides (`docs/`)
- Accepted Protocol RFCs (`RFC-0001~0004`), unfrozen `v0.2` Drafts ([RFC-0005](./rfcs/0005-mcp-personal-memory-profile.md), [RFC-0006](./rfcs/0006-portable-personal-memory-bundle.md), [`specs/v0.2/`](./specs/v0.2/README.md)), and the open [Digital Continuity Archive v1 Spec](./specs/digital-continuity-archive-v1.md)
- JSON Schema v0.1, frozen at the immutable `v0.1.0-preview.1` tag with byte-exact SHA-256 digest manifest
- HTTP Object Exchange OpenAPI contract (`specs/openapi/object-exchange/v1/`) and [GitHub Pre-release `object-exchange-v1.0.0-preview.1`](https://github.com/FNB2026/fnb-open/releases/tag/object-exchange-v1.0.0-preview.1)
- Local synthetic Object Exchange Mock tool (`tools/object-exchange-mock.py`)
- Protocol-level TypeScript SDK source (`sdk/typescript/`, release preparation in progress — not yet published to npm)
- Executable v0.1 conformance fixtures, independent conformance runner, compatibility-report format, generated TypeScript protocol bindings, and third-party adapter contract 1.0
- Deterministic synthetic fixture worlds reproducible from a scenario and a seed
- Community governance

### Planned Public Later (Phase 2+ / v0.3+ Track)
- `v0.2` black-box conformance fixtures for RFC-0005 and RFC-0006
- Published TypeScript SDK preview package (source in repo, pending G16 publication authorization)
- Go SDK preview
- MCP client integration examples & (on-demand, post-MCP) plugin starter templates
- Post-field-validation protocol RFCs (`v0.3+` track, decoupled from Phase 2 closure): Gate I sovereign identity & `SignedEndpointRecord`, signed update manifests, Gate F federation & blind mailbox

### Not Public Before Beta Readiness
- Official backend, mobile app, and web console implementations
- Authentication internals and worker credential internals
- Production storage and ledger logic
- Real user data pipelines and private deployment scripts

### Never Public
- Real user data (chat logs, photos, audio recordings, relationship graphs)
- Private keys or production secrets
- Private infrastructure topology

## Roadmap

### Current Release & Engineering Baseline (`2027-01-02`)

| Track | Latest Baseline | Landed Highlights |
|-------|-----------------|-------------------|
| **Home Node Server** | `server v0.3.36` | V5 tiered event pyramid (`L0→L3`) & local-worker recursive derivation, same-node SHA-256 CAS deduplication, PG v68 hash index, IM full-media & call-recording projection |
| **Desktop Launcher** | `node-launcher v0.3.21` | Wails v3 native multi-window console, QR onboarding & passwordless sign-in, dual-track import center, verified auto-update staging with user-confirmed install |
| **Mobile App** | `mobile v1.0.17` | iOS / Android local-first client, layered page navigation & adaptive sheets, call replay, V5 review workbench, 17-locale UI |
| **Pocket Node** | `pocket v0.3.18` | Dual-ABI Android always-on personal node with embedded SQLite, offline ASR, battery/thermal guards and full core API parity |

### Open-Source & Protocol Roadmap

Full milestone checklist: [ROADMAP.md](./ROADMAP.md)

| Phase | Focus | Status |
|-------|-------|--------|
| Phase 1 | Public constitution, manifesto, domain model & synthetic examples | ✅ Complete |
| Phase 2 | Protocol schemas (`v0.1` frozen, `object-exchange` pre-released, `v0.2` drafts & fixtures), bilingual guides, 17-locale docs & SDK preview | 🟡 In progress |
| Phase 3 | MCP ecosystem preview (active first) & on-demand plugin guidelines (deferred) | 📋 Planned |
| Phase 4 | Selective engineering source release (domain packages, synthetic importer, public shells) | 📋 Planned |
| Phase 5 | Full source-release evaluation after beta, privacy, security & governance gates | 📋 Future |

## Contact / 联系我们

- **Website / 官网**: [www.fnbapp.net](https://www.fnbapp.net/)
- **Discussions / 社区讨论**: [GitHub Discussions](https://github.com/FNB2026/fnb-open/discussions) — philosophical discussions, protocol proposals, Q&A
- **Issues / 问题反馈**: [GitHub Issues](https://github.com/FNB2026/fnb-open/issues) — bug reports, documentation issues
- **Security / 安全报告**: `security@fnbapp.net` or GitHub Security Advisories — see [SECURITY.md](./SECURITY.md)
- **Email / 联系邮箱**: `yao@fnbapp.net`
- **Maintainer / 维护者**: [FNB2026 on GitHub](https://github.com/FNB2026)

## License / 许可证

- **Documents**: CC BY-NC-SA 4.0
- **Protocol schemas, conformance fixtures, and validation tools**: Apache 2.0

See [LICENSE](./LICENSE) for the exact path-based license matrix and the bundled
full license texts.

---

**FNB is not finished. It is being built in the open, one principled decision at a time.**

---

## FNB Open 中文

<p align="center">
  <a href="#fnb-open">English</a> | <b>简体中文</b> | <a href="./docs/i18n/README.zh-Hant.md">繁體中文</a> | <a href="./docs/i18n/README.ja.md">日本語</a> | <a href="./docs/i18n/README.ko.md">한국어</a> | <a href="./docs/i18n/README.de.md">Deutsch</a> | <a href="./docs/i18n/README.fr.md">Français</a> | <a href="./docs/i18n/README.es.md">Español</a> | <a href="./docs/i18n/README.ru.md">Русский</a><br />
  <a href="./docs/i18n/README.hi.md">हिन्दी</a> | <a href="./docs/i18n/README.my.md">မြန်မာဘာသာ</a> | <a href="./docs/i18n/README.vi.md">Tiếng Việt</a> | <a href="./docs/i18n/README.th.md">ภาษาไทย</a> | <a href="./docs/i18n/README.id.md">Bahasa Indonesia</a> | <a href="./docs/i18n/README.ar.md">العربية</a> | <a href="./docs/i18n/README.fa.md">فارسی</a> | <a href="./docs/i18n/README.he.md">עברית</a>
</p>

FNB 正在构建**面向后平台 AI 时代的本地优先关系与记忆操作系统**；在底层开放协议维度，它定义了一块以个体为主权边界的**个人主权计算平台（Personal Sovereign Computing Platform）**。

设计聚焦于由参与者治理的关系、可溯源的记忆，以及可由人审阅和修正的 AI 推断。

它不把个人知识困在静态文件夹里，也不把聊天上下文交给黑箱云端助手；而是让本地节点持续消化日常对话与记录，由本机记住并执行主人的隐私边界，再按需通过开放协议与外部 Agent、MCP、CLI 及云端大模型安全协作。

本仓库包含公开发布的项目宪法、宣言、领域模型、协议规范、一致性校验工具、合成样本和社区治理文档。

**官方产品仍在真机验证中。** 官方产品实现保持私有，直到安全、隐私和 Beta 就绪门禁全部通过。公开协议验证记录见[预览状态与验证说明](./docs/protocol-preview-status.md)。

> **当前阶段**：研发重心聚焦于 V5 三层事件金字塔与本地 Worker 递归记忆推导闭环、Wails v3 原生多窗口桌面启动器、同节点 CAS 物理去重与双轨制通用导入引擎在 iOS、Android、桌面端及 Pocket Node 上的真机验证；跨平台桌面节点启动器（macOS / Windows / Linux）与 1:1 移动客户端在线体验已开放至 [fnbapp.net/#downloads](https://www.fnbapp.net/#downloads) 与 [fnbapp.net/demo](https://www.fnbapp.net/demo/)。已冻结的 `v0.1.0-preview.1` 与 `object-exchange-v1.0.0-preview.1` 协议字节保持完全不变，同时在 `specs/v0.2/` 开启了非冻结 `v0.2` 草案讨论（`RFC-0005`、`RFC-0006`）。

---

## FNB 是什么

FNB 相信：

- **用户拥有自己的数据** — 而非平台或 AI 模型
- **每一次 AI 推断都应有原始依据** — 不做黑箱式的关系决策
- **每一段关系都应由用户治理** — 而非由算法定义
- **每一份记忆都应可追溯来源** — 可追踪、可验证、可审计
- **每一次纠正都应被保留** — 用户可以确认、拒绝或重写
- **本地优先，云端可选** — 你的数据存在于你的设备上

## FNB 不是

- 不是传统信息流或内容平台
- 不是通用笔记或日记应用
- 不是 CRM
- 不是区块链投机项目
- 不是数据收割型 AI 助手
- 不是现有即时通讯软件或云端笔记工具的复制品

## 核心概念

| 概念 | 说明 |
|------|------|
| **Flow（流）** | 事件流 / 运行时 — 持续流动的人生 |
| **Node（节点）** | 角色、实体、消息或计算单元 — 流中的稳定对象 |
| **Block（块）** | 聚合状态、知识块或资产块 — 从流中结构化产出 |
| **Memory（记忆）** | 具有来源、评分、生命周期和可见性的一等对象 |
| **Asset（资产）** | 文件、图片、音频或变体 — 统一媒体基础设施 |
| **Event（事件）** | 仅追加的操作日志 — 审计真相的来源 |
| **Relationship（关系）** | 有原始依据支撑、用户治理的角色间连接 |
| **Permission（权限）** | 具有所有权和策略的细粒度访问控制矩阵 |
| **Audit（审计）** | 不可篡改的数据访问和变更记录 |
| **Correction（纠正）** | 用户控制的 PATCH 操作，支持完全撤销/编辑 |
| **AIInference（AI 推断）** | 每一次模型判断的结构化记录 |
| **Explanation（解释）** | 每一次 AI 决策的人类可读理据 |

## 当前公开边界

### 现已公开
- [《FNB 项目宪法》](./CONSTITUTION.md)（[English](./CONSTITUTION.en.md)）与[《FNB 宣言》](./MANIFESTO.zh-CN.md)（[English](./MANIFESTO.en.md)）
- 公开下载：[FNB Node Launcher](https://www.fnbapp.net/#downloads)（macOS / Windows / Linux）与[在线交互体验](https://www.fnbapp.net/demo/)
- 领域模型、自托管部署与开发者指南（`docs/`）
- 已接受协议 RFC（`RFC-0001~0004`）、非冻结 `v0.2` 草案（[RFC-0005](./rfcs/0005-mcp-personal-memory-profile.md)、[RFC-0006](./rfcs/0006-portable-personal-memory-bundle.md)、[`specs/v0.2/`](./specs/v0.2/README.md)）与开放[数字延续档案规范 v1](./specs/digital-continuity-archive-v1.md)
- JSON Schema v0.1，已冻结于不可变标签 `v0.1.0-preview.1` 及逐字节 SHA-256 摘要清单
- HTTP 对象交换 OpenAPI 契约（`specs/openapi/object-exchange/v1/`）与 [GitHub 预发行版 `object-exchange-v1.0.0-preview.1`](https://github.com/FNB2026/fnb-open/releases/tag/object-exchange-v1.0.0-preview.1)
- 本地对象交换合成数据 Mock 工具（`tools/object-exchange-mock.py`）
- 协议级 TypeScript SDK 源码（`sdk/typescript/`，处于发布准备阶段，尚未公开发版至 npm）
- 可执行的 v0.1 一致性夹具、独立一致性运行器、兼容性报告格式、纯声明 TypeScript 绑定与 adapter contract 1.0
- 可由「场景 + seed」复现的确定性合成测试世界
- 社区治理文档

### 计划后续公开（Phase 2+ / v0.3+ 轨道）
- RFC-0005 与 RFC-0006 对应的 `v0.2` 黑盒一致性夹具
- TypeScript SDK 正式预览发版（源码已在仓内，待 G16 授权发布）
- Go SDK 预览版
- MCP 外部接入示例与按需插件启动模板（优先推进 MCP，插件体系按需后置）
- 真机实证沉淀后的下一阶段协议 RFC（独立于 Phase 2 收口，归入 `v0.3+` 轨道：Gate I 主权身份与 `SignedEndpointRecord`、签名更新清单、Gate F 跨主权联邦与盲信箱）

### Beta 就绪前不公开
- 官方后端、移动端应用与 Web 控制台实现
- 认证内部实现与 Worker 凭据内部实现
- 生产存储和账本逻辑
- 真实用户数据流水线与私有部署脚本

### 永不公开
- 真实用户数据（聊天记录、照片、录音、关系图谱）
- 私钥或生产密钥
- 私有基础设施拓扑

## 路线图

### 当前四线发行与工程实证基线（`2027-01-02`）

| 产线 | 最新基线 | 已落地核心能力 |
|------|----------|----------------|
| **主节点服务端** | `server v0.3.36` | V5 三层事件金字塔（`L0→L3`）与本地 Worker 递归推导、同节点 SHA-256 CAS 物理去重、PG v68 哈希索引、IM 全媒体与归档录音投影 |
| **桌面节点启动器** | `node-launcher v0.3.21` | Wails v3 原生多窗口控制台、首主一码合一配对与扫码免密登录、双轨制通用导入中心、自动校验暂存并确认安装更新 |
| **移动客户端** | `mobile v1.0.17` | iOS / Android 本地优先客户端、分层页面导航与自适应抽屉、通话同卡回放、V5 整理工作台、17 语种全球本地化 |
| **Pocket Node** | `pocket v0.3.18` | 双 ABI 旧 Android 手机常驻个人节点（内嵌 SQLite、离线语音转写与电池/温度守护），与主节点保持同一套核心 API 语义 |

### 开源协议与生态路线图

完整里程碑勾选清单见 [ROADMAP.md](./ROADMAP.md)。

| 阶段 | 目标 | 状态 |
|------|------|------|
| Phase 1 | 公开发布宪法、宣言、领域模型与合成样本 | ✅ 已完成 |
| Phase 2 | 协议规范（`v0.1` 冻结、`object-exchange` 预发布、`v0.2` 草案与夹具）、中英文运维指南、17 语种文档与 SDK 预览 | 🟡 进行中 |
| Phase 3 | MCP 生态预览（优先推进）与按需插件规范（策略后置） | 📋 规划中 |
| Phase 4 | 选择性开放工程源码（领域包、合成导入器、公开客户端壳层） | 📋 规划中 |
| Phase 5 | 完成 Beta、隐私、安全与治理门禁后的全面源码开放评估 | 📋 未来 |

## 联系我们

- **官方网站**: [www.fnbapp.net](https://www.fnbapp.net/)
- **社区讨论**: [GitHub Discussions](https://github.com/FNB2026/fnb-open/discussions) — 哲学讨论、协议提案、问答
- **问题反馈**: [GitHub Issues](https://github.com/FNB2026/fnb-open/issues) — Bug 报告、文档问题
- **安全报告**: `security@fnbapp.net` 或 GitHub Security Advisories — 参见 [SECURITY.md](./SECURITY.md)
- **联系邮箱**: `yao@fnbapp.net`
- **维护者**: [FNB2026 on GitHub](https://github.com/FNB2026)

## 许可证

- **文档**: CC BY-NC-SA 4.0
- **协议 Schema、一致性夹具与校验工具**: Apache 2.0

具体适用范围和完整许可证文本见 [LICENSE](./LICENSE)。

---

**FNB 尚未完成。它正在开放构建，一个有原则的决策接一个决策。**
