# Implementation notes

These deployment choices and open questions are informative. They do not define conformance.

## Minimum viable OpenAGCP profile

Implement inventory and observation independently, then deliver a real governed path through one compatible runtime:
- Include Delegation and Budget, signed assignments and revocation.
- Agent Skills-compatible packages using OCSAP-1, OCI registry/layout and verified signing for production/executable releases.
- REST management and synchronization, MCP exposure where supported, OpenTelemetry correlation.
- OAuth AS/STS adapter implementing RFC 8693, JWT access-token validation and mTLS or DPoP binding for delegated protected actions.
- One protected tool/PEP, one script runner and one memory adapter; operation-specific authorization and audit.
- Atomic PostgreSQL budget ledger with tool/model calls, depth, child count, deadlines and cost/token ceilings wherever predictable and metered; no hard claim for unsupported dimensions.
- Approval, assignment, drift, plugin/tool inventory, memory access events, revocations and per-feature conformance.

Small deployment: monolith + PostgreSQL; reuse existing OAuth AS, artifact registry or local OCI layout, and optional connector, PEP/runner. No mandatory streaming broker or dedicated analytics database. In observation-only mode, external opaque agents may still be listed without token-exchange or execution control.

## Later profile

Add broad runtime and SaaS adapters, advanced memory lineage/deletion, scalable telemetry stores when measured need arises, external policy integration, tenant quotas, signed provenance/SBOMs, SPIFFE federation, A2A/MCP mappings and independent public conformance test harness. See §12.6 for atomic reservation requirements.

## Open design decisions before calling OpenAGCP stable

The design resolves baseline delegation, budget semantics and canonical OCI packing in this draft; verification across independent implementations remains necessary.

1. Complete project name, URI/media type, domain, repository, trademark and package clearance; define open-spec governance, compatibility and licensing.
2. Publish normative JSON Schemas, OpenAPI descriptions, signed assignment and operation-specific canonicalization schemas, precise reason-code catalogue and profile negotiation.
3. Publish independent OCSAP-1 implementations and test vectors, registry/signature interoperability and trust-root rotation tests.
4. Define production AS trust configuration and interoperable grant-handoff profile across at least two providers; validate RFC 8693/RFC 9068, sender constraint and revocation.
5. Prove transactional budget concurrency, provider accounting and offline lease reconciliation; review cost uncertainty and rollback/retry behavior.
6. Validate memory deletion/derived-store acknowledgements; compatibility mapping for Agent Skills, MCP and A2A; test external agent coverage.
7. Independent security review, threat model and protocol conformance testing before stable v1. Until then use provisional `openagcp/v1alpha1`.
