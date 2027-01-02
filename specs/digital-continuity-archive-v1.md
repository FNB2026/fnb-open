# FNB Digital Continuity & Open Archive Specification (v1 Draft)

> **Status:** Unfrozen Draft (`fnb.digital_will.v1` / `fnb.shamir_custody_envelope.v1`)
> **Stability Notice:** This document does not modify the frozen `v0.1.0-preview.1` schemas under `specs/v0.1/` or `object-exchange-v1.0.0-preview.1` under `specs/openapi/`.
> **Privacy & Sanitization:** All examples use synthetic placeholders (`actor_example`, `peer_example`, `node.example.com`) with zero private infrastructure details.

This specification defines an open, vendor-neutral, offline-verifiable format for personal **digital continuity**:

1. Signed digital will and trustee declaration (`fnb.digital_will.v1`)
2. Custodian-blind threshold share envelope (`fnb.shamir_custody_envelope.v1`)
3. Open-format `.zip` continuity archive bundle with SHA-256 integrity manifest
4. Four-state continuity lifecycle and anti-premature-execution invariants

Design pillars:
- **Local-first sovereignty:** No third-party cloud escrow is required to author, sign, export, or verify a continuity archive.
- **No silent AI impersonation:** Post-life AI persona modes default to `"off"`, voice cloning defaults to `false`, and third-party chat plaintext inheritance defaults to `false`.
- **Custodian blindness:** Trusted peer nodes store only opaque AES-256-GCM envelopes and cannot inspect plaintext Shamir shares.
- **Reversible waiting period:** Any authenticated heartbeat or cancellation from the owner unconditionally resets pending states back to `active`.

---

## 1. Signed Digital Will (`fnb.digital_will.v1`)

