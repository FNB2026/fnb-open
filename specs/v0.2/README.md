# FNB Protocol Schemas v0.2 (Draft / Unfrozen)

> **Stability Notice:** Everything under `specs/v0.2/` is an **unfrozen draft**
> accompanying `RFC-0005` and `RFC-0006`. The frozen `v0.1.0-preview.1`
> schemas, fixtures, and `object-exchange-v1.0.0-preview.1` bytes under
> `specs/v0.1/` and `specs/openapi/` remain completely unchanged.

## Draft Schemas (Unfrozen · Open-Question Review in Progress)

| Schema File | Accompanying RFC | Purpose | Status |
| :--- | :--- | :--- | :--- |
| [`mcp-scoped-grant.schema.json`](./mcp-scoped-grant.schema.json) | [RFC-0005](../../rfcs/0005-mcp-personal-memory-profile.md) | Portable four-dimensional scoped grant metadata (capability, privacy ceiling, domain filter, retrieval vs. training purpose) | Draft |
| [`mcp-tool-audit.schema.json`](./mcp-tool-audit.schema.json) | [RFC-0005](../../rfcs/0005-mcp-personal-memory-profile.md) | Mandatory fail-closed structured audit record for every MCP `tools/call` invocation (strictly excluding token plaintext and blocklist terms) | Draft |
| [`portable-memory-bundle-manifest.schema.json`](./portable-memory-bundle-manifest.schema.json) | [RFC-0006](../../rfcs/0006-portable-personal-memory-bundle.md) | Deterministic integrity manifest for owner-scoped single-actor export and cross-node migration bundles | Draft |
| [`erasure-tombstone.schema.json`](./erasure-tombstone.schema.json) | [RFC-0006](../../rfcs/0006-portable-personal-memory-bundle.md) | Data-minimized cryptographic erasure and migration completion tombstone extending `v0.1` `AuditTombstone` semantics | Draft |
