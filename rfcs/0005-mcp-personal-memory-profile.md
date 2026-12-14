# RFC-0005: FNB MCP Personal Memory Profile and Scoped Permission Contract

## Status

Draft — Initial skeleton prepared 2026-12-14 for `v0.2` public protocol
discussion. Does not modify the frozen `v0.1.0-preview.1` schemas, fixtures,
or `object-exchange-v1.0.0-preview.1` wire bytes.

## Summary

Define an implementation-neutral **Model Context Protocol (MCP) Personal Memory
Profile** for FNB-compatible nodes. This RFC specifies:

1. A minimal, interoperable set of MCP tools for external AI assistants and
   personal agents to query personal memories and confirmed blocks, plus a
   staged proposal-only writeback boundary;
2. A portable, scoped authorization contract grounded in `PermissionSnapshot`
   (RFC-0003) that constrains access by **domain/relationship scope**,
   **privacy ceiling**, **time window**, and **retrieval vs. training purpose**;
3. A non-bypassable **outbound privacy gate** (blocklist / sensitive-content
   redaction) and **mandatory structured audit record** for every tool
   invocation.

## Motivation

The Model Context Protocol (MCP) has standardized how AI agents invoke external
tools, yet no open, sovereign standard defines how an agent reads from—or
proposes cognitive updates back to—an individual's long-term personal memory
and relationship graph without surrendering data custody to a closed cloud.

Without a portable personal memory profile:

- External AI tools either demand broad, all-or-nothing vault access or lock
  user context inside vendor-proprietary cloud memory silos;
- Privacy boundaries (such as never-leave-node blocklists, relationship-circle
  isolation, and retrieval-only vs. model-training authorization) cannot be
  enforced consistently across heterogeneous clients and self-hosted nodes;
- Third-party node implementations, NAS packages, and DIY agent adapters lack a
  conformance-testable contract for Layer 2 ecosystem interoperability.

## Design

### 1. Scope and Protocol Boundary

This RFC specifies **protocol-level MCP semantics** over MCP Streamable HTTP
(JSON-RPC 2.0) or equivalent MCP transports.

- Implementations MUST keep authentication internals (token issuance UI,
  storage engine, session tables, and private product APIs) outside this
  profile.
- Conformance is evaluated strictly at the MCP JSON-RPC boundary, scoped
  capability behavior, outbound filtering guarantees, and auditability
  invariants.
- Scoped credentials issued for this profile MUST be isolated to the MCP
  profile surface and MUST NOT grant access to administrative, peer-sync,
  worker-lease, or full owner account-management endpoints.

### 2. Core Scoped Authorization Model

Every MCP caller operates under an explicit, revocable **Scoped Grant** owned
by a single `Actor` (the sovereign user). Before serving any request, a node
MUST evaluate current authority (consistent with RFC-0003) across four
orthogonal dimensions:

| Dimension | Portable Semantics | Default (Fail-Closed) |
| :--- | :--- | :--- |
| **Capability Scope** | `mcp:read` (read-only retrieval); `mcp:propose` (staged candidate proposals); `mcp:write_scoped` (explicit opt-in, strictly bounded sandboxed writes—never mutating raw human facts, relationships, or confirmed Blocks) | `mcp:read` only |
| **Privacy Ceiling** | Maximum permitted sensitivity tier (`public`, `normal`, `private`, `sensitive`) | `normal` |
| **Domain / Circle Filter** | Optional allowlist of relationship circles, tags, or block/topic scopes | Explicit opt-in per grant |
| **Usage Purpose** | Strictly separates `retrieval` (in-context reasoning) from `training` (model weight adaptation) | `retrieval` only (`training` forbidden unless separately authorized) |
| **Redaction Disclosure** | `stealth` (omit withheld items silently—no count leaked to caller, enterprise & high-privacy default) or `count_only` (optional opt-in for trusted local/developer agents to expose aggregate `filtered_count`) | `stealth` (zero existence signal) |

- Grants MUST be independently revocable without rotating the user's root
  identity.
- Revoking a grant MUST immediately reject subsequent calls; previously
  generated derived objects remain governed by RFC-0002 and RFC-0003
  invalidation semantics.
- Unavailable, invisible, or out-of-scope objects MUST be indistinguishable from
  non-existent objects (no cross-actor or out-of-scope existence oracle).

### 3. Standardized Tool Surface

#### 3.1 Phase 1 Required Read-Only Tools (`mcp:read`)

