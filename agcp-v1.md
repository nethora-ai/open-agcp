# Agent Governance & Capability Protocol (AGCP)

## Proposed Vendor-Neutral Specification

**Version:** 1.0.0-draft\
**Status:** Proposed interoperability specification\
**Date:** 1 January 2027

------------------------------------------------------------------------

## 1. Status and terminology

AGCP (Agent Governance & Capability Protocol) is a proposed protocol
contract for enterprise governance of heterogeneous AI agent ecosystems.

**AGCP is not an existing industry standard.** It is designed to
complement existing standards and formats, not replace them.

This document uses the key words **MUST**, **MUST NOT**, **REQUIRED**,
**SHOULD**, **SHOULD NOT**, **MAY** and **OPTIONAL** in their
conventional standards-document sense.

### 1.1 Design goals

AGCP defines common contracts for: - Registering and describing agents,
skills, capabilities, tools, plugins and memory stores. - Assigning and
distributing approved assets to agents and runtimes. - Authorizing
sensitive operations. - Reporting selection, execution, memory and
policy events. - Revoking assets, assignments and permissions. -
Declaring adapter support and conformance.

AGCP does not define: - A new agent runtime. - A new LLM or
agent-to-agent communication protocol. - A replacement for Agent Skills,
MCP, A2A, OpenTelemetry, OAuth/OIDC or OPA. - A universal method for
injecting instructions into every agent framework.

### 1.2 Existing standards relationship

  Area                             Reuse
  -------------------------------- ----------------------------------------------
  Skill package                    Agent Skills format
  Tool/resource transport          MCP
  Agent discovery and delegation   A2A
  Trace/metric/log transport       OpenTelemetry
  API schemas                      OpenAPI / JSON Schema
  Identity                         OAuth 2.0 / OIDC; optional SPIFFE
  Policy evaluation                OPA or another PDP
  Event envelope                   CloudEvents-compatible envelope where useful
  Package integrity                SHA-256 digest and optional Sigstore signing
  Distribution                     HTTPS or OCI artifacts

------------------------------------------------------------------------

## 2. Protocol architecture

AGCP is a logical contract that may be transported over REST, MCP,
message/event transport or a runtime-specific adapter.

``` mermaid
flowchart TB
  REG["AGCP Governance Registry"]
  ASSIGN["Assignment & Resolution"]
  PDP["Authorization / PDP"]
  EVENTS["Governance Events"]
  ADAPTER["Runtime / Integration Adapter"]
  RUNTIME["Agent Runtime"]
  PEP["Tool / Plugin / Script / Memory PEP"]
  TARGET["Protected operation"]

  REG --> ASSIGN
  ASSIGN --> ADAPTER
  ADAPTER <--> RUNTIME
  RUNTIME --> PEP
  PEP --> PDP
  PDP --> PEP
  PEP --> TARGET
  ADAPTER --> EVENTS
  PEP --> EVENTS
  EVENTS --> REG
```

### 2.1 Protocol roles

-   **Governance Authority (GA):** owns canonical registries,
    assignments, policy metadata and revocation state.
-   **Runtime Adapter (RA):** translates AGCP contracts into
    framework-specific operations.
-   **Agent Runtime (AR):** executes agents and reports what it actually
    supports.
-   **Policy Decision Point (PDP):** evaluates authorization requests.
-   **Policy Enforcement Point (PEP):** intercepts protected actions and
    enforces decisions.
-   **Artifact Repository (ARt):** stores immutable skill, plugin or
    script packages.
-   **Event Producer:** emits governance and execution events.
-   **Memory Provider:** exposes memory operations through an approved
    adapter or gateway.

An implementation may combine roles, but it MUST document the trust
boundary and capabilities of each role.

### 2.2 Transport

AGCP does not mandate one transport.

-   REST/HTTPS is the baseline management and synchronization interface.
-   MCP MAY expose discovery and retrieval operations as
    tools/resources.
-   A durable event transport MAY be used for asynchronous events.
-   Connectors SHOULD support outbound-only HTTPS deployments.
-   All authenticated operations MUST be bound to a tenant and
    authenticated principal.

------------------------------------------------------------------------

## 3. Common data conventions

### 3.1 Identifiers

Use stable, globally unique identifiers. URI-based identifiers are
RECOMMENDED.

Examples: - `agp://tenant/acme/agent/incident-assistant` -
`agp://tenant/acme/skill/incident-investigation` -
`agp://tenant/acme/plugin/servicenow` -
`agp://tenant/acme/memory-store/support-memory`

A version identifies an immutable artifact revision. A mutable alias
such as `latest` MAY be used for discovery but MUST NOT be used as the
execution identity in audit records.

### 3.2 Tenant and identity context

Every authenticated request MUST be associated with: - `tenant_id` -
authenticated `principal_id` - `principal_type` (human, agent, runtime,
connector, service) - `request_id` - timestamp

Where applicable, include: - `agent_id` - `runtime_id` -
`deployment_id` - `run_id` - `trace_id` - `delegation_chain`

Do not trust identity fields supplied only in an untrusted event body.
The receiving service MUST bind identity to the authenticated transport
principal or mark it as unverified.

### 3.3 Versioning

-   API version uses `apiVersion`, e.g. `agcp.dev/v1alpha1`.
-   Artifact version SHOULD use semantic versioning where meaningful.
-   Published artifact versions MUST be immutable.
-   Breaking protocol changes require a new major API version.
-   Unknown optional fields MUST be ignored by consumers.
-   Unknown critical fields MUST cause a clear validation failure rather
    than silent unsafe behaviour.

### 3.4 Evidence and assurance

Use the following vocabulary consistently:

