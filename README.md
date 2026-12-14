# FNB Open

[![Official site](https://img.shields.io/badge/site-fnbapp.net-111315)](https://www.fnbapp.net/)
[![Protocol status](https://img.shields.io/badge/protocol-v0.1.0--preview.1-D9532F)](./docs/protocol-preview-status.md)
[![Repository Hygiene](https://github.com/FNB2026/fnb-open/actions/workflows/repository-hygiene.yml/badge.svg)](https://github.com/FNB2026/fnb-open/actions/workflows/repository-hygiene.yml)

<p align="center">
  <b>English</b> | <a href="#中文">中文</a>
</p>

---

FNB is developing a **local-first relationship and memory operating system for the
post-platform AI era**.

Its design centers on relationships governed by their participants, memories with
traceable sources, and AI inferences that people can review and correct.

This repository contains the public manifesto, domain model, protocol artifacts, synthetic examples, and community governance documents.

**The official product is in development and validation.** Its implementation remains private until the security, privacy, and beta readiness gates are complete. Public protocol evidence is available in the [preview status and verification notes](./docs/protocol-preview-status.md).

> **Current stage:** Primary engineering is focused on real-device daily validation on iOS and Android. The cross-platform desktop node launcher (macOS / Windows / Linux) has opened public downloads at v0.3.6 via [fnbapp.net](https://www.fnbapp.net/#downloads); mobile clients remain in real-device validation. The public protocol stays frozen at `v0.1.0-preview.1` without expanding new protocol surfaces until field validation settles.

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
- Not the "next WeChat" or "next Notion"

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
- [FNB Constitution](./CONSTITUTION.md) (highest-order immutable principles) and [Manifesto](./MANIFESTO.en.md)
- Public desktop downloads: [FNB Node Launcher v0.3.6](https://www.fnbapp.net/#downloads) (macOS / Windows / Linux) & [Interactive Web Demo](https://www.fnbapp.net/demo/)
- Domain model documentation
- Protocol RFCs (RFC-0001~0004 Accepted; [RFC-0005](./rfcs/0005-mcp-personal-memory-profile.md) & [RFC-0006](./rfcs/0006-portable-personal-memory-bundle.md) `v0.2` Draft skeletons)
- JSON Schema v0.1, frozen at the immutable `v0.1.0-preview.1` tag
- Byte-exact SHA-256 schema digest manifest for that frozen release
- HTTP Object Exchange OpenAPI contract (`specs/openapi/object-exchange`)
- Protocol-level TypeScript SDK source (`sdk/typescript`, release preparation in progress — not yet published to npm)
- End-to-end and additional synthetic protocol examples
- Executable v0.1 conformance fixtures and CI validation
- Independent conformance runner and compatibility-report format
- Generated declaration-only TypeScript protocol bindings
- Deterministic synthetic fixture worlds reproducible from a scenario and a seed
- Third-party implementation conformance through adapter contract 1.0
- Community governance

### Planned Public Later (Phase 2+)
- Additional JSON Schema definitions and conformance rules
- Published TypeScript SDK package (source in repo, pending release authorization)
- Go SDK
- Mock server
- Plugin starter
- Next-stage protocol RFCs (e.g. peer sync and multi-party boundary models, after field validation)

### Not Public Before Beta Readiness
- Official backend implementation
- Official mobile app implementation
- Official web console implementation
- Authentication internals
- Worker credential internals
- Production storage and ledger logic
- Real user data pipelines
- Real deployment scripts

### Never Public
- Real user data
- Real chat logs, photos, audio recordings
- Real relationship graphs
- Private keys or production secrets
- Private infrastructure topology

## Roadmap

| Phase | Focus | Status |
|-------|-------|--------|
| Phase 1 | Public manifesto and domain model | 🟢 Now |
| Phase 2 | Protocol schemas and SDK preview | 🟡 In progress |
| Phase 3 | Selective engineering modules | 📋 Future |
| Phase 4 | Full source-code release evaluation after beta | 📋 Future |

## Contact / 联系我们

- **Website / 官网**: [www.fnbapp.net](https://www.fnbapp.net/)
- **Discussions / 社区讨论**: [GitHub Discussions](https://github.com/FNB2026/fnb-open/discussions) — philosophical discussions, protocol proposals, Q&A
- **Issues / 问题反馈**: [GitHub Issues](https://github.com/FNB2026/fnb-open/issues) — bug reports, documentation issues
- **Security / 安全报告**: See [SECURITY.md](./SECURITY.md) — report vulnerabilities privately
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

<h2 id="中文">中文</h2>

<p align="center">
  <a href="#fnb-open">English</a> | <b>中文</b>
</p>

# FNB Open

FNB 正在探索**面向后平台 AI 时代的本地优先关系与记忆操作系统**。

设计聚焦于由参与者治理的关系、有来源的记忆，以及可由人审阅和修正的 AI 推断。

本仓库包含公开发布的宣言、领域模型、协议制品、合成样本和社区治理文档。

**官方产品仍在研发与验证中。** 官方产品实现保持私有，直到安全、隐私和 Beta 就绪门禁全部通过。公开协议证据见[预览状态与验证说明](./docs/protocol-preview-status.md)。

> **当前阶段**：研发重心聚焦于双端真机（iOS / Android）日常自用闭环；跨平台桌面节点启动器（Mac / Windows / Linux）已通过 [fnbapp.net](https://www.fnbapp.net/#downloads) 开放 v0.3.6 公开下载，移动端仍处于真机验证阶段。公开协议保持 `v0.1.0-preview.1` 冻结，暂不扩张新协议面。

---

## FNB 是什么

FNB 相信：

- **用户拥有自己的数据** — 而非平台或 AI 模型
- **每一次 AI 推断都应有证据** — 不做黑箱式的关系决策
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
- 不是"下一个微信"或"下一个 Notion"

## 核心概念

| 概念 | 说明 |
|------|------|
| **Flow（流）** | 事件流 / 运行时 — 持续流动的人生 |
| **Node（节点）** | 角色、实体、消息或计算单元 — 流中的稳定对象 |
| **Block（块）** | 聚合状态、知识块或资产块 — 从流中结构化产出 |
| **Memory（记忆）** | 具有来源、评分、生命周期和可见性的一等对象 |
| **Asset（资产）** | 文件、图片、音频或变体 — 统一媒体基础设施 |
| **Event（事件）** | 仅追加的操作日志 — 审计真相的来源 |
| **Relationship（关系）** | 有证据支撑、用户治理的角色间连接 |
| **Permission（权限）** | 具有所有权和策略的细粒度访问控制矩阵 |
| **Audit（审计）** | 不可篡改的数据访问和变更记录 |
| **Correction（纠正）** | 用户控制的 PATCH 操作，支持完全撤销/编辑 |
| **AIInference（AI 推断）** | 每一次模型判断的结构化记录 |
| **Explanation（解释）** | 每一次 AI 决策的人类可读理据 |

## 当前公开边界

### 现已公开
- [《FNB 项目宪法》](./CONSTITUTION.md)（最高位阶不可变原则）与[《FNB 宣言》](./MANIFESTO.zh-CN.md)
- 公开下载：[FNB Node Launcher v0.3.6](https://www.fnbapp.net/#downloads)（macOS / Windows / Linux）与[在线交互体验](https://www.fnbapp.net/demo/)
- 领域模型文档
- 协议 RFC（RFC-0001~0004 已接受；[RFC-0005](./rfcs/0005-mcp-personal-memory-profile.md) 与 [RFC-0006](./rfcs/0006-portable-personal-memory-bundle.md) `v0.2` 草案骨架）
- JSON Schema v0.1，已冻结于不可变标签 `v0.1.0-preview.1`
- 该冻结版本的逐字节 SHA-256 schema 摘要清单
- HTTP 对象交换 OpenAPI 契约预览（`specs/openapi/object-exchange`）
- 协议级 TypeScript SDK 源码（`sdk/typescript`，处于发布准备阶段，尚未公开发版）
- 端到端及其他合成协议示例
- 可执行的 v0.1 一致性夹具与 CI 校验
- 独立一致性运行器与兼容性报告格式
- 由协议生成的、仅含声明的 TypeScript 类型绑定
- 可由「场景 + seed」复现的确定性合成测试世界
- 通过 adapter contract 1.0 验证第三方实现的一致性
- 社区治理

### 计划后续公开（Phase 2+）
- 更多 JSON Schema 定义与一致性规则
- TypeScript SDK 正式预览发版（源码已在仓内，待授权发布）
- Go SDK
- Mock 服务器
- 插件启动模板
- 下一阶段协议 RFC（例如多节点同步与多边关系边界模型，待真机自用稳定后推进）

### Beta 就绪前不公开
- 官方后端实现
- 官方移动端应用
- 官方 Web 控制台
- 认证内部实现
- Worker 凭据内部实现
- 生产存储和账本逻辑
- 真实用户数据流水线
- 真实部署脚本

### 永不公开
- 真实用户数据
- 真实聊天记录、照片、录音
- 真实关系图谱
- 私钥或生产密钥
- 私有基础设施拓扑

## 路线图

| 阶段 | 目标 | 状态 |
|------|------|------|
| Phase 1 | 公开发布宣言和领域模型 | 🟢 当前 |
| Phase 2 | 协议规范和 SDK 预览 | 🟡 进行中 |
| Phase 3 | 选择性开放工程模块 | 📋 未来 |
| Phase 4 | Beta 后评估完整源码开放 | 📋 未来 |

## 联系我们

- **社区讨论**: [GitHub Discussions](https://github.com/FNB2026/fnb-open/discussions) — 哲学讨论、协议提案、问答
- **问题反馈**: [GitHub Issues](https://github.com/FNB2026/fnb-open/issues) — Bug 报告、文档问题
- **安全报告**: 参见 [SECURITY.md](./SECURITY.md) — 私密提交漏洞
- **维护者**: [FNB2026 on GitHub](https://github.com/FNB2026)

## 许可证

- **文档**: CC BY-NC-SA 4.0
- **协议 Schema、一致性夹具与校验工具**: Apache 2.0

具体适用范围和完整许可证文本见 [LICENSE](./LICENSE)。

---

**FNB 尚未完成。它正在开放构建，一个有原则的决策接一个决策。**
