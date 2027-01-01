# OpenAGCP — Open Agent Governance & Capability Protocol

## Proposed Vendor-Neutral Specification

**Version:** 1.0.0-draft\
**Status:** Proposed interoperability specification\
**Date:** 1 January 2027\
**Wire profile:** `openagcp/v1alpha1`

------------------------------------------------------------------------

## 1. Status and terminology

OpenAGCP (Open Agent Governance & Capability Protocol) is a proposed protocol
contract for enterprise governance of heterogeneous AI agent ecosystems.

**OpenAGCP is not an existing industry standard.** It is designed to
complement existing standards and formats, not replace them.

This document follows RFC 2119 and RFC 8174 for normative uppercase terms. This document uses the key words **MUST**, **MUST NOT**, **REQUIRED**,
**SHOULD**, **SHOULD NOT**, **MAY** and **OPTIONAL** in their
conventional standards-document sense.

### 1.1 Design goals

OpenAGCP defines common contracts for: - Registering and describing agents,
skills, capabilities, tools, plugins and memory stores. - Assigning and
distributing approved assets to agents and runtimes. - Authorizing
sensitive operations. - Reporting selection, execution, memory and
policy events. - Revoking assets, assignments and permissions. -
Declaring adapter support and conformance.

OpenAGCP does not define: - A new agent runtime. - A new LLM or
agent-to-agent communication protocol. - A replacement for Agent Skills,
MCP, A2A, OpenTelemetry, OAuth/OIDC or OPA. - A universal method for
injecting instructions into every agent framework.

### 1.2 Existing standards relationship

| Area | Standards substrate | OpenAGCP role |
|---|---|---|
| Skill content | Agent Skills | Preserve SKILL.md and portable content; govern approved releases |
| Tools and resources | MCP | Discover tools and expose selected governance operations |
| Agent discovery | A2A | Import Agent Cards and task/delegation identifiers |
| Telemetry | OpenTelemetry / OTLP; W3C Trace Context | Correlate technical spans with governance events |
| API contracts | OpenAPI / JSON Schema | Versioned wire contracts |
| User identity | OpenID Connect | Human authentication, not resource authorization |
| OAuth | OAuth 2.0 + RFC 9700 security BCP; OAuth 2.1-aligned | Authorization Code + PKCE for human clients; no implicit/password grant |
| Delegation | RFC 8693; RFC 9068 | Verifiable, audience-specific delegated JWT access tokens |
| Token binding | RFC 8705 mTLS or RFC 9449 DPoP | Proof of possession at enforcement boundaries |
| Workload identity | SPIFFE JWT-SVID / X.509-SVID (optional) | Authenticate runtimes; not proof of user delegation |
| Policy | OPA or another PDP | Evaluate common policy input |
| Artifacts | OCI Image and Distribution specifications; SHA-256; RFC 8785 | Reproducible release identity and content verification |
| Signatures | Sigstore Cosign or trusted equivalent | Verify signed OCI manifest and publisher |
| Events | CloudEvents-compatible mapping | Governance-event envelope |

OAuth 2.1 is explicitly the design baseline, but as of 1 January 2027 the IETF document is still an Internet-Draft (revision 18, December 2026). Normative interoperable security requirements rely on published RFCs. Revisit the profile when OAuth 2.1 becomes an RFC. OpenAGCP is not a new identity provider or token format.

------------------------------------------------------------------------

## 2. Protocol architecture

OpenAGCP is a logical contract that may be transported over REST, MCP,
message/event transport or a runtime-specific adapter.

``` mermaid
flowchart TB
  REG["OpenAGCP Governance Registry"]
  ASSIGN["Assignment & Resolution"]
  PDP["Authorization / PDP"]
  STS["OAuth AS / STS"]
  BUD["Budget ledger"]
  OCI["OCI artifact registry"]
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
  PEP <--> BUD
  ADAPTER <--> STS
  ADAPTER --> OCI
  ADAPTER --> EVENTS
  PEP --> EVENTS
  EVENTS --> REG
```

### 2.1 Protocol roles

-   **Governance Authority (GA):** owns canonical registries,
    assignments, policy metadata and revocation state.
-   **Runtime Adapter (RA):** translates OpenAGCP contracts into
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

Additional roles:
- **Authorization Server / Security Token Service (AS/STS):** authenticates actors, performs RFC 8693 token exchange, issues or introspects access tokens and manages delegation revocation.
- **Budget Authority:** allocates, reserves and reconciles execution resources; can be a module backed by transactional PostgreSQL.
- **Trusted meter:** measures actual usage at a model, tool, script, memory or runtime boundary; records uncertainty and reservation identity.

A small self-hosted deployment can use one modular monolith plus PostgreSQL; use an existing IdP/AS and OCI-compatible registry rather than embedding custom cryptography. A local OCI layout is sufficient for a disconnected development environment; managed/distributed deployments use an OCI Distribution-compatible registry. The optional customer connector can synchronize signed assignments and act as/integrate with a PEP. No mandatory Kafka, graph database, service mesh or custom agent runtime is introduced.

### 2.2 Transport

OpenAGCP does not mandate one transport.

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

Examples: - `openagcp://tenant/acme/agent/incident-assistant` -
`openagcp://tenant/acme/skill/incident-investigation` -
`openagcp://tenant/acme/plugin/servicenow` -
`openagcp://tenant/acme/memory-store/support-memory`

A version identifies an immutable artifact revision. A mutable alias
such as `latest` MAY be used for discovery but MUST NOT be used as the
execution identity in audit records.

### 3.2 Tenant and identity context

Requests MUST be authenticated and bound server-side to the tenant, authenticated principal, principal type (human, agent, runtime, connector, service), request ID and timestamp. Where applicable carry agent/runtime/deployment identity, run ID, root run ID, parent run ID, trace/span ID, decision ID, delegation ID and budget ID. An identity asserted in an event is descriptive until verified by a trusted boundary.

Delegated protected actions MUST use an RFC 8693 exchange and verifiable access-token profile (§12.2). SPIFFE JWT-SVIDs or X.509-SVIDs MAY authenticate a workload to the AS/STS; they alone establish no human-delegated business permission. Never grant authority from an unsigned `delegation_chain`, trace baggage, prompt, capability declaration or memory. Do not store raw tokens. Telemetry may record validated subject/actor references and informational history with provenance; record missing identity as unknown.

### 3.3 Versioning

-   YAML resources use `apiVersion` and JSON operation messages use `api_version`; both use `openagcp/v1alpha1`. Reject unsupported versions.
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

## 4. OpenAGCP resource model

OpenAGCP defines these canonical resource kinds:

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
  `Policy`        Authorization, resource limits and governance rules
  `Assignment`    Binding between a target and an approved resource
  `Approval`      Human or automated governance decision
  `Execution`     Logical run and budget accounting
  `Delegation`    Verified authority transfer / grant reference
  `Budget`        Limits, reservations and usage for an execution scope
  `ConformanceReport` Adapter support and evidence
  `Revocation`    Withdrawal of an artifact, assignment or authority