Conforming nodes MUST expose the following read-only tools via `tools/list` and
`tools/call`:

1. **`search_memories`**
   - **Purpose**: Search memories and confirmed blocks owned by or visible to
     the authorized actor within the grant's scope.
   - **Input**: `query` (required string), `limit` (optional bounded integer),
     optional future filters (`since`, `until`, `kinds`, `tags`).
   - **Output**: Bounded list of matching summaries/snippets (`kind`, `id`,
     `title`, `snippet`, `updated_at`, optional provenance pointers),
     `truncated` boolean, and `filtered_count` integer.

2. **`list_recent_memories`**
   - **Purpose**: Enumerate recent active memories in reverse chronological
     order for lightweight context hydration.
   - **Input**: `limit` (optional bounded integer), `since` (optional RFC 3339
     timestamp).
   - **Output**: Bounded list of memory summaries (`id`, `title`, `summary`,
     `memory_type`, `tags`, `source_type`, `occurred_at`, `created_at`,
     `updated_at`) and `filtered_count`.
   - **Invariant**: Internal operational telemetry records (such as search
     activity logs) MUST be excluded from user memory listings.

3. **`get_block_context`**
   - **Purpose**: Retrieve a confirmed `Block` and its permitted linked context
     (members, nodes, related blocks, and traceable source excerpts).
   - **Input**: `block_id` (required string).
   - **Output**: Block metadata and context payload, plus `filtered_count`.
   - **Invariant**: If *any* text segment in the assembled block context
     triggers the outbound privacy gate, the node MUST withhold the entire
     context payload (atomic redaction, no partial leakage) and report
     `filtered_count: 1`.

#### 3.2 Phase 2 Writeback Boundaries (`mcp:propose` and Ultra-Restrained `mcp:write_scoped`)

Because sovereign node owners and developers control their own local
infrastructure, providing an auditable, constitutionally bounded write path is
safer than forcing ad-hoc hacks that bypass provenance:

1. **Staged Proposals (`mcp:propose`, recommended write mode)**:
   - `propose_memory_candidate` / `propose_inference` submits structured
     candidates carrying `source_ref`, `AIInference` provenance, and
     `Explanation` into a pending review queue; they materialize only upon
     verifiable user confirmation (RFC-0001).
2. **Ultra-Restrained Scoped Direct Write (`mcp:write_scoped`, explicit opt-in)**:
   - MUST remain disabled by default and MUST be explicitly scoped to a narrow
     owner-designated tag/domain sandbox (e.g., designated work or developer
     notes).
   - MUST NEVER overwrite or mutate the read-only raw human fact layer, alter
     formal `Relationship` edges, or commit confirmed `Block` records.
   - Every written record MUST be tagged with `ingest_origin: external_agent`,
     bound to `grant_id` provenance, logged in the audit trail, and remain
     one-click reversible via `CorrectionPatch` (RFC-0002).

### 4. Non-Bypassable Outbound Privacy Gate (Stealth Default for Personal & Enterprise)

Every outbound text field (titles, summaries, snippets, member display names,
and linked excerpts) produced by any tool MUST pass through the node's local
**Outbound Privacy Gate** before serialization:

- Records matching user-defined never-leave-node blocklists, enterprise DLP
  rules, or exceeding the grant's privacy ceiling MUST be omitted from results.
- **Default `stealth` mode (mandatory default for personal privacy & enterprise
  deployments)**: Omitted items MUST be dropped silently with **no**
  `filtered_count` exposed in the wire response, preventing external AI models
  or untrusted callers from inferring that hidden secrets exist. Exact filtered
  counts are still recorded exclusively in the node owner's local audit log.
- **Optional `count_only` mode (explicit per-grant developer opt-in)**: A node
  owner MAY explicitly enable `redaction_disclosure: "count_only"` on a
  specific grant (typically for a trusted local offline model) to include an
  aggregate `filtered_count` integer; even in this mode, the response MUST NOT
  reveal which rule, keyword, or hidden record triggered omission.
- Nodes MUST fail closed: if the privacy gate cannot be evaluated, the tool
  call MUST return an error rather than unfiltered content.

### 5. Mandatory Structured Audit Record

Every `tools/call` execution (whether returning results, filtered-empty, or a
tool-level error) MUST emit a durable, actor-inspectable audit record
(`mcp.tool.called` or equivalent portable event) containing:

