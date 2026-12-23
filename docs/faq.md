# Frequently Asked Questions

> **English** | [中文](./faq.zh-CN.md)
> **Scope**: This FAQ covers product positioning, protocol boundaries, privacy & anti-abuse guardrails, and licensing. For deployment troubleshooting, stuck transcriptions, port conflicts, or worker diagnostics, see [05 · Diagnostics & Common Issues](./guide/05-diagnostics.en.md).

## Is FNB production-ready?

FNB is currently in real-device daily validation across iOS, Android, and Pocket Node (old Android phone server). Cross-platform desktop node installers (macOS / Windows / Linux) and a 1:1 interactive mobile web demo are already publicly available at [fnbapp.net/#downloads](https://www.fnbapp.net/#downloads) and [fnbapp.net/demo](https://www.fnbapp.net/demo/). The public protocol has frozen `v0.1.0-preview.1` and pre-released `object-exchange-v1.0.0-preview.1`, while `v0.2` drafts (`RFC-0005`, `RFC-0006`) are open for review.

## Is FNB a blockchain project?

No. FNB is a local-first personal memory and relationship operating system. It does not require blockchain, tokens, mining, or any Web3 infrastructure. While it uses cryptographic signatures (Ed25519), content addressing (SHA-256), and per-user envelope encryption, none of these depend on a blockchain.

## How is FNB different from a notes app?

Notes apps treat memories as static text. FNB treats memories as structured, source-tracked, relationship-aware domain objects with full audit and AI explainability. Memories carry traceable sources, confidence scores, permission snapshots, and lifecycle states that notes apps do not support—while still offering a human-readable Markdown + YAML frontmatter escape hatch (`RFC-0006`).

## How is FNB different from a CRM?

CRMs are designed for businesses to manage sales pipelines. FNB is designed around sovereign personal and trusted-circle relationships, focusing on verifiable provenance, user-governed connections, and explainable AI assistance—never contact scoring or social credit ratings.

## Can external AI clients (such as desktop AI assistants, coding tools, or local agents) read my FNB node?

Yes—through the scoped, revocable MCP Personal Memory Profile proposed in [RFC-0005](../rfcs/0005-mcp-personal-memory-profile.md). External agents are constrained by capability scope, privacy ceiling, domain filters, a non-bypassable outbound privacy gate (stealth by default for both personal and enterprise confidentiality), and mandatory structured audit logs.

## Can I migrate off a hosted or shared node and delete my data?

Yes. [RFC-0006](../rfcs/0006-portable-personal-memory-bundle.md) defines an owner-scoped Portable Personal Memory Bundle with per-user DEK re-wrapping and cryptographic erasure (crypto-shredding), so you can move to your own NAS, desktop, or Pocket Node with zero vendor lock-in and cryptographic proof that the former host can no longer decrypt your private records.

## Will FNB have a token or cryptocurrency?

No. FNB explicitly forbids financializing relationships or turning FNB Credit into any tradable or speculative asset (see [CONSTITUTION.en.md](../CONSTITUTION.en.md)).

## Will my home node or Pocket Node ever be used for PCDN, crypto mining, or an open public compute/relay pool?

Never. FNB enforces three hard architectural boundaries—**no PCDN, no mining, and no open public compute or relay pools**:

- **No PCDN**: Optional federated P2P seeding is strictly limited to Ed25519-signed official release packages among mutually trusted Gate I peers (500 MiB pool cap, default 2 MiB/s upload cap, no public BT/DHT, toggleable anytime). Large AI models are never seeded over the public internet by default.
- **No mining**: FNB never mines cryptocurrency, runs DePIN yield schemes, or burns home hardware on global consensus. Lightweight `Micro-PoW` (0.2–3s) is used strictly as an anti-spam stamp on untrusted stranger handshakes, mints nothing, and imposes zero PoW tax on trusted peers.
- **No open public compute or relay pools**: Your node serves only you and your explicitly authorized close circle. Plaintext AI compute stays strictly within your own devices, explicitly delegated first-degree trusted workers (zero disk retention, anonymized speaker labels), or your own configured cloud gateway—never untrusted strangers. Encrypted guardian mailboxes never turn home devices into open public relays.

## Can I contribute?

Yes! See [CONTRIBUTING.md](../CONTRIBUTING.md) for guidelines. We welcome documentation, synthetic examples, protocol discussions, conformance implementations, and privacy/security reviews.

## Does FNB use my data for AI training?

Never by default. FNB's permission model strictly separates retrieval from training—authorizing personal search or synthesis never grants consent to train models.

## Can I run FNB fully offline?

Yes. The architecture is local-first: you can run a self-hosted FNB Node on a desktop (zero-Docker SQLite mode), NAS (Docker), or repurposed Android phone (Pocket Node) on your local network with local ASR and local LLMs, with zero mandatory cloud dependency.

## What license does FNB use?

- Documents: CC BY-NC-SA 4.0
- Protocol schemas, conformance fixtures, validation tools, and SDK previews: Apache 2.0
- Official implementation (future public modules): AGPL v3

See [LICENSE](../LICENSE) for the exact path-based license matrix.
