# OpenAGCP (`agcp.dev/v1alpha1`) — Reference Artefacts

This bundle contains the updated **v1.1.0-draft** specification and starter implementation artefacts incorporating enterprise runtime governance recommendations:

## Directory Layout

- `specification/AGCP-SPEC-v1.1.0-draft.md` — Updated protocol specification with:
  - **OpenAGCP** naming guidance to avoid collisions with existing AGCP.ai and AGP projects.
  - **RFC 8693 Token Exchange & SPIFFE SVID** requirements for cryptographic multi-hop delegation.
  - **OCI Artifact Manifests & Sigstore** deterministic hashing rules for Agent Skills.
  - **Run-level Budget & Loop Guardrails** (`maxDelegationDepth`, `maxToolCallsPerRun`, cost ceilings).
  - **Cascading Memory Lineage Deletion** rules.
- `schemas/` — Machine-readable JSON Schemas (Draft 2020-12):
  - `skill.schema.json`
  - `authorization-request.schema.json`
  - `authorization-response.schema.json`
  - `policy.schema.json`
  - `memory-store.schema.json`
  - `event.schema.json`
- `adapters/mcp-pep-proxy/` — Reference enforcement starter kit:
  - `mcp_pep_proxy.py` — Fail-closed Python MCP Policy Enforcement Point enforcing delegation verification, budget ceilings, and CloudEvents telemetry.
  - `agcp_policy.rego` — Matching Open Policy Agent (OPA) Rego policy module.
