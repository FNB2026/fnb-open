# RFC-0006: Portable Personal Memory Bundle, Per-User DEK Re-wrapping, and Cryptographic Erasure Semantics

## Status

Draft — Initial skeleton prepared 2026-12-14 for `v0.2` public protocol
discussion. Does not modify the frozen `v0.1.0-preview.1` schemas, fixtures,
or `object-exchange-v1.0.0-preview.1` wire bytes.

## Summary

Define an implementation-neutral **Portable Personal Memory Bundle** format and
lifecycle contract so any individual can export, verify, migrate, and
cryptographically erase their personal memory domain across heterogeneous
FNB-compatible nodes (NAS, desktop, Pocket Node, hosted node, or third-party
implementations) without vendor lock-in or cross-tenant data leakage.

This RFC specifies:

1. An **owner-scoped export bundle** (`manifest.json`, canonical protocol
   objects, content-addressed assets, and a human-readable Markdown + YAML
   frontmatter escape hatch);
2. **Per-User Data Encryption Key (DEK) re-wrapping** rules for migrating an
   individual from a shared or hosted node to a self-owned node with an
   independent node genesis identity;
3. **Cryptographic erasure (crypto-shredding) semantics** and their exact
   interaction with `AuditTombstone` and `InvalidationRecord` (RFC-0002 /
   RFC-0003);
4. **Two-phase source deprovisioning** with asset reference-counting safety so
   deleting or migrating one actor never corrupts shared-room media owned or
   referenced by other participants.

## Motivation

Data sovereignty is hollow if exiting a node requires raw database dumps,
manual SQL surgery, or trusting a host operator to run `DELETE` queries.

In real-world deployments, two failure modes recur:

- **Multi-tenant host contamination**: Full-database snapshot mechanisms
  designed for same-authority HA replication MUST NEVER be reused to migrate a
  single guest user off a shared family or friends node, because doing so
  exposes other tenants' rooms, relationships, and ciphertext.
- **Ambiguity between erasure and auditability**: When an actor deletes their
  account or completes migration off a host node and destroys their per-user
  DEK, implementations need an unambiguous, conformance-testable rule defining
  what happens to ciphertext, derived indexes, `InvalidationRecord`, and
  minimal `AuditTombstone` proofs.

## Design

### 1. Owner-Scoped Export Boundary (Anti-Contamination Rule)

A Portable Personal Memory Bundle MUST be generated strictly within a
single-actor, read-consistent snapshot (`owner_actor_id` /
`owner_authority_fp`):

- **Included**:
  - Owner's portable identity metadata and personal settings;
  - Owner's `Memory`, `Node`, `Block`, `Relationship`, `PermissionSnapshot`,
    `AIInference`, `Explanation`, and `InvalidationRecord` objects;
  - Owner's personal historical view of participated rooms;
  - Content-addressed core media assets (`SHA-256`) referenced by the included
    objects;
  - **Layered external library references (for multi-terabyte read-only
    archives)**: Instead of copying multi-terabyte external photo or project
    drives into the migration bundle, the bundle carries only their portable
    index metadata and `SHA-256` content digests (`external_asset_refs`). On
    the destination node, once the external drive is re-mounted read-only, the
    node MUST verify `SHA-256` integrity and read-only mount boundaries before
    re-binding the assets (preventing silent drive substitution, tampering, or
    accidental modification of user project directories);
  - Optional human-readable Markdown projection with standardized YAML
    frontmatter (`fnb_id`, `created_at`, `source`, `content_hash`) as a
    zero-tool-dependency escape hatch.
- **Strictly Forbidden (MUST NOT be included)**:
  - Any other tenant's private memories, drafts, relationships, or DEKs;
  - Host node administrative credentials, operator keys, or host
    `node_identity` genesis private keys (a destination node MUST establish its
    own independent `Peer` identity);
  - Ephemeral derived search indexes (e.g., local encrypted FTS5 files), which
    MUST be rebuilt locally on the target node.

