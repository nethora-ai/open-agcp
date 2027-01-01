# OpenAGCP (`openagcp/v1alpha1`) — Reference Artefacts

This bundle contains the updated **v1.1.0-draft** specification and starter implementation artefacts incorporating enterprise runtime governance recommendations:

## Directory Layout

- `specification/OpenAGCP-SPEC-v1.1.0-draft.md` — Updated protocol specification with:
  - **OpenAGCP** naming guidance to avoid collisions with existing AGCP.ai and AGP projects.
  - **RFC 8693 token exchange** with sender binding. SPIFFE can authenticate workloads.
  - **OCI Artifact Manifests & Sigstore** deterministic hashing rules for Agent Skills.
  - **Run-level Budget & Loop Guardrails** (`max_delegation_depth`, `max_tool_calls_per_run`, cost ceilings).
  - **Memory governance** covering retention, provenance and deletion.
- `schemas/` — Machine-readable JSON Schemas (Draft 2020-12):
  - `skill.schema.json`
  - `authorization-request.schema.json`
  - `authorization-response.schema.json`
  - `policy.schema.json`
  - `memory-store.schema.json`
  - `event.schema.json`
- `adapters/mcp-pep-proxy/` — Reference enforcement starter kit:
  - `mcp_pep_proxy.py` — Pre-dispatch example requiring trusted verification, decision and reservation hooks. Emits logical OpenAGCP events.
  - `agcp_policy.rego` — Matching Open Policy Agent (OPA) Rego policy module.

The adapter accepts a tool ID, immutable version, JSON parameters and a stable
attempt ID. Its module docstring describes the required integrations. Only a
returned `permit` admits dispatch. Exceptions and every other decision block it.
The in-memory audit log is for demonstration. Production deployments need a
durable sink and dispatch ledger.

Run `python -m unittest discover -s tests` with Python 3.10+, jsonschema
4.18+ with format support and PyYAML. Install OPA 1.x on PATH for policy tests.
