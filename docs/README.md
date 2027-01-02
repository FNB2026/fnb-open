# FNB Public Documentation Library / FNB 公开文档库

All documents under `fnb-open/docs/` are maintained for external users, self-hosters, and ecosystem developers, and follow the [Public Documentation Sanitization Spec](./PUBLIC-DOCS-SANITIZATION-SPEC.md).

## Operator & Developer Guide (`docs/guide/`)

| # | English | 中文 | Scope / 覆盖范围 |
| :--- | :--- | :--- | :--- |
| **01** | [System Architecture & Component Map](./guide/01-system-architecture.en.md) | [系统全景与组件字典](./guide/01-system-architecture.zh-CN.md) | Core `api`, `im-worker`, `worker`, optional `s3` encrypted replicas, Postgres vs. SQLite |
| **02** | [Self-Hosting & Deployment Guide](./guide/02-self-hosting-deployment.en.md) | [多形态自托管部署指南](./guide/02-self-hosting-deployment.zh-CN.md) | Desktop Launcher, Linux Docker Node, Pocket Node; optional `s3` & `worker` profiles |
| **03** | [Local AI & Compute Workers](./guide/03-compute-and-ai-workers.en.md) | [本地 AI 与分布式算力扩展手册](./guide/03-compute-and-ai-workers.zh-CN.md) | Ollama, ASR engines, `ffmpeg`, launcher probing & SHA-256 reuse, routing policies |
| **04** | [Developer Local Environment & Simulation](./guide/04-developer-local-setup.en.md) | [开发者本地环境与仿真沙箱指南](./guide/04-developer-local-setup.zh-CN.md) | Local Go server + `fnb_dev` Postgres, mobile/desktop dev, isolated Sim Studio sandbox |
| **05** | [Diagnostics & Common Issues](./guide/05-diagnostics.en.md) | [故障诊断与排障手册](./guide/05-diagnostics.zh-CN.md) | Voice transcription retry, stale worker rows, container runtime & port conflicts, health checks |

## Domain Model & Philosophy

- [Architecture Overview](./architecture-overview.md)
- [Flow, Node, and Block](./flow-node-block.md)
- [Relationship Model](./relationship-model.md)
- [Memory Lifecycle](./memory-lifecycle.md)
- [Asset and Memory Source](./asset-and-memory-source.md)
- [Data Sovereignty](./data-sovereignty.md)
- [Local-First, Distributed-Later](./local-first-distributed-later.md)
- [AI Inference & Explanation](./ai-inference-explanation.md)
- [Permission, Audit, and Correction](./permission-audit-correction.md)
- [Non-Goals](./non-goals.md)
- [FAQ (EN)](./faq.md) / [常见问题（中文）](./faq.zh-CN.md)

## Protocol, Governance & Boundaries

- [FNB Constitution (EN)](../CONSTITUTION.en.md) / [FNB 项目宪法（中文）](../CONSTITUTION.md)
- [Open-Source Boundary](./open-source-boundary.md)
- [Protocol Preview Status](./protocol-preview-status.md)
- [Public Docs Manifest (`public-manifest.json`)](./public-manifest.json)
- [Unfrozen v0.2 Draft Schemas (`specs/v0.2/`)](../specs/v0.2/README.md)
- [Digital Continuity & Open Archive Spec (v1 Draft)](../specs/digital-continuity-archive-v1.md)
- [TypeScript Object Exchange SDK (Preview Source)](../sdk/typescript/README.md)
- [Public Documentation Sanitization Spec](./PUBLIC-DOCS-SANITIZATION-SPEC.md)

## TypeScript SDK Preview Design & Review Archive

- [SDK Implementation Status](./typescript-sdk-implementation-status.md)
- [SDK Preview Plan](./typescript-sdk-preview-plan.md) & [Preview Decisions](./typescript-sdk-preview-decisions.md)
- [SDK Release Boundary Plan](./typescript-sdk-release-boundary-plan.md) & [Boundary Decisions](./typescript-sdk-release-boundary-decisions.md)
- [SDK Review Evidence](./typescript-sdk-review-evidence.md) & [Release Runbook](./release/sdk-preview-release-runbook.md)
