"""Pre-dispatch example for OpenAGCP §§12–13. Requires jsonschema >= 4.18.

Trusted deployment hooks (never supplied by an MCP client):
* verify(operation_bytes) authenticates the caller per §12.2.3, validates
  grants, policy revision, revocation and normalized parameters, and returns
  the §12.2.4 request derived from trusted state. Raise on any failure.
* decide(request) evaluates current policy (e.g. openagcp.authz.allow),
  validates approvals and returns a short-lived §12.3 response bounded by
  grant and approval expiry. Include audit and reserve_budget on permits.
* reserve_once(request, decision, operation_bytes, attempt_id) atomically
  consumes any single-use approval and secures a single dispatch slot per
  §12.6, checking all limits, bindings, revision and expiry. Return True
  only for a new admission valid through decision expiry.

No MCP dispatch or settlement here. The dispatcher must use the same bytes,
check lease and permit freshness, persist dispatch and settle via its meter.
"""
import json
import uuid
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from typing import Callable

from jsonschema import Draft202012Validator, FormatChecker


def validator(name):
    path = Path(__file__).resolve().parents[2] / "schemas" / f"{name}.schema.json"
    return Draft202012Validator(json.loads(path.read_text()), format_checker=FormatChecker())


request_schema = validator("authorization-request")
response_schema = validator("authorization-response")


def now():
    return datetime.now(timezone.utc)


def fresh(response):
    issued, expires = (datetime.fromisoformat(response[k].replace("Z", "+00:00"))
                       for k in ("issued_at", "expires_at"))
    return issued <= now() < expires


class EnforcementFailure(Exception):
    """No dispatch allowed. Never convert this exception to a permit."""


@dataclass
class AGCPPolicyEnforcementPoint:
    tenant_id: str
    runtime_id: str
    verify: Callable
    decide: Callable
    reserve_once: Callable
    audit_log: list = field(default_factory=list)

    def _emit(self, request, decision, event_type, status):
        ctx = request["context"]
        identity = request["verified_subject"]
        actor = identity["actor_id"]
        self.audit_log.append({
            "specversion": "1.0", "type": "openagcp." + event_type,
            "source": self.runtime_id, "id": str(uuid.uuid4()),
            "time": now().isoformat(), "subject": actor,
            "datacontenttype": "application/json", "tenant_id": self.tenant_id,
            "agent_id": actor, "runtime_id": self.runtime_id,
            "run_id": ctx["run_id"], "trace_id": ctx["trace_id"],
            "data": {
                **{k: identity[k] for k in ("issuer", "subject_id", "actor_id",
                                            "token_id", "delegation_id")},
                **{k: decision[k] for k in ("decision_id", "decision", "reason_code",
                                            "policy_id", "policy_version")},
                **{k: ctx[k] for k in ("root_run_id", "budget_id", "operation_digest")},
                "action": request["action"], "resource": deepcopy(request["resource"]),
                "enforcement_status": status,
            },
        })

    def authorize_and_enforce_tool(self, tool, version, parameters, attempt_id):
        # Local normalization profile: compact sorted ASCII JSON, no NaN.
        resource = {"type": "tool", "id": tool, "version": version}
        operation = {"action": "tool.invoke", "resource": resource, "parameters": parameters}
        payload = json.dumps(operation, sort_keys=True, separators=(",", ":"),
                             allow_nan=False).encode()
        digest = "sha256:" + sha256(payload).hexdigest()
        request = deepcopy(self.verify(payload))
        request_schema.validate(request)
        ctx = request["context"]
        if (request["tenant_id"] != self.tenant_id or not attempt_id
                or request["action"] != "tool.invoke" or request["resource"] != resource
                or ctx["operation_digest"] != digest):
            raise EnforcementFailure("Operation or tenant mismatch")

        result = deepcopy(self.decide(deepcopy(request)))
        response_schema.validate(result)
        if (result["request_id"] != request["request_id"]
                or result["operation_digest"] != digest or result["budget_id"] != ctx["budget_id"]):
            raise EnforcementFailure("Unbound decision")
        self._emit(request, result, "policy.decision", "pending")
        if result["decision"] != "permit":
            self._emit(request, result, "tool.invocation.denied", "new_dispatch_denied")
            return result
        try:
            if (not fresh(result) or sorted(o["type"] for o in result["obligations"])
                    != ["audit", "reserve_budget"]
                    or any(o.get("parameters") for o in result["obligations"])):
                raise EnforcementFailure("Expired or unsupported permit")
            reserved = self.reserve_once(deepcopy(request), deepcopy(result), payload, attempt_id)
            if reserved is not True or not fresh(result):
                raise EnforcementFailure("No valid dispatch reservation")
        except Exception:
            self._emit(request, result, "tool.invocation.denied", "new_dispatch_denied")
            raise
        self._emit(request, result, "execution.budget.reserved", "reserved")
        return result