``` yaml
evidence:
  state: declared # declared | discovered | observed | mapped | verified
  source: runtime-adapter
  observedAt: "2027-01-01T10:00:00Z"
  verification:
    method: conformance-test
    result: passed
```

`governed` and `enforced` are control states, not evidence states.
Record them separately.

------------------------------------------------------------------------

## 4. AGCP resource model

AGCP defines these canonical resource kinds:

  Kind            Purpose
  --------------- ----------------------------------------------------
  `Agent`         Agent identity and declared configuration
  `Runtime`       Execution environment and supported features
  `Skill`         Instructions, references and optional scripts
  `Capability`    Named ability composed from skills/tools
  `Tool`          An executable operation
  `Plugin`        Integration package/provider and its operations
  `Script`        Executable artifact and required permissions
  `MemoryStore`   Governed persistent memory boundary
  `MemoryItem`    Individual memory record or governed reference
  `Policy`        Authorization and governance rules
  `Assignment`    Binding between a target and an approved resource
  `Approval`      Human or automated governance decision
  `Execution`     Logical agent run and its events
  `Revocation`    Withdrawal of an artifact, assignment or authority

------------------------------------------------------------------------

## 5. Skill package and manifest

### 5.1 Compatibility rule

AGCP MUST NOT require a proprietary replacement for the Agent Skills
package format.

A skill MAY contain: - `SKILL.md` - references and documentation -
templates and assets - scripts

AGCP governance metadata SHOULD be stored in a separate manifest or a
documented extension so that a basic Agent Skills consumer can still
read the skill instructions.

### 5.2 Skill manifest example

``` yaml
apiVersion: agcp.dev/v1alpha1
kind: Skill
metadata:
  id: agp://tenant/acme/skill/production-incident-investigation
  name: production-incident-investigation
  version: 2.3.0
  owner: platform-engineering
  classification: internal
  labels:
    domain: operations
    risk: medium
spec:
  package:
    format: agentskills
    entrypoint: SKILL.md
    uri: https://artifacts.example.com/skills/incident-investigation/2.3.0
    digest:
      algorithm: sha256
      value: "sha256:REPLACE_WITH_REAL_DIGEST"
  description: Investigate production incidents using approved monitoring sources.
  provides:
    - capability: incident-investigation
      version: ">=1.0.0"
  requires:
    tools:
      - tool: monitoring.query
        version: ">=1.2.0"
        access: read
      - tool: incident.read
        access: read
  scripts:
    - id: collect-logs
      path: scripts/collect-logs.py
      digest: "sha256:REPLACE_WITH_REAL_DIGEST"
      executionProfile: restricted-python
      permissions:
        filesystem:
          mode: read-only
          paths: ["/workspace/input"]
        network:
          allow:
            - monitoring.internal
        secrets:
          references: []
      risk: medium
  governance:
    approvalRequired: true
    approvedEnvironments: [staging, production]
    dataClassification: internal
    reviewIntervalDays: 180
    allowedSelection:
      mode: automatic-or-explicit
  lifecycle:
    state: published
    notAfter: "2027-12-31T23:59:59Z"
```

### 5.3 Skill rules

1.  A published skill version MUST be immutable.
2.  The package digest MUST be calculated from the exact artifact bytes
    or a precisely documented canonical package representation.
3.  Script digests MUST be recorded independently.
4.  The manifest MUST NOT contain raw secrets.
5.  Declared tool requirements are not grants of permission.
6.  A runtime MUST report the actual installed version and digest where
    it can.
7.  If a runtime cannot report the digest, the platform MUST label
    package integrity as unverified.
8.  A skill MUST NOT be considered enforced merely because it was
    distributed.

### 5.4 Skill lifecycle states

`draft → submitted → under_review → approved → published → deprecated → revoked`

A version can be deprecated while remaining temporarily usable.
Revocation is stronger and SHOULD cause compatible adapters to block
future loads or executions.

------------------------------------------------------------------------

## 6. Capability model

A capability describes an ability, not a permission.

### 6.1 Capability manifest

``` yaml
apiVersion: agcp.dev/v1alpha1
kind: Capability
metadata:
  id: agp://tenant/acme/capability/incident-investigation
  name: incident-investigation
  version: 1.1.0
  owner: platform-engineering
spec:
  description: Investigate an incident and produce an evidence-backed summary.
  composition:
    skills:
      - id: agp://tenant/acme/skill/production-incident-investigation
        version: "2.3.0"
    tools:
      - monitoring.query
      - incident.read
  constraints:
    environments: [staging, production]
    dataClasses: [public, internal]
  evidence:
    state: verified
    method: conformance-suite
```

### 6.2 Capability evidence

A capability can be: - `declared`: owner/runtime says it exists. -
`observed`: platform has seen related operations. - `verified`: test
suite or trusted evidence confirms implementation.

The platform SHOULD store evidence per capability and per agent version.
It MUST NOT assume that two agents with the same capability label behave
identically.

### 6.3 Capability does not authorize

A capability declaration is descriptive. Authorization is a separate
policy decision on the actual action, tool, data and context.

------------------------------------------------------------------------

## 7. Tool and plugin governance

### 7.1 Tool definition

A tool is an operation that can cause an effect or return data. Examples
include: - `ticket.read` - `ticket.create` - `deployment.restart` -
`customer.record.export` - `memory.search`

A tool SHOULD include a stable operation ID, schema, side-effect
classification, data classification and required scopes.

