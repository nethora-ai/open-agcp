# Enterprise governance scenario

## Scenario

An enterprise operates 50 agents across:

- Production support
- Software engineering
- HR operations

Some agents use a framework with native skill folders. Others use MCP
tools. A few SaaS agents expose only vendor APIs. The enterprise wants
to distribute approved support skills, govern ticketing and monitoring
plugins, restrict scripts, and audit agent memory.

## Central configuration

Platform Engineering publishes:

- `production-incident-investigation` v2.3.0
- `change-risk-assessment` v1.2.1

The support team receives these assignments in production. Engineering
agents do not receive the support-specific skill by default.

The ServiceNow plugin is approved for `ticket.read` and `ticket.create`,
but not administrative operations. The monitoring plugin is read-only.

A log collection script is approved with read-only network access to
monitoring endpoints and a bounded execution profile.

The support agent's memory store permits incident-related episodic
memory for a defined retention period. Export and cross-team sharing are
denied.

## Execution

1.  Runtime authenticates with its workload identity.
2.  Runtime registers its feature declaration.
3.  Adapter resolves the agent's assignments.
4.  Runtime fetches the exact approved skill package and verifies
    digest.
5.  Runtime emits `openagcp.skill.loaded` and `openagcp.skill.selected`.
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

## Administrator view

The administrator can answer:

- Which agents loaded skill v2.3.0?
- Which agents are running a stale or unverified version?
- Which plugin operations were used?
- Which tool invocations were denied or required approval?
- Which scripts executed, with what digest and result?
- Which memory stores were accessed, and for what purpose?
- Which SaaS agents are discovery-only because no enforcement interface exists?
- Which revocations have not been acknowledged?

## Important limitation

For a SaaS agent that exposes no skill distribution API, no runtime
event stream and no protected tool boundary, OpenAGCP can record its
declared metadata and whatever telemetry/vendor API is available. It
cannot truthfully claim that the central platform injected a skill,
observed every action or enforced its tool permissions.