- `grant_id` (opaque identifier of the scoped grant, NEVER the raw secret);
- `grant_label` (human-readable caller name);
- `tool` (invoked tool name);
- `returned_count` and `filtered_count`;
- `timestamp` (UTC RFC 3339).

Audit records MUST NOT store bearer token plaintext, blocklist terms, or
withheld sensitive content. If audit persistence fails, the node MUST abort the
tool response (fail-closed auditability).

### 6. Capability Negotiation and Forward Compatibility

- During MCP `initialize`, nodes SHOULD advertise FNB profile metadata (such as
  supported profile version and enabled capability scopes) via standard MCP
  `serverInfo` or `capabilities` extensions without breaking generic MCP
  clients.
- Unknown optional arguments or response extension fields SHOULD be handled
  gracefully according to forward-compatible schema evolution rules so older
  clients and newer nodes remain interoperable.

## Data Sovereignty Impact

- Users retain full physical custody of their memories on their own node (NAS,
  desktop, or Pocket Node) while selectively lending bounded context to any
  MCP-compatible AI tool.
- Eliminates vendor lock-in: switching AI assistants requires only issuing a
  new scoped grant and revoking the old one, with zero memory migration.
- Preserves the constitutional invariant that external AI agents cannot
  silently alter formal memories or relationships without user confirmation.

## Privacy Impact

- Enforces least-privilege access via orthogonal grant dimensions (capability,
  privacy ceiling, domain scope, usage purpose).
- Prevents existence-oracle leaks by treating unauthorized and non-existent
  IDs identically.
- Guarantees atomic outbound redaction and zero leakage of blocklist rules or
  credential plaintext in both responses and audit logs.

## AI Explainability Impact

- Every external AI read is traceable through mandatory structured audit logs,
  allowing the user to inspect which assistant read how many items and when.
- Any Phase 2 agent writeback is forced through `AIInference` + `Explanation`
  and explicit user confirmation (RFC-0001 / RFC-0002), keeping human facts
  distinct from AI proposals.

## Compatibility

- Fully additive for `v0.2`; introduces zero breaking changes to the frozen
  `v0.1.0-preview.1` object schemas, `RFC-0001~0004`, or
  `object-exchange-v1.0.0-preview.1`.
- Directly compatible with standard MCP JSON-RPC 2.0 clients (`initialize`,
  `notifications/initialized`, `ping`, `tools/list`, `tools/call`).

## Alternatives

1. **Direct REST Object Exchange for AI Clients**: Rejected because generic AI
   assistants and IDEs natively speak MCP; requiring custom FNB REST adapters
   per client creates unnecessary ecosystem friction.
2. **All-or-Nothing Local Export / Vector Dump**: Rejected because static
   exports break live revocation, lose `PermissionSnapshot` boundaries, and
   cannot enforce never-leave-node blocklists or per-call auditing.
3. **Unrestricted Agent Write Access**: Rejected because allowing external
   agents to directly mutate formal memories violates FNB's constitutional
   fact-vs-inference separation.

## Open Questions

1. **Normalized Profile Identifier**: Should the FNB MCP profile version be
   advertised inside `capabilities.experimental["fnb.memoryProfile"]` or a
   dedicated discovery tool (`get_profile_capabilities`)?
2. **Granular Scope Vocabulary**: What is the minimal portable vocabulary for
   `domain` / `circle` filters so nodes with different internal schemas can
   still pass identical conformance fixtures?
3. **Phase 2 Writeback Schema**: Should `propose_memory_candidate` reuse the
   exact `Memory` + `AIInference` JSON Schemas from `v0.1` wrapped in a
   proposal envelope, or define a slimmer MCP-specific input payload?
4. **Rate Limiting & Micro-PoW**: Should local/LAN grants remain exempt while
   WAN-exposed MCP endpoints optionally support standard retry-after or
   lightweight abuse throttling?

## Revision Requirements (Before Acceptance)

- [ ] Publish JSON Schemas for tool inputs/outputs and portable grant/audit
      metadata under `specs/v0.2/` (without touching `v0.1.0-preview.1`).
- [ ] Add black-box positive and negative conformance fixtures covering:
      scoped read, atomic outbound redaction, existence-oracle resistance,
      revoked-grant rejection, and fail-closed audit enforcement.
- [ ] Validate against at least one reference node implementation and two
      independent MCP clients (e.g., IDE agent and CLI/local agent).
- [ ] Complete public review and record a Steward decision per RFC-0000.