### 1.1 Document JSON Schema

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://fnbapp.net/schemas/digital-continuity/digital-will.v1.schema.json",
  "title": "FNB Digital Will Document v1",
  "type": "object",
  "additionalProperties": false,
  "required": ["schema_version", "rights", "roles", "inactivity_wait_days", "updated_at"],
  "properties": {
    "schema_version": {
      "const": "fnb.digital_will.v1"
    },
    "rights": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "destroy_rules",
        "seal_rules",
        "memorial_public_rules",
        "designated_access",
        "termination_policy"
      ],
      "properties": {
        "destroy_rules": {
          "type": "array",
          "items": { "type": "string" },
          "description": "Keywords or tags excluded from archive export and marked for destruction."
        },
        "seal_rules": {
          "type": "array",
          "items": { "type": "string" },
          "description": "Categories sealed from public or general family release."
        },
        "memorial_public_rules": {
          "type": "array",
          "items": { "type": "string" },
          "description": "Categories approved for shared memorial remembrance."
        },
        "designated_access": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": ["grantee_label"],
            "properties": {
              "grantee_node_id": { "type": "string" },
              "grantee_label": { "type": "string" },
              "scope_tags": { "type": "array", "items": { "type": "string" } },
              "note": { "type": "string" }
            }
          }
        },
        "termination_policy": {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "ai_persona_mode",
            "ai_voice_clone_allowed",
            "chat_plaintext_inherit"
          ],
          "properties": {
            "ai_persona_mode": {
              "type": "string",
              "enum": ["off", "passive_memorial", "family_recall"],
              "default": "off"
            },
            "ai_voice_clone_allowed": {
              "type": "boolean",
              "default": false
            },
            "chat_plaintext_inherit": {
              "type": "boolean",
              "default": false
            }
          }
        }
      }
    },
    "roles": {
      "type": "object",
      "additionalProperties": false,
      "required": ["property_heir", "legacy_executor", "persona_guardian"],
      "properties": {
        "property_heir": { "$ref": "#/$defs/trusteeRole" },
        "legacy_executor": { "$ref": "#/$defs/trusteeRole" },
        "persona_guardian": { "$ref": "#/$defs/trusteeRole" }
      }
    },
    "inactivity_wait_days": {
      "type": "integer",
      "minimum": 30,
      "maximum": 365,
      "default": 90
    },
    "updated_at": {
      "type": "string",
      "format": "date-time"
    }
  },
  "$defs": {
    "trusteeRole": {
      "type": "object",
      "additionalProperties": false,
      "required": ["label"],
      "properties": {
        "node_id": { "type": "string" },
        "label": { "type": "string" },
        "note": { "type": "string" }
      }
    }
  }
}
```

### 1.2 Signed Wrapper (`digital_will.signed.json`)

```json
{
  "document": {
    "schema_version": "fnb.digital_will.v1",
    "rights": {
      "destroy_rules": ["draft-sensitive"],
      "seal_rules": ["private-notes"],
      "memorial_public_rules": ["family-photos"],
      "designated_access": [
        {
          "grantee_label": "alice",
          "scope_tags": ["family-photos"],
          "note": "Share after memorial activation."
        }
      ],
      "termination_policy": {
        "ai_persona_mode": "off",
        "ai_voice_clone_allowed": false,
        "chat_plaintext_inherit": false
      }
    },
    "roles": {
      "property_heir": { "label": "alice" },
      "legacy_executor": { "label": "bob" },
      "persona_guardian": { "label": "carol" }
    },
    "inactivity_wait_days": 90,
    "updated_at": "2027-01-01T00:00:00Z"
  },
  "payload_sha256": "<64-char-lowercase-hex>",
  "signature_hex": "<128-char-lowercase-hex-ed25519-signature>",
  "public_key_hex": "<64-char-lowercase-hex-ed25519-public-key>",
  "signed_at": "2027-01-01T00:00:00Z",
  "signed_by_node_fp": "<node-identity-fingerprint>",
  "has_saved_will": true
}
```

### 1.3 Offline Ed25519 Verification Procedure

Implementations sign the **SHA-256 digest** of the serialized `document` JSON object (field order matching the struct schema above, UTF-8, compact encoding without trailing newline):

1. Extract `document`, `payload_sha256`, `signature_hex`, and `public_key_hex` from `digital_will.signed.json`.
2. Compute `digest = SHA-256(compact_json(document))`.
3. Verify `hex(digest) == payload_sha256`.
4. Verify `Ed25519.Verify(bytes(public_key_hex), digest, bytes(signature_hex)) == true`.
5. Optionally compare `public_key_hex` against the owner node's previously recorded identity public key fingerprint.

> **Note:** Future revisions may standardize JCS (RFC 8785) canonicalization to ensure byte-identical re-serialization across arbitrary JSON libraries. Verifiers validating historical v1 bundles SHOULD preserve the original serialized `document` bytes when computing the digest.

---

## 2. Custodian-Blind Shamir Envelope (`fnb.shamir_custody_envelope.v1`)

Recovery secrets are split into `N` shares (`3 <= N <= 7`, default `5`) with reconstruction threshold `K` (`2 <= K <= N`, default `3`) over **GF(256)** (Shamir's Secret Sharing).

- Plaintext shares are returned **once** at generation time and MUST NOT be persisted in plaintext by either the originating node or any custodian node.
- Before sending a share to a trusted peer node, the originating node seals the serialized share inside an opaque AES-256-GCM envelope.

### 2.1 Envelope Format

```json
{
  "schema_version": "fnb.shamir_custody_envelope.v1",
  "cipher": "aes-256-gcm",
  "nonce_b64": "<base64-12-byte-gcm-nonce>",
  "ciphertext_b64": "<base64-aes-gcm-ciphertext-plus-tag>",
  "key_fingerprint": "<sha256-fingerprint-of-master-secret>",
  "role_label": "legacy_executor",
  "sender_peer_id": "peer_example_sender",
  "created_at": "2027-01-01T00:00:00Z"
}
```

### 2.2 Encryption & Custody Invariants

- **Algorithm:** `AES-256-GCM` with a fresh 96-bit random nonce per envelope.
- **Additional Authenticated Data (AAD):** UTF-8 bytes of `"fnb.shamir_custody_envelope.v1"`.
- **Key derivation (v1):** `SHA-256("fnb.shamir_custody_envelope.v1|" || sender_ed25519_public_key)` so the originating node can seal and verify envelopes without transmitting raw share bytes to the custodian.
- **Custodian storage:** The custodian node treats the envelope strictly as an opaque blob indexed by `blob_id`. It records only metadata (`sha256`, `created_at`, `status`) and supports sender-authenticated revocation (`active` → `revoked`).
- **Offline share token format:** For offline paper/device handoff, shares may be encoded with prefix `fnb-shamir-v1:` containing `{ version, id, threshold, total, key_fingerprint, data_b64, role_label }`.
- **Threshold verification:** Reconstructing any `K` valid shares over GF(256) yields the candidate secret whose fingerprint MUST match the registered `key_fingerprint` before state transition or unsealing is permitted.

---

## 3. Open Archive Bundle Layout (`.zip`)

An exported continuity bundle is a standard ZIP archive readable with any operating system utility and zero proprietary tooling:

```text
fnb-digital-continuity-archive.zip
├── README.txt                  # Human-readable bilingual overview and non-inclusion notice
├── digital_will.signed.json    # Signed fnb.digital_will.v1 document (Section 1)
├── memories/
│   ├── 0001-2026-05-01-example-memory.md
│   └── 0002-undated-family-letter.md
├── voice_specimens/
│   └── index.json              # Voice specimen metadata index (no unauthorized cloning flags)
└── manifest.json               # Full file inventory with byte sizes and SHA-256 digests
```

### 3.1 `memories/*.md` Format

Each exported memory uses Markdown with minimal YAML frontmatter:

```markdown
---
id: "mem_example_0001"
title: "Example Family Memory"
source_type: "text_memory"
occurred_at: "2026-05-01T12:00:00Z"
---

Plain readable body text preserved without vendor lock-in.
```

Rules:
- Items matching `rights.destroy_rules` MUST be excluded from the bundle and counted in `manifest.json.excluded_count`.
- Direct-message / private chat plaintext memories MUST be excluded unless `rights.termination_policy.chat_plaintext_inherit` is explicitly `true`.
- Shamir plaintext shares MUST NEVER appear anywhere in the archive bundle.

### 3.2 `voice_specimens/index.json`

```json
[
  {
    "id": "mem_audio_example_01",
    "title": "New Year Greeting",
    "occurred_at": "2026-01-01T00:00:00Z",
    "source_type": "audio_memory",
    "audio_hint": "greeting.m4a"
  }
]
```

### 3.3 `manifest.json`

```json
{
  "schema_version": "fnb.digital_will.v1",
  "generated_at": "2027-01-01T00:00:00Z",
  "ai_persona_mode": "off",
  "chat_plaintext_inherit": false,
  "memory_count": 2,
  "voice_specimen_count": 1,
  "excluded_count": 0,
  "files": [
    {
      "path": "README.txt",
      "size": 512,
      "sha256": "<64-char-lowercase-hex>"
    },
    {
      "path": "digital_will.signed.json",
      "size": 1024,
      "sha256": "<64-char-lowercase-hex>"
    }
  ]
}
```

### 3.4 Offline Integrity Verification

After unzipping the archive into a local directory:

**Linux (`sha256sum`) / macOS (`shasum -a 256`):**

```bash
# Verify every file listed in manifest.json
python3 - <<'PY'
import hashlib, json, pathlib, sys

root = pathlib.Path(".")
manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
ok = True
for entry in manifest["files"]:
    data = (root / entry["path"]).read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    size_ok = len(data) == entry["size"]
    hash_ok = actual == entry["sha256"]
    if not (size_ok and hash_ok):
        print(f"FAIL {entry['path']}: size_ok={size_ok} hash_ok={hash_ok}")
        ok = False
print("OK: all manifest digests verified" if ok else "FAIL: integrity mismatch")
sys.exit(0 if ok else 1)
PY
```

Or spot-check an individual file directly:

```bash
sha256sum digital_will.signed.json
# macOS:
shasum -a 256 digital_will.signed.json
```

---

## 4. Continuity Lifecycle State Machine

To prevent accidental activation or unilateral seizure, digital continuity transitions strictly through four states:

```text
active  ──(legacy trigger + optional proof hash)──►  waiting_period
   ▲                                                        │
   │ (owner heartbeat / cancel)                             │ (wait period elapsed: 30–365 days, default 90)
   └────────────────────────◄───────────────────────  quorum_pending
                                                            │
                                                            │ (>= threshold valid Shamir shares matching fingerprint)
                                                            ▼
                                                      legacy_active
```

### Mandatory Safety Invariants

1. **No premature execution:** While in `waiting_period`, implementations MUST reject unsealing, public release, or destruction requests.
2. **Unconditional owner override:** Any authenticated owner heartbeat or cancellation during `waiting_period` or `quorum_pending` MUST immediately transition state back to `active` and append an immutable audit log entry.
3. **Threshold gate:** Entering `legacy_active` requires both (a) expiration of `inactivity_wait_days` and (b) at least `threshold` valid Shamir shares reconstructing the registered `key_fingerprint`.
4. **Safe post-activation defaults:** Upon entering `legacy_active`, private chat plaintext is frozen unless explicitly allowed by the signed will, and `active_ai_persona_mode` enforces the owner's signed setting (default `"off"`).
5. **Independent memorial stewardship:** If a memorial node originates from a person who passed before joining FNB (`pre_fnb_passed`), implementations MUST hard-lock `ai_persona_mode = "off"` and `ai_voice_clone_allowed = false`.

---

## License

This specification is licensed under **Apache 2.0** for protocol/schema definitions and **CC BY-NC-SA 4.0** for explanatory documentation, matching the repository root [LICENSE](../LICENSE).