------------------------------------------------------------------------

## 5. Skill package and manifest

### 5.1 Compatibility rule

OpenAGCP MUST NOT require a proprietary replacement for the Agent Skills
package format.

A skill MAY contain: - `SKILL.md` - references and documentation -
templates and assets - scripts

OpenAGCP governance metadata SHOULD be stored in a separate manifest or a
documented extension so that a basic Agent Skills consumer can still
read the skill instructions.

### 5.2 Skill manifest example

``` yaml
apiVersion: openagcp/v1alpha1
kind: Skill
metadata:
  id: openagcp://tenant/acme/skill/production-incident-investigation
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
    profile: OCSAP-1
    artifact:
      repository: registry.example.com/openagcp/skills/incident-investigation
      manifestDigest: "sha256:REPLACE_WITH_OCI_MANIFEST_DIGEST"
      layerDigest: "sha256:REPLACE_WITH_CANONICAL_TAR_DIGEST"
      configDigest: "sha256:REPLACE_WITH_GOVERNANCE_CONFIG_DIGEST"
      signaturePolicy: enterprise-skill-publishers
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
2.  Pin and verify the OCI manifest digest and canonical archive layer digest using §5.5–5.9; executable file digests are SHA-256 over exact raw bytes.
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

### 5.5 OpenAGCP Canonical Skill Artifact Profile (OCSAP-1)

OCI supplies content-addressed blobs and manifests; it does not define a deterministic serialization of arbitrary directories. The following baseline makes the same included files and approved metadata produce the same bytes in independent implementations. Other profiles require explicit negotiation. Do not treat a hash of a filesystem path or a mutable OCI tag as identity.

**Input.** A skill root containing `SKILL.md`, plus an explicit list of included regular files and an explicit set of executable paths. Paths are relative, case-sensitive ASCII only in this first profile: each slash-separated component matches `[A-Za-z0-9_][A-Za-z0-9._-]*`, maximum full path 100 bytes. Reject case-insensitive collisions, Windows reserved names (including extension-bearing CON/PRN/AUX/NUL/COM1–9/LPT1–9), trailing dots, duplicates, empty components, absolute paths, traversal, backslashes, special files, symlinks and hard links. Reject any ancestor/file conflict. No directory entries; parent directories are implicit. The input file list MUST enumerate all packaged references, scripts and assets; exclude VCS, temporary files and secrets by explicit allowlist. The exact bytes of each included file are retained, including line endings. No text normalization.

**Canonical tar encoding.** Construct an uncompressed POSIX ustar stream using exactly the following byte rules. Entries sorted by ascending ASCII path bytes; no PAX, GNU extensions, compression or directory records. Every header is exactly 512 bytes initialized to zero, with these offsets (zero-based):

| Field | Offset | Width | Encoding |
|---|---:|---:|---|
| name | 0 | 100 | ASCII path, NUL padding |
| mode | 100 | 8 | 7 zero-padded octal digits + NUL; 0644 or 0755 only |
| uid/gid | 108 / 116 | 8 each | zero as 7 octal digits + NUL |
| size | 124 | 12 | 11 octal digits + NUL; reject overflow |
| mtime | 136 | 12 | zero as 11 octal digits + NUL |
| checksum | 148 | 8 | compute unsigned sum of all header bytes with this field eight ASCII spaces; 6 octal digits + NUL + space |
| typeflag | 156 | 1 | ASCII `0` (regular file) |
| magic | 257 | 6 | ASCII `ustar` + NUL |
| version | 263 | 2 | ASCII `00` |
| devmajor/devminor | 329 / 337 | 8 each | zero as 7 octal digits + NUL |

All other bytes remain zero. Append exact file bytes, then zero padding to the next 512-byte boundary (none if already aligned). End the archive with exactly two 512-byte all-zero blocks; no further padding. The executable flag is retained only for explicitly approved entries. Compute `layerDigest = sha256:<64 lowercase hex>` over every archive byte. Extract with size/count/depth quotas into an empty restricted directory; validate the archive structure and file digests before use, do not follow links or overwrite existing files, and verify a repack against the expected layer digest.

### 5.6 OCI release profile and signed governance metadata

Publish OCSAP-1 content using an OCI Image Manifest (schemaVersion 2, mediaType `application/vnd.oci.image.manifest.v1+json`). Provisional artifact type `application/vnd.openagcp.skill.v1`. Exactly one layer with media type `application/vnd.openagcp.skill.v1.tar`. Config media type `application/vnd.openagcp.skill.config.v1+json`.

The config blob is RFC 8785 JCS canonical UTF-8 JSON describing the approved skill ID/version, profile, included/executable files, raw file/script digests, required capabilities/tools, execution permissions, runtime dependency pins and governance classification/constraints. It MUST bind all release-level security-relevant metadata. Mutable assignments, timestamps of observations, signature references and OCI manifest digest are excluded to avoid mutable/circular identity. Approval and assignment revisions remain external, independently authenticated records pointing to the exact manifest digest. The public resource envelope in §5.2 is a registry view: the signed config and layer are authoritative for immutable release content. A package with identical files but different approved permissions has a different config/manifest digest.

Manifest MUST be serialized using JCS, without optional annotations, subject or external URLs in this profile. Descriptor sizes are raw byte counts. All SHA-256 values are lowercase hex. Verify manifest bytes by pinned digest, then descriptor sizes, config digest, layer digest, canonicalization and entry digests. Transport may use HTTPS via OCI Distribution, ORAS or OCI layout; an OCI artifact is not a runnable container image.

### 5.7 Signatures, provenance and distribution

A governed executable or production skill release MUST be publisher-signed over its OCI manifest digest using Cosign/Sigstore or a compatible explicitly configured signing profile. Pin signer key or constrain trusted issuer and certificate identity (including repository/build identity where applicable); validate signature and applicable expiry/revocation and transparency or offline bundle policy. Air-gapped installations MAY use locally trusted keys and offline verification evidence. Never disable verification just because a registry is unreachable. Use separate publisher/reviewer controls; scanning, review and runtime policy still apply after verified signatures. Attach SBOM/provenance as separate attestations referring to the manifest digest (do not mutate the manifest). Any change to the signed config or archive requires a new immutable version and approval. Reject mismatched digest/identity or unknown signing profile; cache verified packages by digest and re-check assignment lease and revocation before execution.

### 5.8 Reproducibility fixture

This fixture demonstrates exact encoding and hashes; it is not an approved production skill or signature. The implementation excerpt below is intentionally small and handles the single known-safe example only. Production packagers MUST enforce all validation in §5.5.


```python
import hashlib, json

def sha(b):
    return "sha256:" + hashlib.sha256(b).hexdigest()