``` yaml
apiVersion: agcp.dev/v1alpha1
kind: Tool
metadata:
  id: agp://tenant/acme/tool/ticket.create
  name: ticket.create
  version: 1.0.0
spec:
  provider: servicenow
  operation:
    method: POST
    path: /api/incidents
  inputSchema:
    uri: https://schemas.example.com/ticket-create.json
  effect: write
  data:
    reads: [internal]
    writes: [internal]
  authorization:
    action: ticket.create
    requiredScopes: [incident.write]
  risk: high
```

### 7.2 Plugin definition

A plugin groups a provider integration and the operations it exposes. It
is not a blanket permission grant.

``` yaml
apiVersion: agcp.dev/v1alpha1
kind: Plugin
metadata:
  id: agp://tenant/acme/plugin/servicenow
  name: ServiceNow Connector
  version: 3.4.1
  publisher: enterprise-integrations
spec:
  provider:
    name: ServiceNow
    trust: verified
  connection:
    authType: oauth2
    credentialReference: vault://prod/servicenow/acme
    tenantScope: acme-production
  operations:
    approved:
      - ticket.read
      - ticket.create
    denied:
      - user.admin
      - configuration.delete
  network:
    egressAllowlist:
      - servicenow.example.com
  governance:
    approvalRequired: true
    environments: [production]
    reviewIntervalDays: 90
```

### 7.3 Plugin governance requirements

-   The platform MUST inventory provider, plugin version, connector
    instance and exposed operations.
-   Permissions MUST be reviewed at operation/scope level.
-   Credentials MUST be represented as references, not plaintext.
-   Credential access MUST be scoped to the connector or execution
    context.
-   Tool calls MUST carry authenticated principal and agent/run context
    where supported.
-   Plugin version changes MUST trigger schema and permission review.
-   Unused scopes SHOULD be identified and candidates for removal
    reported.
-   Provider trust, package signature and publisher evidence SHOULD be
    retained.
-   A plugin's approval MUST NOT automatically approve newly added
    operations.

### 7.4 Plugin events

Examples: - `plugin.registered` - `plugin.version.changed` -
`plugin.approved` - `plugin.connected` - `plugin.disconnected` -
`plugin.scope.changed` - `plugin.revoked` - `tool.invocation.started` -
`tool.invocation.completed` - `tool.invocation.failed` -
`tool.invocation.denied`

------------------------------------------------------------------------

## 8. Script and executable artifact governance

Scripts are executable software supply-chain artifacts. They require
controls beyond skill approval.

### 8.1 Script manifest

``` yaml
apiVersion: agcp.dev/v1alpha1
kind: Script
metadata:
  id: agp://tenant/acme/script/collect-service-logs
  version: 1.4.0
  owner: sre
spec:
  artifact:
    uri: https://artifacts.example.com/scripts/collect-service-logs/1.4.0
    digest: "sha256:REPLACE_WITH_REAL_DIGEST"
    signature:
      required: true
      verificationProfile: enterprise-release
  runtime:
    type: container
    image: registry.example.com/agents/log-collector@sha256:REPLACE_WITH_DIGEST
    user: "10001"
  permissions:
    filesystem:
      read: ["/workspace/input"]
      write: ["/workspace/output"]
    network:
      allow: ["monitoring.internal"]
    secrets:
      references: []
  limits:
    cpu: "1"
    memory: "256Mi"
    timeoutSeconds: 30
    maxOutputBytes: 1048576
  effects:
    classification: read-only
    productionMutation: false
  governance:
    approvalRequired: true
```

### 8.2 Required execution controls

A conforming secure script runner SHOULD: - Run in a separate isolated
process/container or compatible WASI sandbox. - Use non-root execution
and read-only filesystem by default. - Deny network access unless
explicitly allowlisted. - Restrict writable paths. - Apply CPU, memory,
process, output and time limits. - Avoid mounting host sockets or
container-engine control sockets. - Use short-lived, scoped secret
references. - Verify artifact digest and signature before execution. -
Record the exact script version and digest. - Capture bounded
stdout/stderr, exit code and resource usage. - Require approval or
step-up authorization for high-impact operations.

The runner MUST NOT treat a script's self-declared risk rating as
authoritative. Risk is derived from actual permissions, effects and
environment.

### 8.3 Example authorization

`script.execute` is authorized separately from `skill.execute` and
`tool.invoke`. A skill that references a script does not automatically
authorize that script.

------------------------------------------------------------------------

## 9. Memory governance

### 9.1 Purpose

AGCP treats persistent agent memory as a governed data resource. Memory
can influence future agent behaviour and may contain personal,
confidential, regulated or incorrect information.

Memory is not a permission system. Memory content MUST NOT grant
authority or override enterprise policy.

### 9.2 Memory model

Memory categories MAY include: - `session`: short-lived context for a
single interaction. - `episodic`: records of past events or
interactions. - `semantic`: facts and knowledge intended for reuse. -
`procedural`: learned procedures or workflow guidance. - `profile`: user
or organizational preferences. - `derived`: summaries, embeddings or
inferred representations.

A memory item SHOULD include: - stable item ID - tenant and
owner/subject - source and provenance - category and purpose -
classification and sensitivity - creation/update/expiry times -
retention rule - source reference or lineage - integrity digest where
appropriate - consent or legal basis reference where applicable

### 9.3 Memory store manifest

``` yaml
apiVersion: agcp.dev/v1alpha1
kind: MemoryStore
metadata:
  id: agp://tenant/acme/memory-store/support-assistant
  name: Support Assistant Memory
  owner: customer-support-platform
spec:
  provider:
    type: vector-and-document
    adapter: acme-memory-adapter
  scope:
    tenantIsolation: strict
    subjects: [support-engineer]
  categories:
    allowed: [episodic, semantic, procedural]
    denied: [unapproved-profile]
  data:
    classification: confidential
    purposes:
      - incident-assistance
    prohibitedUses:
      - employee-performance-scoring
  operations:
    read: true
    write: true
    update: true
    export: false
    delete: true
  retention:
    defaultDays: 180
    expiryAction: delete
  controls:
    retrievalAuthorization: required
    provenanceRequired: true
    sensitiveDataScan: true
    humanReviewFor:
      - confidential
      - regulated
```