### 2. Bundle Structure and Integrity Manifest

A conforming bundle (directory or archive) MUST contain a top-level
`bundle-manifest.json` with deterministic fields:

| Field | Semantics |
| :--- | :--- |
| `bundle_format_version` | Semantic version of this bundle profile (e.g., `"0.2.0-draft"`) |
| `protocol_version` | Target FNB object schema version (e.g., `"0.1.0-preview.1"`) |
| `owner_authority_fp` | Stable root identity fingerprint of the exporting actor |
| `exported_at` | UTC RFC 3339 timestamp |
| `encryption_mode` | `"plaintext_in_transit_envelope"` (encrypted by user passphrase/key) or `"per_user_dek_wrapped"` |
| `object_counts` | Exact counts per protocol object type for post-import reconciliation |
| `asset_digests` | Map of `sha256 -> byte_length` for every bundled media asset |
| `manifest_digest` | SHA-256 digest covering canonical manifest + object stream digests |

Implementations MUST provide a standalone verification check (dry-run
validation) that verifies:

1. Every object conforms to its FNB protocol schema;
2. Every `asset_digest` matches actual bytes on disk;
3. Zero foreign-actor private objects are present.

### 3. Per-User DEK Re-wrapping Across Nodes

When private records are encrypted at rest with a per-user DEK (e.g.,
AES-256-GCM bound to `owner_user_id | key_id` via AAD):

- During export, the owner's DEK MUST be exported only after explicit owner
  re-authentication and wrapped under a short-lived migration transfer key
  (e.g., user passphrase KDF or destination node public key).
- During import on the destination node, the target node MUST unwrap the user's
  DEK and **re-wrap** it under the destination node's own storage master key
  without requiring the source node's master key.
- Multi-party shared room messages that are not encrypted under a single user's
  private DEK MUST be serialized using the bundle's portable transfer
  protection and re-persisted under the destination node's local boundary.

### 4. Cryptographic Erasure vs. `AuditTombstone` and `InvalidationRecord`

When an actor exercises their constitutional right to delete an account or
completes a verified migration off a former host node:

1. **Cryptographic Erasure (Crypto-Shredding)**:
   - The host node MUST permanently destroy the actor's `Per-User DEK` material
     and synchronously purge any locally derived per-user search index files
     (e.g., `search_<hash>.db`) derived from that DEK.
   - Once the DEK is destroyed, any residual private ciphertext (including cold
     backups or delayed replica lags) becomes cryptographically unreadable.
2. **Interaction with `InvalidationRecord` (RFC-0002 / RFC-0003)**:
   - Cryptographic erasure is a terminal `deleted` transition
     (`reason_code: source_deleted`, `resulting_state: invalidated`).
   - Downstream derived objects owned by the erased actor are invalidated and
     purged; cross-actor derived references (if any exist in shared contexts)
     MUST resolve as invalidated without disclosing erased content.
3. **Minimal `AuditTombstone` Semantics**:
   - A node MAY retain a strictly minimal, non-sensitive `AuditTombstone`
     recording only `{ tombstone_id, subject_ref_hash, action: "actor_erased" | "actor_migrated", effective_at, dek_shredded: true }`.
   - An `AuditTombstone` MUST NOT contain display names, email addresses,
     memory titles, plaintext excerpts, blocklist terms, or recoverable key
     material.
   - Tombstones exist solely to prove compliance with erasure/migration
     requests and prevent stale replicas from re-importing erased actors.

### 5. Two-Phase Deprovisioning and Shared Asset Reference Safety

Source-node cleanup after migration MUST follow a **two-phase, non-silent**
protocol:

1. **Phase 1 (Verify Cutover)**: The owner imports the bundle on the new node,
   verifies `object_counts` and `asset_digests`, and confirms live read/write
   health. The source node MUST NOT silently delete data on export alone.
