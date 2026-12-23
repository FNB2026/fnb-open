# FNB Public Release Boundary

This file defines what is public today, what may become public later, and what
must never be published. The current `fnb-open` repository is a public protocol
and documentation repository; it is not the official product source-code
release.

## Public Now

- [FNB Constitution](../CONSTITUTION.en.md) ([中文](../CONSTITUTION.md)) and Manifesto (EN + ZH)
- Public desktop downloads ([fnbapp.net/#downloads](https://www.fnbapp.net/#downloads)) and 1:1 interactive web demo ([fnbapp.net/demo](https://www.fnbapp.net/demo/))
- Domain model, self-hosting, and operator documentation (`docs/`)
- Accepted Protocol RFCs together with their public review and Steward decision
  records (RFC-0001, RFC-0002, RFC-0003, and RFC-0004 Accepted)
- Unfrozen `v0.2` Draft RFCs and draft schemas (RFC-0005, RFC-0006, and
  `specs/v0.2/`)
- Synthetic examples (no real data)
- Community governance (CoC, Contributing, Governance, Security)
- Public roadmap
- Implementation-neutral JSON Schemas frozen at the immutable
  `v0.1.0-preview.1` tag, plus their byte-exact SHA-256 digest manifest
- HTTP Object Exchange OpenAPI preview (`specs/openapi/object-exchange/v1/`)
  and GitHub Pre-release `object-exchange-v1.0.0-preview.1`
- Local synthetic Object Exchange Mock tool (`tools/object-exchange-mock.py`)
- Protocol-level TypeScript SDK source (`sdk/typescript/`, unpublished)
- Synthetic end-to-end protocol chains
- Public conformance fixtures, an independent conformance runner, and the
  machine-readable compatibility-report format
- Declaration-only TypeScript protocol bindings generated from the frozen
  schemas, and an implementation adapter contract for testing third-party
  implementations in any language
- Deterministic synthetic fixture worlds reproducible from a scenario and a seed

## Planned Public Later (Phase 2+)

- `v0.2` black-box conformance fixtures for RFC-0005 and RFC-0006
- Published TypeScript SDK preview package (source in repo, pending release
  authorization)
- Go SDK preview
- Synthetic importer
- Plugin starter templates
- Next-stage protocol RFCs (Gate I sovereign identity & `SignedEndpointRecord`,
  signed update manifests, Gate F federation & blind mailbox)

## Not Public Before Beta Readiness

- Official Go backend implementation
- Official mobile app (iOS/Android)
- Official web console
- App authentication internals
- Worker credential internals
- Storage sync production implementation
- Ledger / Credit production logic
- Real user data import pipeline
- Real deployment scripts
- Real CI/CD configurations with secrets

## Never Public

- Real user data of any kind
- Real chat logs, conversations, or messages
- Real photos, images, audio recordings, or videos
- Real contact lists or relationship graphs
- Real private keys or signing keys
- Production secrets, API keys, or tokens
- Private infrastructure topology or network maps
- Internal review documents with real data references

## Open Protocol & Sustainable Commercial Boundary

FNB separates **user sovereignty** from **commercial sustainability** by design:

- **Permanently Open & Portable**: Core data schemas, object exchange contracts, and export formats are open. Users retain 100% unconditional data portability and can run a complete local node with their own open-source local models indefinitely without vendor lock-in.
- **Transparent Commercial Layer**: Sustainable project revenue comes strictly from optional, value-added offerings—such as fine-tuned official local memory engines (RLM), zero-ops encrypted cloud disaster recovery (DR), and optional official hardware appliances—never from selling user data, ad targeting, or paywalling access to a user's own history.