### 9.4 Memory operations

Standard action names: - `memory.discover` - `memory.read` -
`memory.search` - `memory.write` - `memory.update` - `memory.delete` -
`memory.export` - `memory.share` - `memory.correct` - `memory.retain` -
`memory.expire`

Every operation MUST be independently authorizable. Read permission does
not imply export permission; write permission does not imply cross-agent
sharing permission.

### 9.5 Memory item example

``` json
{
  "id": "mem-7c12",
  "tenant_id": "acme",
  "subject_id": "user-123",
  "store_id": "agp://tenant/acme/memory-store/support-assistant",
  "category": "episodic",
  "purpose": "incident-assistance",
  "source": {
    "type": "conversation",
    "reference": "conversation-456",
    "created_by": "agent://support-assistant"
  },
  "classification": "confidential",
  "created_at": "2027-01-01T09:00:00Z",
  "expires_at": "2027-06-30T23:59:59Z",
  "content_reference": "memory-backend://items/mem-7c12"
}
```

Avoid copying memory content into telemetry or audit records. Record
references, classifications and operation metadata unless content
capture is explicitly justified and authorized.

### 9.6 Retrieval-time authorization

A memory provider or gateway MUST authorize each retrieval using: -
authenticated principal and agent identity - tenant and subject
boundary - requested purpose - memory classification - source
trust/provenance - policy and consent/retention status - requested
operation (`read`, `search`, `export`, etc.)

Where the runtime accesses a memory backend directly without a PEP, the
platform cannot claim retrieval enforcement.

### 9.7 Correction and deletion

A deletion workflow SHOULD: 1. Validate requester authority and scope.
2. Resolve source item and derived descendants. 3. Identify replicas,
embeddings, caches and summaries. 4. Apply deletion or tombstoning
according to policy. 5. Collect acknowledgements from each adapter. 6.
Record completion evidence and exceptions. 7. Avoid retaining deleted
content in audit logs.

If a backend cannot guarantee physical deletion, it MUST report the
actual semantics (e.g. logical deletion, tombstone, expiry pending)
rather than claiming complete erasure.

### 9.8 Memory events

-   `memory.item.created`
-   `memory.item.updated`
-   `memory.item.read`
-   `memory.item.searched`
-   `memory.item.shared`
-   `memory.item.exported`
-   `memory.item.corrected`
-   `memory.item.delete.requested`
-   `memory.item.deleted`
-   `memory.item.expired`
-   `memory.access.denied`
-   `memory.retention.violation`

------------------------------------------------------------------------

## 10. Assignment and resolution

### 10.1 Assignment targets

Assignments MAY target: - Enterprise/tenant - Business unit - Team -
Environment - Agent type - Runtime - Individual agent - User group or
workload identity

### 10.2 Assignment example

``` yaml
apiVersion: agcp.dev/v1alpha1
kind: Assignment
metadata:
  id: agp://tenant/acme/assignment/prod-support-skills
spec:
  target:
    type: team
    id: platform-production-support
  resources:
    skills:
      - id: agp://tenant/acme/skill/production-incident-investigation
        version: 2.3.0
      - id: agp://tenant/acme/skill/change-risk-assessment
        version: 1.2.1
    capabilities:
      - incident-investigation
  constraints:
    environments: [production]
    agentLabels:
      role: support
  selection:
    mode: automatic
    priority: 100
  policy:
    onConflict: deny
    allowLocalOverride: false
```

### 10.3 Resolution rules

A resolver SHOULD produce a deterministic effective manifest for a
runtime/agent.

Recommended precedence: 1. Explicit deny and revocation. 2. Mandatory
enterprise policy. 3. Environment constraints. 4. Business-unit/team
assignment. 5. Agent-specific assignment. 6. Optional runtime
preference.

A more specific assignment MUST NOT override a mandatory deny. Conflicts
SHOULD resolve to deny unless an approved exception explicitly states
otherwise.

The resolved manifest MUST include: - resource IDs and immutable
versions - digests - source assignment IDs - policy version - resolution
timestamp - expiry/lease - denied or incompatible resources with reasons

### 10.4 Resolved manifest example

``` json
{
  "api_version": "agcp.dev/v1alpha1",
  "agent_id": "agp://tenant/acme/agent/prod-support-01",
  "runtime_id": "runtime://langgraph/prod",
  "assignment_revision": 42,
  "policy_revision": 18,
  "issued_at": "2027-01-01T10:00:00Z",
  "expires_at": "2027-01-01T10:15:00Z",
  "skills": [
    {
      "id": "agp://tenant/acme/skill/production-incident-investigation",
      "version": "2.3.0",
      "digest": "sha256:REPLACE_WITH_REAL_DIGEST",
      "required": true
    }
  ],
  "tools": [
    {
      "id": "monitoring.query",
      "access": "read"
    }
  ],
  "denied": [],
  "signature": {
    "algorithm": "deployment-defined",
    "value": "REDACTED_SIGNATURE"
  }
}
```

A runtime MUST NOT silently replace an exact version with a different
version. If it cannot satisfy the manifest, it reports incompatibility.

------------------------------------------------------------------------

## 11. Runtime registration and conformance

### 11.1 Runtime capability declaration