2. **Phase 2 (Explicit Release & Reference-Checked GC)**: Only after explicit
   owner confirmation does the source node destroy the actor's DEK, cascade-
   remove private records, and garbage-collect media blobs. Before deleting any
   content-addressed asset blob, the node MUST check cross-actor reference
   counts (e.g., `HasAssetWithStorageKey`) so media still referenced by other
   participants in shared rooms is never prematurely destroyed.

## Data Sovereignty Impact

- Turns "you own your data" from a marketing promise into an executable,
  verifiable exit guarantee.
- Guarantees that any user hosted on a family, friend, or cloud node can
  graduate to their own NAS, desktop, or Pocket Node with zero history loss
  and cryptographic proof that the former host can no longer read their private
  records.
- Includes a human-readable Markdown escape hatch so memories remain legible
  even decades later without running any FNB software.

## Privacy Impact

- Eliminates cross-tenant leakage during single-user export by banning full-DB
  cloning for individual migration.
- Prevents metadata resurrection or sensitive residue in tombstones after
  crypto-shredding.
- Protects shared-room participants from unintended media loss during one
  member's deprovisioning.

## AI Explainability Impact

- Preserves `AIInference`, `Explanation`, and `Correction` provenance across
  migrations so migrated memories retain why an inference was made and how the
  user edited it.
- Ensures erased sources remain deterministically invalidated rather than
  silently re-appearing in future AI context windows.

## Compatibility

- Fully additive for `v0.2`; introduces zero breaking changes to the frozen
  `v0.1.0-preview.1` object schemas, `RFC-0001~0004`, or
  `object-exchange-v1.0.0-preview.1`.
- Complements `RFC-0005` (MCP memory access) by defining the complementary
  lifecycle contract for full-domain portability and erasure.

## Alternatives

1. **Raw SQL / SQLite File Copy**: Rejected because it couples portability to
   a specific database engine, leaks other tenants on shared nodes, and fails
   to re-wrap host-bound encryption keys.
2. **Markdown-Only Export**: Rejected because flat Markdown loses structured
   `Relationship`, `PermissionSnapshot`, `AIInference`, and cryptographic
   provenance required for lossless node-to-node migration.
3. **Physical Wipe Without Tombstone**: Rejected because offline replicas or
   delayed sync peers could accidentally re-sync deleted records without a
   minimal non-sensitive tombstone marker.

## Open Questions

1. **Archive Container Format**: Should the normative single-file container be
   standard `.tar.zst` / `.zip` with streaming checksums, or allow both an
   unpacked directory layout and a `.fnb-bundle.zip` / `.fnb-bundle.tar.zst`
   archive?
2. **Key-Wrapping Cipher Suite**: Should `per_user_dek_wrapped` standardize on
   Argon2id + AES-256-GCM (passphrase mode) and X25519 + HKDF-SHA256 +
   AES-256-GCM (destination-node public key mode)?
3. **Large External Read-Only Libraries (Resolved — Layered Reference + Integrity Gate)**:
   Core memories and daily attachments are embedded in the bundle; external
   multi-terabyte read-only libraries travel as `external_asset_refs` (index +
   `SHA-256` digests) and require mandatory `SHA-256` verification and
   read-only mount checks upon re-attachment on the destination node.
4. **Tombstone Retention Window**: Should `AuditTombstone` support an optional
   TTL for single-node deployments while remaining indefinite in federated
   deployments?

## Revision Requirements (Before Acceptance)

- [ ] Publish JSON Schemas for `bundle-manifest.json` and `AuditTombstone`
      under `specs/v0.2/` (without touching `v0.1.0-preview.1`).
- [ ] Add positive and negative conformance fixtures covering: owner-scoped
      export, cross-tenant contamination rejection, DEK re-wrapping round-trip,
      post-shredding undecryptability, tombstone non-leakage, and shared-asset
      reference-count preservation.
- [ ] Validate end-to-end migration between heterogeneous storage backends (e.g.,
      PostgreSQL + MinIO node -> SQLite + LocalFS Pocket Node).
- [ ] Complete public review and record a Steward decision per RFC-0000.
