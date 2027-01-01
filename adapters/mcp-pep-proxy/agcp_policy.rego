package openagcp.authz

import rego.v1

# Only accept schema-validated requests from an authenticated, scoped PEP.
# The verifier checks grant, audience, scopes and parameters before evaluation.
# Approval and atomic budget reservation remain mandatory PEP obligations.
default allow := false

allow if {
	input.api_version == "openagcp/v1alpha1"
	input.action == "tool.invoke"
	input.resource.type == "tool"
	subject := input.verified_subject
	subject.sender_constraint_verified == true
	subject.delegation_depth >= 0
	policy := data.policies[input.tenant_id]
	policy.kind == "Policy"
	policy.apiVersion == input.api_version
	policy.spec.target.environment == input.context.environment
	subject.actor_id in policy.spec.target.agentIds
	subject.delegation_depth <= object.get(policy.spec.budget.limits, "max_delegation_depth", 9007199254740991)
	input.resource.id in data.assigned_tools[input.tenant_id][subject.actor_id]
	approval_satisfied(policy)
}

approval_satisfied(_) if {
	is_array(data.high_risk_tools[input.tenant_id])
	not input.resource.id in data.high_risk_tools[input.tenant_id]
}

approval_satisfied(policy) if {
	input.resource.id in data.high_risk_tools[input.tenant_id]
	approval := data.approvals[input.tenant_id][input.context.approval_reference]
	is_string(approval.approver)
	approval.approver != ""
	approval.approver != input.verified_subject.subject_id
	approval.approver != input.verified_subject.actor_id
	approval.actor == input.verified_subject.actor_id
	approval.requester == input.verified_subject.subject_id
	approval.run_id == input.context.run_id
	approval.operation_digest == input.context.operation_digest
	approval.resource == input.resource
	approval.policy_id == policy.metadata.id
	approval.policy_version == policy.metadata.version
	time.parse_rfc3339_ns(approval.expires_at) > time.now_ns()
}