``` json
{
  "api_version": "agcp.dev/v1alpha1",
  "runtime_id": "runtime://example/langgraph-prod",
  "agent_ids": ["agp://tenant/acme/agent/prod-support-01"],
  "features": {
    "skill_discovery": true,
    "skill_distribution": true,
    "skill_selection_events": true,
    "skill_execution_events": true,
    "tool_authorization": true,
    "script_execution": false,
    "memory_read_events": true,
    "memory_write_events": true,
    "memory_gateway": false,
    "lifecycle_pause": true,
    "lifecycle_terminate": true,
    "policy_cache": true
  },
  "evidence": {
    "state": "verified",
    "method": "agcp-conformance-suite",
    "version": "1.0"
  }
}
```

A runtime MUST report `false` or `unknown` for unsupported features. It
MUST NOT claim enforcement merely because it can emit a policy event.

### 11.2 Runtime operations

Logical operation names: - `runtime.register` - `runtime.capabilities` -
`runtime.heartbeat` - `runtime.skills.sync` - `runtime.skill.loaded` -
`runtime.skill.selected` - `runtime.skill.completed` -
`runtime.skill.failed` - `runtime.capability.report` -
`runtime.lifecycle.request` - `runtime.lifecycle.acknowledge`

These may map to REST endpoints, MCP tools or adapter-specific APIs.

### 11.3 Runtime conformance levels

  -----------------------------------------------------------------------
  Level                               Requirements
  ----------------------------------- -----------------------------------
  L0 --- Inventory                    Register runtime and report
                                      metadata

  L1 --- Observe                      Emit agent/run/skill/tool events

  L2 --- Distribute                   Receive and apply approved
                                      assignments

  L3 --- Govern                       Enforce skill/assignment and tool
                                      policy through PEPs

  L4 --- Secure execution             Isolated script execution, artifact
                                      verification and evidence

  L5 --- Memory governance            Enforce memory operations,
                                      retention and deletion workflows
  -----------------------------------------------------------------------

Conformance is feature-specific. A runtime may be L3 for tool calls but
L0 for memory. The platform MUST show the per-domain matrix.

------------------------------------------------------------------------

## 12. Authorization protocol

### 12.1 Action vocabulary

Recommended canonical actions: - `agent.register`, `agent.delegate`,
`agent.pause`, `agent.resume`, `agent.terminate` - `skill.discover`,
`skill.fetch`, `skill.load`, `skill.execute` - `capability.use` -
`tool.discover`, `tool.invoke` - `plugin.connect`, `plugin.configure`,
`plugin.disconnect` - `script.fetch`, `script.execute` -
`memory.discover`, `memory.read`, `memory.search`, `memory.write`,
`memory.update`, `memory.delete`, `memory.export`, `memory.share` -
`policy.exception.request`, `policy.exception.approve`

Implementations MAY add namespaced actions.

### 12.2 Authorization request

``` json
{
  "api_version": "agcp.dev/v1alpha1",
  "request_id": "auth-req-9081",
  "tenant_id": "acme",
  "subject": {
    "type": "agent",
    "id": "agp://tenant/acme/agent/prod-support-01",
    "principal_id": "spiffe://acme/agents/prod-support-01"
  },
  "delegation_chain": [
    {"type": "user", "id": "user-456"},
    {"type": "agent", "id": "prod-support-01"}
  ],
  "action": "tool.invoke",
  "resource": {
    "type": "tool",
    "id": "ticket.create",
    "version": "1.0.0"
  },
  "context": {
    "environment": "production",
    "run_id": "run-771",
    "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736",
    "data_classification": "internal",
    "purpose": "incident-management",
    "approval_reference": null
  }
}
```

### 12.3 Authorization response

``` json
{
  "api_version": "agcp.dev/v1alpha1",
  "request_id": "auth-req-9081",
  "decision": "deny",
  "reason_code": "APPROVAL_REQUIRED",
  "policy_id": "production-ticket-change",
  "policy_version": "12",
  "obligations": [
    {"type": "require_human_approval"},
    {"type": "audit"}
  ],
  "decision_id": "decision-3381",
  "issued_at": "2027-01-01T10:03:00Z",
  "expires_at": "2027-01-01T10:03:30Z"
}
```

Allowed decisions: - `permit` - `deny` - `not_applicable` -
`indeterminate`

`indeterminate` MUST NOT be treated as permit. The PEP applies
action-specific fail-open/fail-closed rules.

### 12.4 Obligations

Examples: - `audit` - `require_human_approval` - `mask_fields` -
`limit_rows` - `restrict_columns` - `use_scoped_credential` -
`require_step_up_auth` - `deny_external_egress` - `redact_output` -
`limit_execution_time`

A PEP MUST enforce obligations it declares support for. If it cannot
satisfy a mandatory obligation, it MUST deny or return an explicit
enforcement failure.

### 12.5 Enforcement evidence

The PEP SHOULD emit: - decision ID - action/resource - authenticated
subject - permit/deny - obligations applied - target result -
enforcement status - timestamp - correlation IDs

A PDP decision alone is not proof that a protected operation was
enforced.

------------------------------------------------------------------------

## 13. Event protocol

### 13.1 Event envelope

AGCP events use a common envelope. Implementations MAY serialize this as
CloudEvents, but the fields below define the logical contract.

``` json
{
  "specversion": "1.0",
  "type": "agcp.skill.execution.completed",
  "source": "runtime://langgraph/prod",
  "id": "evt-001",
  "time": "2027-01-01T10:05:00Z",
  "subject": "agp://tenant/acme/agent/prod-support-01",
  "datacontenttype": "application/json",
  "tenant_id": "acme",
  "agent_id": "agp://tenant/acme/agent/prod-support-01",
  "runtime_id": "runtime://langgraph/prod",
  "run_id": "run-771",
  "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736",
  "data": {
    "skill_id": "agp://tenant/acme/skill/production-incident-investigation",
    "skill_version": "2.3.0",
    "digest": "sha256:REPLACE_WITH_REAL_DIGEST",
    "selected_by": "runtime",
    "status": "completed"
  }
}
```

