package agcp.authz

import rego.v1

default allow := false

# Deny if delegation chain is not cryptographically verified
deny_reasons contains "UNVERIFIED_DELEGATION_CHAIN" if {
    input.delegation.verification_method == "unverified"
}

# Enforce maximum delegation hop depth
deny_reasons contains "MAX_DELEGATION_DEPTH_EXCEEDED" if {
    input.delegation.depth > data.budgets.maxDelegationDepth
}

# Enforce per-run tool call ceiling
deny_reasons contains "MAX_TOOL_CALLS_EXCEEDED" if {
    input.context.budget_usage.tool_calls >= data.budgets.maxToolCallsPerRun
}

# Require human approval reference for high-risk write tools
deny_reasons contains "APPROVAL_REQUIRED" if {
    input.resource.id in data.high_risk_tools
    not input.context.approval_reference
}

allow if {
    count(deny_reasons) == 0
    input.resource.id in data.assigned_tools[input.subject.id]
}