# For this ASCII-only fixture JCS equals sorted compact JSON.
def jcs_fixture(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")

files = {"SKILL.md": b"---\nname: hello\ndescription: Fixture skill.\n---\nHello.\n"}
archive = bytearray()
for path, data in sorted(files.items()):
    h = bytearray(512)
    def octal(offset, width, n):
        h[offset:offset+width] = format(n, "0%do" % (width-1)).encode() + b"\0"
    name = path.encode("ascii")
    h[:len(name)] = name
    for offset, width, n in [(100,8,0o644),(108,8,0),(116,8,0),
                             (124,12,len(data)),(136,12,0),
                             (329,8,0),(337,8,0)]:
        octal(offset,width,n)
    h[148:156] = b"        "
    h[156] = ord("0")
    h[257:263] = b"ustar\0"
    h[263:265] = b"00"
    h[148:156] = ("%06o" % sum(h)).encode() + b"\0 "
    archive += h + data + bytes((-len(data)) % 512)
archive += bytes(1024)
layer = bytes(archive)
config = jcs_fixture({
    "id": "openagcp://tenant/example/skill/hello",
    "version": "1.0.0", "profile": "OCSAP-1",
    "files": [{"path": p, "digest": sha(d), "executable": False}
              for p,d in sorted(files.items())],
    "requires": {"tools": [], "capabilities": []},
    "governance": {"classification": "public"},
    "scripts": []
})
def descriptor(media, blob):
    return {"mediaType": media, "size": len(blob), "digest": sha(blob)}
manifest = jcs_fixture({
    "schemaVersion": 2,
    "mediaType": "application/vnd.oci.image.manifest.v1+json",
    "artifactType": "application/vnd.openagcp.skill.v1",
    "config": descriptor("application/vnd.openagcp.skill.config.v1+json", config),
    "layers": [descriptor("application/vnd.openagcp.skill.v1.tar", layer)]
})
for name, blob in [("file", files["SKILL.md"]), ("layer", layer),
                   ("config", config), ("manifest", manifest)]:
    print(name, len(blob), sha(blob))
```

Expected output (computed and checked against the generated archive):

```text
file 55 sha256:cbf1631772576a220519236046c34622a93e2c10ffa90af9ace6c0ad6bf0c15a
layer 2048 sha256:40065abc5863f1634bfa0ec50bbfcdd4d9acdb9a1ea29a2ce8c5aefa3d3cdd45
config 312 sha256:b4d3dfe31632812bab78a5d48f93b6527e8c4dc5e71981593eb55ff3807c76a2
manifest 452 sha256:2cdb90b4995fc75bbe4a034f1b6ea3df27382089164a7e9c27fb6851134f251a
```

Use the exact canonical config and manifest output bytes (no trailing newline) as OCI blobs. A signature is created separately over the resulting manifest digest. Implementations MUST match the fixture hashes before claiming OCSAP-1 support. Tests MUST reject path traversal, duplicate paths, noncanonical padding, invalid modes, special entries, extra bytes, digest mismatch and changed governance config.

### 5.9 Local drift and rollback

Native skill-folder adapters MUST compare the actual installed content against the expected canonical digest where possible, report unverified integrity otherwise, and report a mismatched version as drift. Use atomic staging and switch, not in-place mutation during an active run. Rollback MUST select a still-approved, non-revoked immutable release. Distribution, loading, selection and actual protected execution remain separate evidence events.

------------------------------------------------------------------------

## 6. Capability model

A capability describes an ability, not a permission.

### 6.1 Capability manifest

``` yaml
apiVersion: openagcp/v1alpha1
kind: Capability
metadata:
  id: openagcp://tenant/acme/capability/incident-investigation
  name: incident-investigation
  version: 1.1.0
  owner: platform-engineering
spec:
  description: Investigate an incident and produce an evidence-backed summary.
  composition:
    skills:
      - id: openagcp://tenant/acme/skill/production-incident-investigation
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
apiVersion: openagcp/v1alpha1
kind: Tool
metadata:
  id: openagcp://tenant/acme/tool/ticket.create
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
apiVersion: openagcp/v1alpha1
kind: Plugin
metadata:
  id: openagcp://tenant/acme/plugin/servicenow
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
apiVersion: openagcp/v1alpha1
kind: Script
metadata:
  id: openagcp://tenant/acme/script/collect-service-logs
  version: 1.4.0
  owner: sre
spec:
  artifact:
    repository: registry.example.com/openagcp/scripts/collect-service-logs
    manifestDigest: "sha256:REPLACE_WITH_OCI_MANIFEST_DIGEST"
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

For a secure-execution conformance claim, a script runner MUST verify pinned artifact, interpreter/image and dependency digests and mandatory signature trust before execution, deny unapproved entrypoints/permissions and enforce configured isolation/resource bounds. A sandbox is not guaranteed solely by a container: use least privilege, no host mounts/sockets and a hardened runtime. A conforming secure script runner SHOULD: - Run in a separate isolated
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

OpenAGCP treats persistent agent memory as a governed data resource. Memory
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
apiVersion: openagcp/v1alpha1
kind: MemoryStore
metadata:
  id: openagcp://tenant/acme/memory-store/support-assistant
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
  "store_id": "openagcp://tenant/acme/memory-store/support-assistant",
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
apiVersion: openagcp/v1alpha1
kind: Assignment
metadata:
  id: openagcp://tenant/acme/assignment/prod-support-skills
spec:
  target:
    type: team
    id: platform-production-support
  resources:
    skills:
      - id: openagcp://tenant/acme/skill/production-incident-investigation
        version: 2.3.0
      - id: openagcp://tenant/acme/skill/change-risk-assessment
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
  "api_version": "openagcp/v1alpha1",
  "tenant_id": "acme",
  "agent_id": "openagcp://tenant/acme/agent/prod-support-01",
  "runtime_id": "runtime://langgraph/prod",
  "source_assignment_ids": ["openagcp://tenant/acme/assignment/prod-support-skills"],
  "assignment_revision": 42,
  "policy_revision": 18,
  "budget_profile_id": "prod-support-budget-v7",
  "revocation_revision": 12,
  "issued_at": "2027-01-01T10:00:00Z",
  "expires_at": "2027-01-01T10:15:00Z",
  "skills": [
    {
      "id": "openagcp://tenant/acme/skill/production-incident-investigation",
      "version": "2.3.0",
      "manifest_digest": "sha256:REPLACE_WITH_OCI_MANIFEST_DIGEST",
      "layer_digest": "sha256:REPLACE_WITH_CANONICAL_TAR_DIGEST",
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
    "format": "detached-jws",
    "key_id": "governance-signing-key-1",
    "value": "ILLUSTRATIVE_DETACHED_JWS"
  }
}
```

A runtime MUST NOT silently replace an exact version with a different
version. If it cannot satisfy the manifest, it reports incompatibility.

------------------------------------------------------------------------

**Effective manifest integrity.** For centrally enforced assignments, the GA MUST sign RFC 8785 canonical JSON of the resolved manifest excluding its `signature` member using a detached JWS (RFC 7515), with a pinned trust root and permitted algorithms. Include tenant, audience (runtime), agent, policy and assignment revisions, revocation revision, issue/expiry times and exact artifact digests. Pin the allowed JWS algorithm and verify the protected header and signature over the canonical payload; reject unprotected algorithm/key substitution. The adapter verifies signature, recipient, validity, freshness and monotonic revision; stale/replayed manifests MUST NOT re-enable revoked access. No self-asserted or unsigned assignment can elevate authority. Local assignment availability is not proof of resource authorization.

------------------------------------------------------------------------

## 11. Runtime registration and conformance

### 11.1 Runtime capability declaration

``` json
{
  "api_version": "openagcp/v1alpha1",
  "runtime_id": "runtime://example/langgraph-prod",
  "agent_ids": ["openagcp://tenant/acme/agent/prod-support-01"],
  "features": {
    "skill_discovery": true,
    "skill_distribution": true,
    "canonical_artifact_verification": true,
    "artifact_signature_verification": true,
    "rfc8693_delegation": true,
    "sender_constrained_tokens": true,
    "budget_enforcement": {"delegation_depth": true, "tool_calls": true, "tokens": false, "cost": false},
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

  L3 --- Govern                       Verify delegation and enforce skill/assignment and tool
                                      policy through PEPs

  L4 --- Bounded execution            Budget enforcement, isolated script execution, artifact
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

Additional canonical actions: `execution.start`, `execution.delegate`, `execution.cancel`, `model.invoke`, `budget.reserve`, `budget.settle`, `memory.correct`, `memory.expire`. Implementations MAY add namespaced actions.

### 12.2 Authorization request and mandatory cryptographic delegation profile

#### 12.2.1 OAuth profile and token chain

For a delegated protected operation, the authorization server (AS/STS) MUST issue the actor an audience-specific delegated access token using RFC 8693. Use the RFC 9068 JWT access-token profile in the baseline; select trusted issuer keys and permitted algorithms and require `typ=at+jwt`. Opaque tokens MAY be supported by a separately negotiated introspection profile (RFC 7662) returning equivalent verified claims. The AS MUST authenticate the requesting client/workload and validate the source grant and proof of authorized sub-delegation; a request naming another actor does not authorize that actor. OAuth human flows use Authorization Code + PKCE, HTTPS and RFC 9700; never use an ID token as a protected API access token.

The access token identifies the original subject (`sub`) and current actor (`act.sub` per RFC 8693). Nested historical `act` claims are strictly informational; they are NOT additional authorization grants and MUST NOT be used for access-control decisions. The trusted AS enforces delegation depth and scope/resource/action attenuation when issuing the token and binds a grant ID, root run, child run and budget lease in trusted claims or an authenticated grant record. Define these deployment claims in a collision-resistant namespace controlled by the AS (examples use `https://auth.example.com/openagcp`). The PEP reads current constraints from top-level signed claims or trusted grant state, never counts untrusted history elements to authorize delegation.

Each hop MUST authenticate the new workload and establish the parent grant's explicit right to delegate to it. An access token for API A is not a general transferable delegation ticket for API B. The AS MUST verify the presented exchange credential's audience/intended use, sender binding, lifetime, tenant and grant linkage. Issue a dedicated exchange grant or redeemable handle for the permitted recipient, not an unrelated bearer token; do not relay tokens intended for another resource. Children receive the intersection of original consent, parent authority, current actor rights, resource authorization and policy. No broadened scope, resource, purpose, budget or longer lifetime. Reject impersonation in the delegated profile, unknown actor, unauthorized next hop, expired/revoked grant or tenant mismatch. No self-issued delegation by agents. A scheduled autonomous agent may instead use an explicitly authorized service grant with no invented human initiator.

Tokens used by a governed PEP MUST be sender-constrained with RFC 8705 mTLS or RFC 9449 DPoP (including correct `cnf` verification, DPoP method/URI/token-hash/freshness/replay checks). A SPIFFE JWT-SVID can authenticate a workload to the STS (audience STS), but is not a business-delegation token or proof-of-possession on its own. X.509-SVID mTLS MAY authenticate the workload and support certificate binding if integrated with the AS. The runtime MUST NOT forward the user's bearer token or the prior actor's API token to a child.

#### 12.2.2 Example user → Agent A → Agent B → tool

```mermaid
sequenceDiagram
  participant U as User
  participant AS as IdP / OAuth STS
  participant A as Agent A
  participant B as Agent B
  participant P as Tool PEP
  U->>AS: Authorize scoped task
  AS-->>A: A-bound task grant
  A->>AS: Request permitted sub-delegation to B
  AS-->>B: B-bound redeemable exchange grant
  B->>AS: RFC 8693 exchange + B workload proof
  AS-->>B: Short-lived B-bound tool access token
  B->>P: Tool request + token + possession proof
  P->>P: Validate token, grant, operation and budget
  P-->>B: Execute only if permitted
```

The grant handoff above is an OpenAGCP deployment arrangement; RFC 8693 itself does not specify the task-handoff mechanism. The AS MUST authenticate B before redemption and restrict redemption to the approved grant, audience and task; the parent grant cannot be used as a general credential by B. Example form fields (placeholders; OAuth client authentication and sender constraint required separately):

```text
grant_type=urn:ietf:params:oauth:grant-type:token-exchange
subject_token=<STS-issued-exchange-grant-for-B>
subject_token_type=urn:ietf:params:oauth:token-type:jwt
actor_token=<B-workload-JWT-for-STS>
actor_token_type=urn:ietf:params:oauth:token-type:jwt
requested_token_type=urn:ietf:params:oauth:token-type:access_token
audience=urn:acme:monitoring-api
scope=monitoring.read
```

Illustrative decoded claims from the **issued** access token (not a signed token to transmit or trust):

```json
{
  "iss": "https://auth.example.com",
  "sub": "user-456",
  "aud": "urn:acme:monitoring-api",
  "client_id": "agent-b-client",
  "iat": 1798797600,
  "exp": 1798797900,
  "jti": "access-789",
  "scope": "monitoring.read",
  "act": {"sub": "spiffe://acme/agent-b", "act": {"sub": "spiffe://acme/agent-a"}},
  "cnf": {"jkt": "EXAMPLE_JWK_THUMBPRINT"},
  "https://auth.example.com/openagcp": {
    "tenant_id": "acme",
    "delegation_id": "deleg-b-21",
    "root_run_id": "run-771",
    "run_id": "run-772",
    "delegation_depth": 1,
    "budget_id": "budget-run-771",
    "purpose": "incident-management"
  }
}
```

#### 12.2.3 Validation at the PEP

The PEP MUST verify trusted issuer/keys, allowed algorithms and token type, signature, resource-specific audience, expiry and not-before if present, current subject/actor/client, proof of possession, token scopes, trusted grant constraints, tenant and applicable revocation. Check the actual requested resource/action/parameters against the current policy; never authorize based on nested actor history. Validate grant linkage and budget lease from trusted state, not request headers. Log issuer, subject/actor, grant and token identifier or keyed fingerprint, never token bytes. For high-risk operations require fresh revocation state; self-contained JWTs remain valid until expiration absent effective introspection/denylist or resource enforcement. Document maximum stale-token exposure. Use configured clock skew and token lifetime ceilings, neither supplied by the agent; check the signaled policy revision. Grant records and introspection must come from a trusted issuer/broker over authenticated transport. Token verification and budget allocation failures must not be converted to permits.

#### 12.2.4 Trusted PEP → PDP decision request

Only authenticated, authorized PEPs may submit a verified identity context to a remote PDP; the PDP MUST bind the requesting PEP to its allowed resource scope. If the PDP instead receives an end-user token directly, it independently validates a token intended for that service and derives context. Client-supplied identity fields MUST NOT override verified values.

```json
{
  "api_version": "openagcp/v1alpha1",
  "request_id": "auth-req-9081",
  "tenant_id": "acme",
  "verified_subject": {
    "subject_id": "user-456",
    "actor_id": "spiffe://acme/agent-b",
    "issuer": "https://auth.example.com",
    "audience": "urn:acme:monitoring-api",
    "client_id": "agent-b-client",
    "token_id": "access-789",
    "scopes": ["monitoring.read"],
    "delegation_id": "deleg-b-21",
    "delegation_depth": 1,
    "sender_constraint_verified": true
  },
  "action": "tool.invoke",
  "resource": {"type": "tool", "id": "monitoring.query", "version": "1.2.0"},
  "context": {
    "environment": "production",
    "root_run_id": "run-771",
    "run_id": "run-772",
    "budget_id": "budget-run-771",
    "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736",
    "purpose": "incident-management",
    "operation_digest": "sha256:ILLUSTRATIVE_CANONICAL_REQUEST_DIGEST",
    "approval_reference": null
  }
}
```

The operation digest binds canonicalized action, resource/version and security-relevant normalized parameters, under a published operation-specific normalization schema. The PEP MUST execute only the authorized operation, verify the permit is bound to the same authenticated actor, resource, parameters, budget and expiration, and re-evaluate on any material change; a permit for a read call cannot be replayed as a write.

### 12.3 Authorization response

``` json
{
  "api_version": "openagcp/v1alpha1",
  "request_id": "auth-req-9081",
  "decision": "permit",
  "reason_code": "READ_ALLOWED",
  "policy_id": "production-monitoring-read",
  "policy_version": "12",
  "obligations": [
    {"type": "reserve_budget"},
    {"type": "audit"}
  ],
  "decision_id": "decision-3381",
  "operation_digest": "sha256:ILLUSTRATIVE_CANONICAL_REQUEST_DIGEST",
  "budget_id": "budget-run-771",
  "issued_at": "2027-01-01T10:03:00Z",
  "expires_at": "2027-01-01T10:03:30Z"
}
```

Allowed decisions: - `permit` - `deny` - `not_applicable` -
`indeterminate`

`indeterminate` and `not_applicable` MUST NOT authorize a protected action. High-risk operations fail closed. A previously issued, still-valid bounded offline permit MAY authorize a low-risk operation only under explicitly configured policy with a local leased budget and current-enough revocation state; it is not a new permit inferred from an indeterminate decision.

### 12.4 Obligations

Examples: - `audit` - `require_human_approval` - `mask_fields` -
`limit_rows` - `restrict_columns` - `use_scoped_credential` -
`require_step_up_auth` - `deny_external_egress` - `redact_output` -
`limit_execution_time`, `reserve_budget`, `enforce_rate_limit`

A PEP MUST enforce obligations it declares support for. If it cannot
satisfy a mandatory obligation, it MUST deny or return an explicit
enforcement failure.

### 12.5 Enforcement evidence

The PEP SHOULD emit: - decision ID - action/resource - authenticated
subject - permit/deny - obligations applied - target result -
enforcement status - timestamp - correlation IDs

A PDP decision alone is not proof that a protected operation was
enforced. A required approval MUST bind the approving principal, target operation digest, actor, resource, run, decision/policy revision and expiry, and be validated at the PEP. No reusable broad approval; high-risk changes require distinct approver and requester. An authenticated approval does not waive a hard budget or other authorization constraints.

------------------------------------------------------------------------

### 12.6 Execution guardrails — policy, budget and execution resources

A hard budget is enforced before an operation starts at the boundary that meters and/or controls that operation. Threshold alerts are advisory, not enforcement. A policy MAY require a dimension to be hard; if the runtime cannot enforce it, refuse that execution or obtain an explicit separately approved advisory profile. Permit rules never bypass required limits.

#### Resource and cost vocabulary

| Field | Units / scope |
|---|---|
| max_delegation_depth | Integer hops; root = 0; child = parent + 1 |
| max_child_runs | Count of child starts, aggregate in run-tree |
| max_tool_calls_per_run | Count of admitted invocation attempts; use run-tree scope to cover children |
| max_model_calls_per_run | Count of admitted inference attempts |
| max_tool_calls_per_minute | Sliding 60-second window, across chosen scope |
| max_input_tokens, max_output_tokens, max_total_tokens | Cumulative provider-normalized token count, no double counting |
| max_cost_micros, currency | Integer millionths of ISO 4217 currency unit; no implicit FX |
| max_duration_seconds | Wall-clock seconds from trusted root start, includes wait/approval |
| max_retries_per_operation | Count of retry attempts linked to stable operation ID |
| max_parallel_tasks | Simultaneously active leased tasks |
| max_memory_reads, max_memory_writes | Count of admitted attempts |
| max_script_cpu_ms, max_script_memory_bytes | Per invocation / explicitly specified scope |

Limits are non-negative integers within interoperable safe integer range; zero prohibits that dimension, absent means no limit from that policy (not from every policy). All applicable ancestor, agent, tenant, environment and operation constraints apply simultaneously; for same scope/dimension use minimum. Run-tree includes root and all descendants, never creates a fresh root upon retry or delegation.

```yaml
apiVersion: openagcp/v1alpha1
kind: Policy
metadata:
  id: prod-support-budget
  version: 7
spec:
  target:
    environment: production
    agentIds: [prod-support-01]
  budget:
    scope: run-tree
    enforcement: hard
    currency: USD
    limits:
      max_delegation_depth: 3
      max_child_runs: 8
      max_tool_calls_per_run: 40
      max_tool_calls_per_minute: 20
      max_model_calls_per_run: 30
      max_input_tokens: 120000
      max_output_tokens: 30000
      max_total_tokens: 150000
      max_cost_micros: 5000000
      max_duration_seconds: 900
      max_retries_per_operation: 2
      max_parallel_tasks: 4
      max_memory_reads: 30
      max_memory_writes: 5
    onExhaustion: deny-and-cancel
    unknownUsage: deny
```

The budget constrains grants; it does not itself permit tools. A monetary cap is hard only when metered components have a conservative enforceable upper bound covering applicable input/output tokens, cached/reasoning tokens as billed, tool charges, retries and relevant fees. Pin prices and currency with provenance and effective version; reserve worst-case charges and provider output limit **before** dispatch. Unknown or delayed unbounded charges cannot be accurately hard-capped; deny under hard policy or mark estimated/advisory with explicitly permitted risk. Cost may differ from billing totals (taxes, external services, price changes). Record provider-reported versus estimated vs unreconciled usage separately. Cancellation of a remote call is best-effort unless its boundary confirms completion.

```json
{
  "api_version": "openagcp/v1alpha1",
  "kind": "Execution",
  "id": "run-771",
  "root_run_id": "run-771",
  "parent_run_id": null,
  "state": "running",
  "budget": {
    "id": "budget-run-771",
    "scope": "run-tree",
    "policy_revision": 7,
    "currency": "USD",
    "pricing_revision": "provider-approved-2027-01",
    "limits": {"max_tool_calls_per_run": 40, "max_total_tokens": 150000, "max_cost_micros": 5000000},
    "committed": {"tool_calls": 11, "total_tokens": 38400, "cost_micros": 1140000},
    "reserved": {"tool_calls": 2, "total_tokens": 6000, "cost_micros": 200000},
    "available": {"tool_calls": 27, "total_tokens": 105600, "cost_micros": 3660000}
  }
}
```

#### Reservation and settlement protocol

A budget authority MUST atomically allocate all affected dimensions across applicable scopes before dispatch, respecting the identity/authorization decision, exact operation, parent lease, root deadline and policy revision. PostgreSQL transactions with ordered row locks or serializable transactions with retry are sufficient to start; check all limits and persist the reservation/outbox in one transaction. A multi-node deployment with independent in-memory counters is not safe.

1. PEP derives a stable operation/attempt ID and requests `reserve` using an idempotency key bound to tenant, budget, run, action, resource and operation digest. An identical retry returns the same result; different payload with same key returns conflict.
2. Budget Authority reserves the worst-case usage vector; count admitted attempts even on downstream failure. Use one transaction for rate-window, cost, token and concurrency reservations. If any dimension fails, reserve none. Each child gets a sub-allocation counted against parent availability; parent and child cannot spend the same capacity.
3. PEP dispatches only once with a valid reservation bound to operation, expiry and authenticated boundary; downstream idempotency is independently required for external side effects. Persist dispatch state durably; never blindly retry a non-idempotent call after lost response.
4. Trusted meter settles actual usage (including failed/retried work), returns unused reserved capacity, releases task slots when completion/cancellation is confirmed, and emits evidence. A settle retry is idempotent; a conflicting settlement requires reconciliation. If actual usage exceeds the bound, account actual usage, mark overrun, deny new work and alert.
5. On expiry or uncertain dispatch, do not refund a reservation that may already have been spent. Quarantine/hold worst-case usage until verified completion or explicit conservative settlement. Expiry prevents new dispatch. An undispatched reservation can be released only with proof. Do not reset a run-tree budget on retries or reconnect.
6. On exhaustion, deny new work, propagate a cancel signal to children, and expose `cancel_requested`, `stopped`, `partial` or `unsupported` truthfully. Exempt only a narrowly authorized cleanup action with a separately bounded budget. Expired parent leases cannot authorize new work.

Example reserve body (other limits are resolved on the server, not supplied by the agent):

```json
{
  "api_version": "openagcp/v1alpha1",
  "budget_id": "budget-run-771",
  "run_id": "run-772",
  "operation_id": "model-call-9-attempt-1",
  "decision_id": "decision-model-9",
  "operation_digest": "sha256:ILLUSTRATIVE_MODEL_REQUEST_DIGEST",
  "estimate": {"model_calls": 1, "input_tokens": 4000, "output_tokens": 2000, "total_tokens": 6000, "cost_micros": 200000},
  "pricing_revision": "provider-approved-2027-01"
}
```

For this model-call example, `decision-model-9` denotes a fresh model-operation permit; a tool-read permit from §12.2 cannot be reused. Idempotency-Key sent as HTTP header. Successful reserve returns reservation ID, lease expiry, authorized vector, policy revision and status `reserved`; denial returns reason `BUDGET_EXHAUSTED`, `UNMETERED_OPERATION`, `STALE_POLICY` or other explicit reason. Settle references reservation ID, actual usage, dispatch/result status and meter evidence. Rate-limit rejection MAY use HTTP 429; permanent exhaustion is an explicit policy denial. A child allocation is a lease against the parent, with unused capacity return governed by the same rules.

#### Budget and loop enforcement coverage

Runtime limits execution depth, child count, repeated identical task/tool patterns and retries, elapsed time and concurrency. Model gateway/provider PEP meters inference requests/tokens; tool/API/MCP PEP meters attempts/rates; script sandbox enforces time/CPU/memory and output limits; memory provider meters memory calls. Do not impose a universal model-specific tokenizer; preserve billing usage categories and pinned pricing. Agent-emitted counts alone are advisory. For a disconnected customer connector use a non-overlapping, expiring sub-budget lease backed by a local durable ledger; no global unlimited offline spending. If no eligible lease exists, deny hard-budget work. Detect suspicious loops using repeated normalized operation/task fingerprints as optional anomaly telemetry; hard bounds remain deterministic.

------------------------------------------------------------------------

## 13. Event protocol

### 13.1 Event envelope

OpenAGCP events use a common envelope. Implementations MAY serialize this as
CloudEvents, but the fields below define the logical contract.

``` json
{
  "specversion": "1.0",
  "type": "openagcp.skill.execution.completed",
  "source": "runtime://langgraph/prod",
  "id": "evt-001",
  "time": "2027-01-01T10:05:00Z",
  "subject": "openagcp://tenant/acme/agent/prod-support-01",
  "datacontenttype": "application/json",
  "tenant_id": "acme",
  "agent_id": "openagcp://tenant/acme/agent/prod-support-01",
  "runtime_id": "runtime://langgraph/prod",
  "run_id": "run-771",
  "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736",
  "data": {
    "skill_id": "openagcp://tenant/acme/skill/production-incident-investigation",
    "skill_version": "2.3.0",
    "manifest_digest": "sha256:REPLACE_WITH_OCI_MANIFEST_DIGEST",
    "layer_digest": "sha256:REPLACE_WITH_CANONICAL_TAR_DIGEST",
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

Additional event types (wire prefix `openagcp.`): `delegation.issued`, `delegation.denied`, `delegation.revoked`, `artifact.verification.failed`, `assignment.drift.detected`, `execution.budget.reserved`, `execution.budget.settled`, `execution.budget.exhausted`, `execution.budget.overrun`, `execution.cancel.requested`, `execution.cancel.acknowledged`.

```json
{
  "type": "openagcp.execution.budget.exhausted",
  "id": "evt-budget-441",
  "time": "2027-01-01T10:15:00Z",
  "source": "budget-authority://acme",
  "tenant_id": "acme",
  "run_id": "run-772",
  "data": {
    "root_run_id": "run-771",
    "budget_id": "budget-run-771",
    "dimension": "max_tool_calls_per_run",
    "limit": 40,
    "committed": 40,
    "reserved": 0,
    "action": "deny-and-cancel",
    "policy_revision": 7,
    "enforcement_status": "new_dispatch_denied"
  }
}
```

For actual events include the complete §13.1 envelope. Only trusted PEP/meter/AS sources can attest enforcement, budget settlement or delegation; agent-reported values are unverified observations. When mapping to CloudEvents, use conforming lowercase extension names (e.g. `tenantid`, `runid`, `traceid`) or nest nonstandard fields in `data`; do not claim raw underscored fields are compliant CloudEvents extensions.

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

OpenAGCP events complement OTel; they do not replace it.

-   OTel spans capture timing and technical execution.
-   OpenAGCP events capture governance semantics, assignments, approvals,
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
credential - A runtime registration - A delegation grant or execution budget lease

### 14.2 Revocation object

``` yaml
apiVersion: openagcp/v1alpha1
kind: Revocation
metadata:
  id: openagcp://tenant/acme/revocation/rvk-2027-0042
spec:
  target:
    type: skill-version
    id: openagcp://tenant/acme/skill/production-incident-investigation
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

For delegated credentials, revoke the underlying grant and descendant grants through the AS and propagate revocation to PEPs and connectors. Use RFC 7009 where supported, RFC 7662 introspection/denylist and short lifetimes as appropriate. RFC 8693 does not automatically revoke exchanged tokens when the source grant changes. Require fresh state for sensitive operations; cached permits expire and must not override a known revocation. Invalidate assignments and reservations for future dispatch; settle already-dispatched operations and track cancellation truthfully. Receipt is not proof of application.

### 14.4 Lifecycle action response

``` json
{
  "request_id": "life-req-51",
  "target_id": "openagcp://tenant/acme/agent/prod-support-01",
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
    "id": "openagcp://tenant/acme/agent/support-assistant"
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
    "canonical_id": "openagcp://tenant/acme/agent/support-assistant"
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
  `POST`                  `/openagcp/v1alpha1/runtimes/register`                Register runtime

  `GET`                   `/openagcp/v1alpha1/runtimes/{id}/capabilities`       Read runtime feature
                                                                      declaration

  `POST`                  `/openagcp/v1alpha1/runtimes/{id}/heartbeat`          Runtime heartbeat

  `GET`                   `/openagcp/v1alpha1/assignments:resolve`              Resolve effective
                                                                      assignments

  `POST`                  `/openagcp/v1alpha1/events`                           Submit governance
                                                                      events

  `GET`                   `/openagcp/v1alpha1/skills`                           List visible skills

  `GET`                   `/openagcp/v1alpha1/skills/{id}/versions/{version}`   Get exact skill
                                                                      manifest

  `POST`                  `/openagcp/v1alpha1/authorization:decision`           Request authorization

  `POST`                  `/openagcp/v1alpha1/revocations`                      Publish revocation

  `GET`                   `/openagcp/v1alpha1/revocations:pending`              Fetch pending
                                                                      revocations

  `POST`                  `/openagcp/v1alpha1/revocations/{id}:ack`             Acknowledge revocation

  `GET`                   `/openagcp/v1alpha1/plugins`                          List governed plugins

  `GET`                   `/openagcp/v1alpha1/memory-stores`                    List authorized memory
                                                                      stores

  `POST`                  `/openagcp/v1alpha1/memory:authorize`                 Authorize memory
                                                                      operation
  -------------------------------------------------------------------------------------------

Budget and delegation additions:

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/openagcp/v1alpha1/budgets/{id}:reserve` | Atomic reservation for exact approved operation |
| POST | `/openagcp/v1alpha1/reservations/{id}:settle` | Trusted usage settlement |
| POST | `/openagcp/v1alpha1/reservations/{id}:release` | Release proven-undispatched allocation |
| GET | `/openagcp/v1alpha1/budgets/{id}` | Usage/lease/coverage state |
| POST | `/openagcp/v1alpha1/executions/{id}:cancel` | Request cancellation and track outcome |
| POST | AS token endpoint (discovered via OAuth metadata) | RFC 8693 exchange (not a custom OpenAGCP token endpoint) |

All endpoints MUST authenticate and authorize caller, tenant and resource. IDs in paths are URL-safe encoded opaque resource keys; the registry maps them to canonical URIs. Management APIs MUST NOT be callable by an ordinary agent merely because an MCP endpoint exposes them.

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

An implementation MAY expose selected OpenAGCP operations through MCP, for
example: - `openagcp.skills.list` - `openagcp.skills.get` -
`openagcp.assignments.resolve` - `openagcp.policy.authorize` -
`openagcp.memory.search` - `openagcp.memory.write`

MCP tool exposure does not remove the need for authentication,
per-operation authorization or PEP enforcement. Sensitive administrative
operations SHOULD NOT be exposed to general-purpose agents by default.

------------------------------------------------------------------------

## 17. Security and privacy requirements

A conforming OpenAGCP implementation MUST:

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

Additional mandatory requirements for a claim of governed enforcement:
- RFC 8693 delegation, sender-constrained token validation and no reliance on unsigned identity chains; deny privilege expansion.
- Verify OCSAP-1 artifact bytes, signed immutable release configuration, publisher and effective assignment at supported boundaries; reject drift.
- Enforce hard resource and cost policies via atomic reserve/settle where advertised. Reject unmeterable hard dimensions, report uncertainty and cancellation gaps.
- Validate signed local leases, revocation freshness and fail-closed behavior; protect the decision, artifact and budget services from bypass and untrusted connector assertions.
- Treat memory content, plugin metadata and skills as untrusted inputs. They cannot change identity, authorization or resource limits. Apply retrieval-time policy and deletion controls separately.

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
7.  Monitoring PEP requests an OpenAGCP decision.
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
15. OTel spans and OpenAGCP events correlate to one `run_id` and `trace_id`.

**Additional OpenAGCP workflow:** publish the approved skill by canonical OCI manifest digest with a verified signature; assign it through a signed lease. User authorizes Agent A through the IdP; Agent B redeems an explicitly bounded grant via RFC 8693 and receives a sender-constrained token for the monitoring API. Its run inherits the root execution budget (depth 3, 40 total tool attempts, USD 5 maximum metered cost). An invocation reserves the maximum possible usage before dispatch. A separate ticket-write decision with action-bound approval is required. When attempts reach 40, the PEP denies additional calls and requests child cancellation, then logs acknowledged versus unsupported controls. Unobserved model usage is never assumed zero.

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
event stream and no protected tool boundary, OpenAGCP can record its
declared metadata and whatever telemetry/vendor API is available. It
cannot truthfully claim that the central platform injected a skill,
observed every action or enforced its tool permissions.

------------------------------------------------------------------------

## 19. Conformance and certification

### 19.1 Adapter conformance

Every adapter SHOULD publish: - Adapter ID and version. - Supported OpenAGCP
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

Additional mandatory tests for the respective advertised profiles:

- Reject forged actor/history, incorrect issuer/audience/type, expired/revoked token, wrong sender certificate/DPoP key, replayed proof, unsupported token class, unauthorized child actor and scope/expiry escalation.
- Test two independent AS implementations for RFC 8693 and RFC 9068 interoperability; verify nested `act` history cannot convey additional rights.
- Run OCSAP-1 fixture in at least two independent packagers; verify exact archive/config/manifest digests, signature issuer/key mismatch and altered permissions. Reject archive traversal, links, malformed headers and tampered metadata.
- Start parallel child operations near remaining budget; prove no overspend of reservations; test idempotent retries, stale leases, lost response after dispatch, settlement overrun, child accounting, rate windows, expiry, offline leases and cancellation limitations.
- Verify advisory versus hard budget indication and unknown provider cost handling.

### 19.3 Conformance declaration example

``` yaml
apiVersion: openagcp/v1alpha1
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
    canonicalArtifactDigest: passed
    artifactSignature: passed
    rfc8693Delegation: passed
    senderConstraint: passed
    budgetToolCalls: passed
    budgetCost: partial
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

### 20.1 Minimum viable OpenAGCP profile

Implement inventory and observation independently, then deliver a real governed path through one compatible runtime:
- Retain all previous resource types; add Delegation and Budget, signed assignments and revocation.
- Agent Skills-compatible packages using OCSAP-1, OCI registry/layout and verified signing for production/executable releases.
- REST management and synchronization, MCP exposure where supported, OpenTelemetry correlation.
- OAuth AS/STS adapter implementing RFC 8693, JWT access-token validation and mTLS or DPoP binding for delegated protected actions.
- One protected tool/PEP, one script runner and one memory adapter; operation-specific authorization and audit.
- Atomic PostgreSQL budget ledger with tool/model calls, depth, child count, deadlines and cost/token ceilings wherever predictable and metered; no hard claim for unsupported dimensions.
- Approval, assignment, drift, plugin/tool inventory, memory access events, revocations and per-feature conformance.

Small deployment: monolith + PostgreSQL; reuse existing OAuth AS, artifact registry or local OCI layout, and optional connector, PEP/runner. No mandatory streaming broker or dedicated analytics database. In observation-only mode, external opaque agents may still be listed without token-exchange or execution control.

### 20.2 Later profile

Add broad runtime and SaaS adapters, advanced memory lineage/deletion, scalable telemetry stores when measured need arises, external policy integration, tenant quotas, signed provenance/SBOMs, SPIFFE federation, A2A/MCP mappings and independent public conformance test harness. Distributed ledger implementation MAY vary but MUST preserve atomic budget invariants before advertising hard enforcement.

### 20.3 Suggested project structure

``` text
openagcp/
  specification/
    core/
      resource-model.md
      identity-and-delegation.md
      artifact-canonicalization.md
      execution-budgets.md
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
      budget.schema.json
      reservation.schema.json
      execution.schema.json
  adapters/
    rest/
    mcp/
    agentskills/
    a2a/
    opentelemetry/
    opa/
    oauth-token-exchange/
    oci/
    cosign/
  conformance/
    test-cases/
    fixtures/
      ocsap-1/
```

------------------------------------------------------------------------

## 21. Open design decisions before calling OpenAGCP stable

The design resolves baseline delegation, budget semantics and canonical OCI packing in this draft; verification across independent implementations remains necessary.

1. Complete project name, URI/media type, domain, repository, trademark and package clearance; define open-spec governance, compatibility and licensing.
2. Publish normative JSON Schemas, OpenAPI descriptions, signed assignment and operation-specific canonicalization schemas, precise reason-code catalogue and profile negotiation.
3. Publish independent OCSAP-1 implementations and test vectors, registry/signature interoperability and trust-root rotation tests.
4. Define production AS trust configuration and interoperable grant-handoff profile across at least two providers; validate RFC 8693/RFC 9068, sender constraint and revocation.
5. Prove transactional budget concurrency, provider accounting and offline lease reconciliation; review cost uncertainty and rollback/retry behavior.
6. Validate memory deletion/derived-store acknowledgements; compatibility mapping for Agent Skills, MCP and A2A; test external agent coverage.
7. Independent security review, threat model and protocol conformance testing before stable v1. Until then use provisional `openagcp/v1alpha1`.

------------------------------------------------------------------------

## 22. Summary

OpenAGCP provides a common governance contract across heterogeneous agent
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

**The central rule is simple: distribution is not enforcement, discovery is not verification, a policy decision is not proof of enforcement, a delegation history is not authority, and a dashboard is not a budget control.**

## 23. Normative and supporting references

Authoritative links (status reviewed 1 January 2027). Draft or provisional profiles remain explicitly identified above.

- [RFC 8693: OAuth 2.0 Token Exchange](https://www.rfc-editor.org/rfc/rfc8693)
- [RFC 9700: Best Current Practice for OAuth 2.0 Security](https://www.rfc-editor.org/rfc/rfc9700)
- [OAuth 2.1 Internet-Draft, revision 18](https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/18/)
- [RFC 9068: JWT Profile for OAuth 2.0 Access Tokens](https://www.rfc-editor.org/rfc/rfc9068)
- [RFC 8705: OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens](https://www.rfc-editor.org/rfc/rfc8705)
- [RFC 9449: OAuth 2.0 Demonstrating Proof of Possession](https://www.rfc-editor.org/rfc/rfc9449)
- [RFC 7662: Token Introspection](https://www.rfc-editor.org/rfc/rfc7662)
- [RFC 7009: Token Revocation](https://www.rfc-editor.org/rfc/rfc7009)
- [RFC 7515: JSON Web Signature](https://www.rfc-editor.org/rfc/rfc7515)
- [RFC 8785: JSON Canonicalization Scheme](https://www.rfc-editor.org/rfc/rfc8785)
- [SPIFFE JWT-SVID specification](https://spiffe.io/docs/latest/spiffe-specs/jwt-svid/)
- [OCI image manifest](https://github.com/opencontainers/image-spec/blob/main/manifest.md)
- [OCI content descriptors](https://github.com/opencontainers/image-spec/blob/main/descriptor.md)
- [OCI distribution specification](https://github.com/opencontainers/distribution-spec)
- [Sigstore Cosign](https://docs.sigstore.dev/cosign/)
- [Agent Skills specification](https://agentskills.io/specification)
- [MCP](https://modelcontextprotocol.io/) · [A2A](https://a2a-protocol.org/)
- [OpenTelemetry](https://opentelemetry.io/docs/) · [W3C Trace Context](https://www.w3.org/TR/trace-context/)
- [Open Policy Agent](https://www.openpolicyagent.org/docs/) · [CloudEvents](https://cloudevents.io/)

All OpenAGCP-specific schemas, names, examples and conformance profiles are original proposals. Placeholder signatures, tokens, digests (except the reproducibility fixture) and endpoints are illustrative, not live credentials or executable production configuration.