### 13.2 Event naming

Recommended event families:

  -----------------------------------------------------------------------
  Family                              Examples
  ----------------------------------- -----------------------------------
  Agent                               `agent.discovered`,
                                      `agent.registered`,
                                      `agent.version.changed`

  Skill                               `skill.assigned`, `skill.loaded`,
                                      `skill.selected`,
                                      `skill.execution.started`,
                                      `skill.execution.completed`,
                                      `skill.execution.failed`,
                                      `skill.revoked`

  Capability                          `capability.declared`,
                                      `capability.observed`,
                                      `capability.verified`

  Tool                                `tool.invocation.started`,
                                      `tool.invocation.completed`,
                                      `tool.invocation.denied`

  Plugin                              `plugin.connected`,
                                      `plugin.scope.changed`,
                                      `plugin.revoked`

  Script                              `script.execution.started`,
                                      `script.execution.completed`,
                                      `script.execution.failed`,
                                      `script.execution.denied`

  Memory                              `memory.item.read`,
                                      `memory.item.created`,
                                      `memory.item.deleted`,
                                      `memory.access.denied`

  Policy                              `policy.decision`,
                                      `policy.published`,
                                      `policy.exception.approved`

  Lifecycle                           `agent.pause.requested`,
                                      `agent.pause.acknowledged`,
                                      `agent.terminated`

  Audit                               `governance.change.recorded`,
                                      `approval.completed`
  -----------------------------------------------------------------------

### 13.3 Event delivery

-   Producers SHOULD use at-least-once delivery.
-   Consumers MUST be idempotent using `id` or a documented idempotency
    key.
-   Events SHOULD include sequence numbers per producer where ordering
    matters.
-   Consumers MUST tolerate duplicates and out-of-order delivery.
-   Events MUST NOT contain raw secrets.
-   Sensitive prompts, memory contents and tool payloads SHOULD be
    omitted or redacted by default.
-   Retention and access controls MUST be applied to event data.

### 13.4 Relationship to OpenTelemetry

AGCP events complement OTel; they do not replace it.

-   OTel spans capture timing and technical execution.
-   AGCP events capture governance semantics, assignments, approvals,
    revocations and control outcomes.
-   Use W3C trace context and OTel trace IDs to correlate events with
    traces.
-   Do not duplicate every span as a governance event.

------------------------------------------------------------------------

## 14. Revocation and lifecycle

### 14.1 Revocation targets

Revocation can apply to: - A skill version - A skill assignment - A
capability assignment - A plugin or connector - A tool permission - A
script artifact - A memory store or access grant - An agent identity or
credential - A runtime registration

### 14.2 Revocation object

``` yaml
apiVersion: agcp.dev/v1alpha1
kind: Revocation
metadata:
  id: agp://tenant/acme/revocation/rvk-2027-0042
spec:
  target:
    type: skill-version
    id: agp://tenant/acme/skill/production-incident-investigation
    version: 2.3.0
  scope:
    tenant: acme
    environments: [production]
  effectiveAt: "2027-01-01T10:30:00Z"
  reason:
    code: security-advisory
    description: Withdraw this release pending investigation.
  requiredActions:
    - block-new-loads
    - invalidate-cached-manifest
    - report-runtime-acknowledgement
```

### 14.3 Revocation semantics

-   Revocation MUST have a unique ID, target, scope, reason and
    effective time.
-   Adapters MUST acknowledge receipt and report whether the action was
    applied.
-   A runtime that cannot unload a currently executing skill MUST report
    that limitation.
-   Revoking a skill MUST NOT be assumed to revoke tool permissions.
-   Revoking a plugin MUST include credential/session revocation where
    supported.
-   Revoking a memory grant MUST prevent future authorized access at the
    PEP; deletion is a separate workflow.
-   Revocation state MUST be reconciled after connector disconnection.
-   High-risk revocations SHOULD be pushed or polled with short bounded
    intervals.

### 14.4 Lifecycle action response

``` json
{
  "request_id": "life-req-51",
  "target_id": "agp://tenant/acme/agent/prod-support-01",
  "action": "pause",
  "status": "acknowledged",
  "effective": true,
  "limitations": [],
  "acknowledged_at": "2027-01-01T10:31:02Z"
}
```

Possible statuses: `requested`, `accepted`, `acknowledged`, `completed`,
`failed`, `unsupported`, `partially_completed`.

------------------------------------------------------------------------

## 15. Discovery protocol

### 15.1 Discovery sources

-   Runtime management APIs.
-   A2A Agent Cards.
-   MCP server catalogs and tool listings.
-   Cloud/SaaS vendor management APIs.
-   OTel telemetry and gateway logs.
-   Deployment manifests and container/orchestrator metadata.
-   Manual registration and owner attestations.

### 15.2 Discovery result

``` json
{
  "discovery_id": "disc-001",
  "resource": {
    "type": "agent",
    "id": "agp://tenant/acme/agent/support-assistant"
  },
  "source": {
    "adapter": "a2a-catalog-adapter",
    "uri": "https://agents.example.com/.well-known/agent-card.json"
  },
  "evidence": {
    "state": "discovered",
    "observed_at": "2027-01-01T08:00:00Z"
  },
  "confidence": "high",
  "reconciliation": {
    "status": "matched",
    "canonical_id": "agp://tenant/acme/agent/support-assistant"
  }
}
```

