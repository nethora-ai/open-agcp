"""
Reference AGCP Policy Enforcement Point (PEP) Proxy for MCP Tool Calls.
Demonstrates:
- Fail-closed authorization via AGCP / OPA PDP
- RFC 8693 / SPIFFE delegation verification check
- Run-level budget & loop enforcement
- CloudEvents governance & enforcement telemetry emission
"""

import time
import uuid
import json
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional


@dataclass
class RunBudgetState:
    tool_calls: int = 0
    script_executions: int = 0
    estimated_cost_usd: float = 0.0


@dataclass
class AGCPPolicyEnforcementPoint:
    tenant_id: str
    runtime_id: str
    max_delegation_depth: int = 3
    max_tool_calls_per_run: int = 25
    max_cost_usd: float = 2.50
    approved_tools: List[str] = field(default_factory=lambda: ["monitoring.query", "ticket.read"])
    approval_required_tools: List[str] = field(default_factory=lambda: ["ticket.create"])
    run_budgets: Dict[str, RunBudgetState] = field(default_factory=dict)
    audit_log: List[Dict[str, Any]] = field(default_factory=list)

    def _emit_event(self, event_type: str, agent_id: str, run_id: str, trace_id: str, data: Dict[str, Any]) -> None:
        event = {
            "specversion": "1.0",
            "type": event_type,
            "source": self.runtime_id,
            "id": f"evt-{uuid.uuid4().hex[:12]}",
            "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "tenant_id": self.tenant_id,
            "agent_id": agent_id,
            "runtime_id": self.runtime_id,
            "run_id": run_id,
            "trace_id": trace_id,
            "data": data,
        }
        self.audit_log.append(event)

    def authorize_and_enforce_tool(
        self,
        agent_id: str,
        principal_id: str,
        run_id: str,
        trace_id: str,
        tool_name: str,
        delegation_method: str,
        delegation_depth: int,
        approval_reference: Optional[str] = None,
        estimated_call_cost_usd: float = 0.05,
    ) -> Dict[str, Any]:
        request_id = f"auth-{uuid.uuid4().hex[:8]}"
        budget = self.run_budgets.setdefault(run_id, RunBudgetState())

        # 1. Cryptographic delegation check
        if delegation_method == "unverified":
            decision = {"decision": "deny", "reason_code": "UNVERIFIED_DELEGATION_CHAIN"}
        # 2. Delegation depth & runaway loop budget check
        elif delegation_depth > self.max_delegation_depth:
            decision = {"decision": "deny", "reason_code": "MAX_DELEGATION_DEPTH_EXCEEDED"}
        elif budget.tool_calls + 1 > self.max_tool_calls_per_run:
            decision = {"decision": "deny", "reason_code": "MAX_TOOL_CALLS_EXCEEDED"}
        elif budget.estimated_cost_usd + estimated_call_cost_usd > self.max_cost_usd:
            decision = {"decision": "deny", "reason_code": "MAX_COST_BUDGET_EXCEEDED"}
        # 3. Tool permission & step-up approval check
        elif tool_name in self.approval_required_tools and not approval_reference:
            decision = {
                "decision": "deny",
                "reason_code": "APPROVAL_REQUIRED",
                "obligations": [{"type": "require_human_approval"}],
            }
        elif tool_name in self.approved_tools or (tool_name in self.approval_required_tools and approval_reference):
            budget.tool_calls += 1
            budget.estimated_cost_usd += estimated_call_cost_usd
            decision = {
                "decision": "permit",
                "reason_code": "POLICY_PERMITTED",
                "obligations": [{"type": "audit"}],
            }
        else:
            decision = {"decision": "deny", "reason_code": "TOOL_NOT_ASSIGNED"}

        decision_id = f"dec-{uuid.uuid4().hex[:8]}"
        response = {
            "api_version": "agcp.dev/v1alpha1",
            "request_id": request_id,
            "decision_id": decision_id,
            "principal_id": principal_id,
            **decision,
        }

        # Emit distinct policy decision and enforcement evidence
        event_name = (
            "agcp.tool.invocation.started"
            if response["decision"] == "permit"
            else "agcp.tool.invocation.denied"
        )
        self._emit_event(
            event_name,
            agent_id=agent_id,
            run_id=run_id,
            trace_id=trace_id,
            data={
                "tool": tool_name,
                "decision_id": decision_id,
                "decision": response["decision"],
                "reason_code": response["reason_code"],
                "enforcement_status": "enforced",
            },
        )
        return response


if __name__ == "__main__":
    pep = AGCPPolicyEnforcementPoint(tenant_id="acme", runtime_id="runtime://mcp-gateway/prod")
    print(json.dumps(pep.authorize_and_enforce_tool(
        agent_id="agcp://tenant/acme/agent/prod-support-01",
        principal_id="spiffe://acme/agents/prod-support-01",
        run_id="run-771",
        trace_id="4bf92f3577b34da6a3ce929d0e0e4736",
        tool_name="ticket.create",
        delegation_method="rfc8693-token-exchange",
        delegation_depth=1,
        approval_reference=None,
    ), indent=2))
