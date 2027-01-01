# Agent Governance & Control Protocol (AGCP / OpenAGCP)

## Proposed Vendor-Neutral Specification

**Version:** 1.1.0-draft  
**API Namespace:** `agcp.dev/v1alpha1`  
**Status:** Proposed interoperability specification  
**Date:** 1 January 2027  

---

## 1. Status, Naming, and Terminology

AGCP (Agent Governance & Control Protocol, informally **OpenAGCP**) is a proposed vendor-neutral protocol contract for enterprise governance of heterogeneous AI agent ecosystems.

> **Naming & Namespace Note:** To prevent collision with existing commercial products (`AGCP.ai`) and multi-agent consensus projects (`AGP`), implementations SHOULD refer to this open specification as **OpenAGCP** in public registries while retaining the `agcp://` URI scheme and `agcp.dev/v1alpha1` API group.

**AGCP is not an existing industry standard.** It is designed to complement existing standards and formats, not replace them.

This document uses the key words **MUST**, **MUST NOT**, **REQUIRED**, **SHOULD**, **SHOULD NOT**, **MAY** and **OPTIONAL** in their conventional standards-document sense (RFC 2119 / RFC 8174).

### 1.1 Design Goals

AGCP defines common contracts for:
- Registering and describing agents, skills, capabilities, tools, plugins, scripts, and memory stores.
- Assigning and distributing immutable, content-addressed assets to agents and runtimes.
- Authorizing sensitive operations using cryptographically verified delegation chains.
- Enforcing resource budgets, recursion/loop limits, and operational guardrails.
- Reporting selection, execution, memory, and policy enforcement events.
- Revoking assets, assignments, and permissions with verifiable acknowledgements.
- Declaring adapter support and feature-level conformance.

AGCP does not define:
- A new agent runtime or LLM inference API.
- A replacement for Agent Skills, MCP, A2A, OpenTelemetry, OAuth 2.1/OIDC, or OPA.

### 1.2 Existing Standards Relationship

| Area | Reuse / Alignment |
|---|---|
| Skill package | Agent Skills format (`SKILL.md`) packaged as OCI Artifacts |
| Tool/resource transport | Model Context Protocol (MCP) |
| Agent discovery & delegation | Agent2Agent (A2A) + RFC 8693 Token Exchange |
| Trace/metric/log transport | OpenTelemetry (W3C Trace Context) |
| API & resource schemas | OpenAPI 3.1 / JSON Schema (Draft 2020-12) |
| Identity & delegation | OAuth 2.1 / OIDC, RFC 8693 Token Exchange, SPIFFE/SPIRE |
| Policy evaluation | Open Policy Agent (OPA / Rego) or Cedar PDP |
| Event envelope | CloudEvents v1.0 |
| Package integrity | OCI Image/Artifact Manifest (`sha256`) + Sigstore/Cosign |

---

## 2. Protocol Architecture & Roles

AGCP separates **Control Plane** responsibilities from **Data/Execution Plane** enforcement:

- **Governance Authority (GA):** Owns canonical registries, assignments, policy metadata, and revocation state.
- **Runtime Adapter (RA):** Translates AGCP contracts into framework-specific operations.
- **Agent Runtime (AR):** Executes agents and reports actual feature support.
- **Policy Decision Point (PDP):** Evaluates authorization and budget requests.
- **Policy Enforcement Point (PEP):** Intercepts protected actions (MCP tools, scripts, memory) and enforces decisions.
- **Artifact Repository (ARt):** OCI-compliant registry storing immutable skill, plugin, and script artifacts.
- **Event Producer:** Emits CloudEvents-compatible governance and enforcement events.
- **Memory Provider:** Exposes memory operations through an authorized PEP gateway.

---

## 3. Common Data Conventions & Cryptographic Identity

### 3.1 Identifiers

Use stable, globally unique URI-based identifiers:
- `agcp://tenant/acme/agent/incident-assistant`
- `agcp://tenant/acme/skill/incident-investigation`
- `agcp://tenant/acme/plugin/servicenow`
- `agcp://tenant/acme/memory-store/support-memory`

Mutable aliases such as `latest` MAY be used for discovery, but MUST NOT appear as execution identities in audit records.

### 3.2 Cryptographic Identity & Multi-Hop Delegation (RFC 8693 / SPIFFE)

Every authenticated request MUST bind `tenant_id`, `principal_id`, `principal_type`, `request_id`, and timestamp to transport-verified credentials.

For multi-agent or user-to-agent delegation, **unsigned JSON arrays MUST NOT be trusted as proof of authority**. Implementations MUST verify delegation using one of:
1. **OAuth 2.0 Token Exchange (RFC 8693):** Nested `act` (actor) claims inside signed JWTs proving each hop in the delegation chain.
2. **SPIFFE Verifiable Identity Documents (SVIDs):** Cryptographically signed X.509 or JWT SVIDs bound to workload attestation.

If a hop cannot be cryptographically verified, the PEP MUST mark the delegation chain as `unverified` and apply strict unverified-caller policies.

### 3.3 Evidence and Assurance Vocabulary

Record evidence states separately from control states:
- **Evidence states:** `declared` | `discovered` | `observed` | `mapped` | `verified`
- **Control states:** `governed` | `enforced` | `unenforced`

---

## 4. Canonical Resource Model