Discovery MUST preserve source and evidence. Conflicting discoveries
SHOULD create a reconciliation task rather than silently overwrite
trusted metadata.

------------------------------------------------------------------------

## 16. REST interface profile

The following endpoints are a recommended baseline. Implementations MAY
expose equivalent MCP tools or other transports.

  -------------------------------------------------------------------------------------------
  Method                  Endpoint                                    Purpose
  ----------------------- ------------------------------------------- -----------------------
  `POST`                  `/agcp/v1/runtimes/register`                Register runtime

  `GET`                   `/agcp/v1/runtimes/{id}/capabilities`       Read runtime feature
                                                                      declaration

  `POST`                  `/agcp/v1/runtimes/{id}/heartbeat`          Runtime heartbeat

  `GET`                   `/agcp/v1/assignments:resolve`              Resolve effective
                                                                      assignments

  `POST`                  `/agcp/v1/events`                           Submit governance
                                                                      events

  `GET`                   `/agcp/v1/skills`                           List visible skills

  `GET`                   `/agcp/v1/skills/{id}/versions/{version}`   Get exact skill
                                                                      manifest

  `POST`                  `/agcp/v1/authorization:decision`           Request authorization

  `POST`                  `/agcp/v1/revocations`                      Publish revocation

  `GET`                   `/agcp/v1/revocations:pending`              Fetch pending
                                                                      revocations

  `POST`                  `/agcp/v1/revocations/{id}:ack`             Acknowledge revocation

  `GET`                   `/agcp/v1/plugins`                          List governed plugins

  `GET`                   `/agcp/v1/memory-stores`                    List authorized memory
                                                                      stores

  `POST`                  `/agcp/v1/memory:authorize`                 Authorize memory
                                                                      operation
  -------------------------------------------------------------------------------------------

### 16.1 HTTP behaviour

-   Use standard HTTP status codes.
-   Use `409 Conflict` for version/assignment conflicts.
-   Use `401` for unauthenticated requests and `403` for authenticated
    but unauthorized requests.
-   Use `429` with retry guidance for rate limits.
-   Use `5xx` only for transient server failures.
-   Include a stable error code and request ID in error bodies.
-   Support pagination and filtering for list operations.
-   Use idempotency keys for operations that create or mutate state.
-   Require conditional updates (`ETag`/`If-Match` or equivalent) for
    mutable governance objects.

### 16.2 MCP mapping

An implementation MAY expose selected AGCP operations through MCP, for
example: - `agcp.skills.list` - `agcp.skills.get` -
`agcp.assignments.resolve` - `agcp.policy.authorize` -
`agcp.memory.search` - `agcp.memory.write`

MCP tool exposure does not remove the need for authentication,
per-operation authorization or PEP enforcement. Sensitive administrative
operations SHOULD NOT be exposed to general-purpose agents by default.

------------------------------------------------------------------------

## 17. Security and privacy requirements

A conforming AGCP implementation MUST:

1.  Authenticate management, runtime and connector requests.
2.  Bind tenant and principal identity to authenticated credentials.
3.  Enforce tenant isolation for all resources and events.
4.  Use TLS for network communication.
5.  Avoid raw secrets in manifests, events and audit logs.
6.  Separate skill instructions from authorization policy.
7.  Authorize each protected tool, plugin, script and memory operation.
8.  Record policy decision and enforcement evidence separately.
9.  Support immutable artifact versions and integrity digests.
10. Make revocation state available to compatible adapters.
11. Define behaviour when the PDP is unavailable.
12. Report unsupported controls honestly.

Implementations SHOULD additionally: - Sign manifests and published
artifacts. - Use short-lived credentials and automated rotation. - Apply
data minimization and configurable redaction. - Protect audit data with
separate roles and tamper-evident storage. - Scan packages and
scripts. - Support approval separation of duties. - Provide retention
and deletion workflows. - Detect anomalous access, unusual delegation
and policy-denial patterns.

------------------------------------------------------------------------

## 18. Worked enterprise example

### 18.1 Scenario

An enterprise operates 50 agents across: - Production support - Software
engineering - HR operations

Some agents use a framework with native skill folders. Others use MCP
tools. A few SaaS agents expose only vendor APIs. The enterprise wants
to distribute approved support skills, govern ticketing and monitoring
plugins, restrict scripts, and audit agent memory.

### 18.2 Central configuration

Platform Engineering publishes: - `production-incident-investigation`
v2.3.0 - `change-risk-assessment` v1.2.1

The support team receives these assignments in production. Engineering
agents do not receive the support-specific skill by default.

The ServiceNow plugin is approved for `ticket.read` and `ticket.create`,
but not administrative operations. The monitoring plugin is read-only.

A log collection script is approved with read-only network access to
monitoring endpoints and a bounded execution profile.

The support agent's memory store permits incident-related episodic
memory for a defined retention period. Export and cross-team sharing are
denied.

### 18.3 Execution

1.  Runtime authenticates with its workload identity.
2.  Runtime registers its feature declaration.
3.  Adapter resolves the agent's assignments.
4.  Runtime fetches the exact approved skill package and verifies
    digest.
5.  Runtime emits `skill.loaded` and `skill.selected`.
6.  Agent requests `monitoring.query`.
7.  Monitoring PEP requests an AGCP decision.
8.  PDP permits read-only query and returns audit obligation.
9.  Agent invokes `ticket.create`.
10. PEP denies because human approval is required.
11. Human approver approves a specific ticket action.
12. PEP obtains a new decision bound to the approval reference and
    permits the action.
13. Script runner verifies the script digest and permissions before
    execution.
14. Memory adapter authorizes a scoped memory search and records the
    retrieval event.
