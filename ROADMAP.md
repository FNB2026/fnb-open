# FNB Public Roadmap

> **Current Stage Alignment (`2027-01-02`):** `v0.1.0-preview.1` and `object-exchange-v1.0.0-preview.1` remain frozen byte-for-byte while primary engineering validates the V5 tiered event pyramid, local-worker recursive memory derivation, native multi-window Desktop Launcher (Wails v3), CAS physical deduplication, IM full-media & call-recording projection, and dual-track archive import across iOS, Android, desktop, and Pocket Node. Public desktop node launcher downloads and a 1:1 interactive web demo are live at [fnbapp.net](https://www.fnbapp.net/#downloads) and [fnbapp.net/demo](https://www.fnbapp.net/demo/). Unfrozen `v0.2` draft RFCs (`RFC-0005`, `RFC-0006`, `specs/v0.2/`) and the open Digital Continuity Archive v1 specification (`specs/digital-continuity-archive-v1.md`) are open for review without altering any `v0.1` frozen bytes.

## Live Engineering & Self-Hosting Baseline 🟢

These milestones are live across the official release lines (`server v0.3.36`, `node-launcher v0.3.21`, `mobile v1.0.17`, `pocket v0.3.18`) while the full product implementation remains private ahead of Beta readiness:

- [x] Four-line self-hosting editions running the same Go core (`Linux Docker / Postgres`, `Desktop Launcher / Wails v3 + SQLite`, `Pocket Node / Android + SQLite`, and `iOS / Android` clients)
- [x] V5 tiered event pyramid (`block_tier` L0–L3 + orthogonal `significance`) and local-worker recursive derivation with layer-by-layer user confirmation
- [x] Same-node cross-account / cross-room SHA-256 CAS physical deduplication with read-only hard links and throttled overnight two-phase GC
- [x] Dual-track universal import engine (real-time capture + historical chat, photo, and call-recording archives) with OS-specific permission guidance
- [x] IM full-media pipeline, live-to-replay call cards, desktop canvas message bubbles, and archive media/call-recording projection
- [x] Signed update manifests with automatic verified staging, explicit install confirmation, and pre-login update checks
- [x] Layered mobile page navigation, adaptive governance/task surfaces, and isolated shared-memory previews
- [x] Global 17-locale localization across clients, desktop launcher, pocket node, websites, and public README matrix

## Phase 1: Public Manifesto and Domain Model 🟢

- [x] Publish FNB Manifesto (EN + ZH)
- [x] Publish Flow / Node / Block model
- [x] Publish Memory lifecycle model
- [x] Publish Relationship evidence model
- [x] Publish Permission / Audit / Correction model
- [x] Publish synthetic examples

## Phase 2: Protocol Preview 🟡

- [x] Publish JSON Schema v0.1 drafts for the first core domain objects
- [x] Publish end-to-end synthetic protocol chain
- [x] Open initial protocol RFCs for discussion
- [x] Add executable schema and cross-file conformance baseline
- [x] Add positive and negative protocol fixtures
- [x] Complete the first public v0.1 review window (2026-07-13 to 2026-07-26)
- [x] Record the first decisions: accept RFC-0001; move RFC-0002 and RFC-0003
      to Revision
- [x] Complete reviewed revisions and accept RFC-0002 (2026-09-04) and RFC-0003
      (2026-09-19)
- [x] Publish an immutable v0.1 preview tag (`v0.1.0-preview.1`) and a versioned,
      byte-exact SHA-256 schema-digest manifest
- [x] Publish the repository-level conformance runner and the machine-readable
      compatibility-report format
- [x] Publish declaration-only TypeScript protocol bindings generated from the
      frozen schemas (a binding layer, deliberately not an SDK runtime)
- [x] Publish deterministic synthetic fixture worlds reproducible from a scenario
      and a seed, using no real user data
- [x] Publish an implementation adapter contract and a runner command that tests
      a third-party implementation in any language
- [x] Accept RFC-0004 (Protocol Object Exchange Transport Binding, 2026-10-09)
- [x] Provide the accepted RFC-0004 Object Exchange OpenAPI contract and
      `object-exchange-v1.0.0-preview.1` tag with digests in repo
- [x] Publish the OpenAPI preview GitHub Pre-release ([`object-exchange-v1.0.0-preview.1`](https://github.com/FNB2026/fnb-open/releases/tag/object-exchange-v1.0.0-preview.1))
- [x] Implement TypeScript Object Exchange SDK source and release-preparation
      tooling (unpublished)
- [ ] Publish TypeScript SDK preview package after G16 publication authorization
- [ ] Publish Go SDK preview
- [x] Provide a local Object Exchange Mock development tool with synthetic data
- [x] Publish highest-order [FNB Constitution](./CONSTITUTION.md) in `fnb-open`
- [x] Publish bilingual operator & developer guides (`docs/guide/01`–`05`), `docs/public-manifest.json`, and 17-locale README matrix (`docs/i18n/`)
- [x] Draft `v0.2` protocol spearhead skeletons (without altering frozen `v0.1.0-preview.1` bytes): [RFC-0005](./rfcs/0005-mcp-personal-memory-profile.md) (MCP Personal Memory Profile), [RFC-0006](./rfcs/0006-portable-personal-memory-bundle.md) (Portable Personal Memory Bundle & Cryptographic Erasure), and [Digital Continuity Archive v1](./specs/digital-continuity-archive-v1.md)
- [ ] Add `v0.2` black-box conformance fixtures for RFC-0005 and RFC-0006

### Post-Field-Validation Protocol Track (`v0.3+`, Decoupled from Phase 2 Closure)

- [ ] Advance next-stage protocol RFCs after field validation: Gate I Sovereign Identity & `SignedEndpointRecord` (RFC-0007), Signed Update Manifest (RFC-0008), Gate F Federation & Blind Mailbox (RFC-0009), Device-Signed Hash DAG / `ModerationLabel` / Micro-PoW (RFC-0010)

## Phase 3: MCP & Plugin Ecosystem Preview 📋

FNB prioritizes **node-native MCP + Scoped Token** as the minimal viable external ecosystem boundary before introducing a general plugin runtime or marketplace.

### MCP Ecosystem Track (Active First)
- [x] Draft [RFC-0005](./rfcs/0005-mcp-personal-memory-profile.md) and `specs/v0.2/` MCP scoped-grant & tool-audit schemas
- [ ] Publish MCP black-box conformance fixtures & reference external-agent integration examples

### Plugin Track (Deferred — Composable Capabilities First)
- [ ] Define plugin manifest standard
- [ ] Define plugin permission model
- [ ] Define local-first plugin guidelines
- [ ] Publish starter plugins with synthetic data

## Phase 4: Selective Engineering Source Release 📋

- [ ] Open selected domain packages
- [ ] Open synthetic importer
- [ ] Open public mobile shell
- [ ] Open public web demo

## Phase 5: Full Source Release Evaluation 📋

Full official implementation will be evaluated after:
- Beta readiness with real users
- Privacy review completion
- Security review completion
- Community governance maturity

---

*This roadmap is a living document. Milestones may be reprioritized based on community feedback and project needs.*