| Kind | Purpose |
|---|---|
| `Agent` | Agent identity, owner, and declared configuration |
| `Runtime` | Execution environment and L0–L5 conformance matrix |
| `Skill` | Instructions, references, and optional scripts (OCI-packaged) |
| `Capability` | Named ability composed from skills and tools |
| `Tool` | Executable operation with side-effect and risk metadata |
| `Plugin` | Integration provider and scoped operation allow/deny lists |
| `Script` | Isolated executable artifact and sandbox permissions |
| `MemoryStore` | Governed persistent memory boundary and retention rules |
| `MemoryItem` | Individual memory record with provenance and lineage |
| `Policy` | Authorization rules, obligations, and resource/cost budgets |
| `Assignment` | Deterministic binding between targets and approved assets |
| `Execution` | Logical agent run, budget counters, and correlated events |
| `Revocation` | Signed withdrawal of an artifact, assignment, or credential |

---

## 5. Skill Packaging & Deterministic OCI Hashing

### 5.1 Compatibility & Distribution Rule

AGCP preserves full compatibility with the open **Agent Skills** (`SKILL.md`) format. To eliminate cross-platform archive hashing discrepancies (e.g., tar/zip timestamp or permission drift):

1. Published skills MUST be packaged as **OCI Artifacts** (`application/vnd.agcp.skill.v1+tar+gzip` or `application/vnd.oci.image.manifest.v1+json`).
2. The canonical skill digest MUST be the **OCI Manifest SHA-256 digest** (`sha256:<hex>`).
3. Every bundled script inside a skill MUST also carry an independent file-level SHA-256 digest in the skill manifest.
4. Manifests MUST be signed using **Sigstore / Cosign** or an enterprise KMS trust root before entering the `published` lifecycle state.

### 5.2 Skill Lifecycle

`draft -> submitted -> under_review -> approved -> published -> deprecated -> revoked`

---

## 6. Resource, Loop, and Budget Guardrails

To prevent runaway agent loops, recursive delegation storms, and unbounded API costs, `Policy` and `Execution` resources support first-class operational budgets:

```yaml
apiVersion: agcp.dev/v1alpha1
kind: Policy
metadata:
  id: agcp://tenant/acme/policy/prod-support-guardrails
  version: "1.0.0"
spec:
  budgets:
    maxDelegationDepth: 3
    maxToolCallsPerRun: 25
    maxScriptExecutionsPerRun: 5
    maxWallClockSeconds: 300
    maxEstimatedCostUsd: 2.50
    onBudgetExceeded: deny_and_pause
```

PEPs MUST track cumulative counters per `run_id` and deny further invocations once any ceiling is breached, emitting `policy.budget.exceeded`.

---

## 7. Tool, Plugin, and Script Governance

- **Tools & Plugins:** Every operation (`tool.invoke`) MUST specify side-effect classification (`read`, `write`, `destructive`, `external_egress`) and required scopes. Adding new operations to a plugin version invalidates prior approval until reviewed.
- **Scripts:** Scripts (`script.execute`) MUST execute inside an isolated sandbox (gVisor/Kata container or WASI runtime) with read-only root filesystem, explicit network egress allowlists, non-root UID, and no host socket mounts.

---

## 8. Memory Governance & Cascading Erasure

Persistent memory (`session`, `episodic`, `semantic`, `procedural`, `profile`, `derived`) is governed at retrieval and deletion time:

1. **Retrieval-Time PEP (`memory:authorize`):** Evaluates principal identity, tenant boundary, purpose limitation, data classification, and consent status before returning records.
2. **Lineage & Cascading Deletion:** Every derived memory (summary, embedding, cache entry) MUST store `parent_item_ids`. When `memory.delete` is invoked, the Memory Provider MUST propagate deletion or cryptographic tombstoning across all descendants and return per-store acknowledgement receipts.

---

## 9. Runtime Conformance Levels (L0–L5)

Runtimes and SaaS connectors MUST publish a per-domain conformance matrix rather than a single compliance badge:

- **L0 — Inventory:** Register runtime and report metadata.
- **L1 — Observe:** Emit correlated `run_id` / `trace_id` governance events.
- **L2 — Distribute:** Fetch and verify OCI skill digests and assignments.
- **L3 — Govern:** Enforce tool, budget, and assignment policies synchronously via PEPs.
- **L4 — Secure Execution:** Isolated script sandboxing and cryptographic signature verification.
- **L5 — Memory Governance:** Retrieval-time memory PEP, retention enforcement, and cascading erasure.

---

## 10. Baseline REST & MCP Interface

| Method | Endpoint | MCP Equivalent | Purpose |
|---|---|---|---|
| `POST` | `/agcp/v1/runtimes/register` | — | Register runtime & L0–L5 capabilities |
| `GET` | `/agcp/v1/assignments:resolve` | `agcp.assignments.resolve` | Resolve deterministic effective manifest |
| `POST` | `/agcp/v1/authorization:decision` | `agcp.policy.authorize` | Synchronous PEP authorization & budget check |
| `POST` | `/agcp/v1/memory:authorize` | `agcp.memory.authorize` | Retrieval/write policy & purpose check |
| `POST` | `/agcp/v1/events` | — | Ingest CloudEvents governance telemetry |
| `POST` | `/agcp/v1/revocations` | — | Publish urgent artifact/credential revocation |
| `POST` | `/agcp/v1/revocations/{id}:ack` | — | Acknowledge revocation enforcement |

---

## 11. Summary Axiom

**Distribution is not enforcement, discovery is not verification, and a policy decision is not proof of enforcement.**