15. OTel spans and AGCP events correlate to one `run_id` and `trace_id`.

### 18.4 Administrator view

The administrator can answer: - Which agents loaded skill v2.3.0? -
Which agents are running a stale or unverified version? - Which plugin
operations were used? - Which tool invocations were denied or required
approval? - Which scripts executed, with what digest and result? - Which
memory stores were accessed, and for what purpose? - Which SaaS agents
are discovery-only because no enforcement interface exists? - Which
revocations have not been acknowledged?

### 18.5 Important limitation

For a SaaS agent that exposes no skill distribution API, no runtime
event stream and no protected tool boundary, AGCP can record its
declared metadata and whatever telemetry/vendor API is available. It
cannot truthfully claim that the central platform injected a skill,
observed every action or enforced its tool permissions.

------------------------------------------------------------------------

## 19. Conformance and certification

### 19.1 Adapter conformance

Every adapter SHOULD publish: - Adapter ID and version. - Supported AGCP
API versions. - Supported resource kinds. - Supported operations. -
Authentication method. - Evidence level for each feature. - Known
limitations. - Tested runtime/vendor versions.

### 19.2 Test categories

1.  Schema validation and unknown-field handling.
2.  Tenant isolation.
3.  Identity binding and delegation.
4.  Assignment resolution and deny precedence.
5.  Immutable version and digest verification.
6.  Authorization decision handling.
7.  PEP enforcement and obligation handling.
8.  Event idempotency and correlation.
9.  Revocation propagation and acknowledgement.
10. Script isolation and resource limits.
11. Memory access, retention, correction and deletion.
12. Offline policy-cache behaviour.

### 19.3 Conformance declaration example

``` yaml
apiVersion: agcp.dev/v1alpha1
kind: ConformanceReport
metadata:
  adapter: langgraph-runtime-adapter
  version: 1.2.0
spec:
  testedRuntime:
    name: LangGraph
    version: "tested-version"
  results:
    inventory: passed
    skillDistribution: passed
    skillSelectionEvents: passed
    toolAuthorization: passed
    scriptIsolation: not-supported
    memoryReadEvents: partial
    memoryDeletion: not-supported
    lifecyclePause: passed
  limitations:
    - "Runtime does not expose a native memory deletion API."
    - "Script execution is delegated to an external runner."
```

Do not use a single overall badge to conceal feature-specific gaps.

------------------------------------------------------------------------

## 20. Recommended implementation profile

### 20.1 Minimum viable AGCP profile

For an initial product release, implement:

-   `Agent`, `Runtime`, `Skill`, `Capability`, `Tool`, `Plugin`,
    `Assignment`, `Policy`, `Execution`, `Revocation`.
-   Skill package compatibility with Agent Skills.
-   REST management and runtime synchronization.
-   Runtime feature declaration.
-   Assignment resolution with deny precedence.
-   Authorization request/response contract.
-   Governance event envelope.
-   OTel trace correlation.
-   Plugin/tool operation inventory.
-   Script manifest and runner integration contract.
-   Basic memory store registration and access events.
-   Revocation and acknowledgement.

### 20.2 Later profile

Add: - Full memory item lineage and deletion orchestration. - OCI
artifact distribution. - Signed manifests and provenance attestations. -
A2A discovery and delegation mapping. - MCP Skills extension adapter. -
Advanced policy obligations and simulation. - Human approval
workflows. - Cross-runtime conformance suite. - Event streaming and
high-volume telemetry profile.

### 20.3 Suggested project structure

``` text
agcp/
  specification/
    core/
      resource-model.md
      identity-and-context.md
      assignment-resolution.md
      authorization.md
      events.md
      revocation.md
    profiles/
      skills.md
      capabilities.md
      tools-and-plugins.md
      scripts.md
      memory-governance.md
      runtime-conformance.md
    schemas/
      skill.schema.json
      capability.schema.json
      plugin.schema.json
      memory-store.schema.json
      authorization-request.schema.json
      authorization-response.schema.json
      event.schema.json
  adapters/
    rest/
    mcp/
    agentskills/
    a2a/
    opentelemetry/
    opa/
  conformance/
    test-cases/
    fixtures/
```

------------------------------------------------------------------------

## 21. Open design decisions before calling AGCP stable

The following should be resolved through implementation and
interoperability testing:

1.  Final identifier URI scheme and tenant scoping.
2.  Canonical package digest algorithm and archive normalization.
3.  Manifest signature format and trust-root distribution.
4.  Exact REST schemas and error catalogue.
5.  Event ordering and producer sequence semantics.
6.  Assignment conflict and exception precedence.
7.  Offline policy cache maximum age by action risk.
8.  Memory deletion acknowledgement semantics.
9.  Delegation-chain representation across A2A and OAuth token exchange.
10. Compatibility mapping to evolving Agent Skills and MCP Skills
    extension specifications.

The `v1alpha1` namespace is intentionally provisional. Publish
machine-readable JSON Schemas and reference implementations before
declaring a stable `v1` protocol.

------------------------------------------------------------------------

## 22. Summary

AGCP provides a common governance contract across heterogeneous agent
runtimes. It standardizes the enterprise control concepts that existing
agent, tool and telemetry protocols do not fully cover:

-   What is registered and trusted.
-   Which skills and capabilities are approved and assigned.
-   Which plugins, tools and scripts are allowed.
-   Which memory stores and operations are governed.
-   How protected actions are authorized and enforced.
-   How execution and governance events are correlated.
-   How assets, permissions and runtimes are revoked.
-   How integrations prove their actual support and limitations.

**The central rule is simple: distribution is not enforcement, discovery
is not verification, and a policy decision is not proof of
enforcement.**
