import json
import re
import shutil
import subprocess
import sys
import unittest
from datetime import timedelta
from hashlib import sha256
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, ValidationError

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "adapters/mcp-pep-proxy"
sys.path.insert(0, str(ADAPTER))
import mcp_pep_proxy as proxy


SAMPLES = ROOT / "samples"


def sample(name):
    path = SAMPLES / name
    return (json.loads if path.suffix == ".json" else yaml.safe_load)(path.read_text())


class Draft(unittest.TestCase):
    def setUp(self):
        self.request = sample("authorization-request.json")
        self.response = sample("authorization-response.json")
        self.policy = sample("policy.yaml")
        self.reserved = True

        def verify(payload):
            self.request["context"]["operation_digest"] = "sha256:" + sha256(payload).hexdigest()
            return self.request

        def decide(request):
            return dict(self.response, operation_digest=request["context"]["operation_digest"],
                        issued_at=proxy.now().isoformat(),
                        expires_at=(proxy.now() + timedelta(seconds=30)).isoformat())

        self.pep = proxy.AGCPPolicyEnforcementPoint(
            "acme", "runtime://test", verify, decide, lambda *args: self.reserved)

    def invoke(self):
        return self.pep.authorize_and_enforce_tool("monitoring.query", "1.2.0", {}, "attempt-1")

    def test_examples(self):
        schemas = {p.name.split(".")[0] for p in (ROOT / "schemas").glob("*.schema.json")}
        covered = set()
        for path in SAMPLES.iterdir():
            if path.suffix not in (".json", ".yaml") or path.name == "access-token-claims.json":
                continue
            name = "event" if path.stem == "budget-exhausted" else path.stem
            with self.subTest(sample=path.name):
                validator = proxy.validator(name)
                Draft202012Validator.check_schema(validator.schema)
                validator.validate(sample(path.name))
                covered.add(name)
        self.assertEqual(covered, schemas)

    def test_reference_links(self):
        for path in ROOT.glob("**/*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text()):
                if not link.startswith(("https:", "http:", "#")):
                    self.assertTrue((path.parent / link).exists(), (path, link))

    def test_ocsap_fixture(self):
        output = subprocess.check_output([sys.executable, SAMPLES / "ocsap-1.py"], text=True)
        reference = (ROOT / "specification/OpenAGCP-SPEC-v1.1.0-draft.md").read_text()
        self.assertIn(output, reference)

    def test_limits(self):
        limits = self.policy["spec"]["budget"]["limits"]
        for value, valid in [(0, True), (-1, False), (0.1, False), (2**53, False)]:
            limits["max_cost_micros"] = value
            self.assertEqual(proxy.validator("policy").is_valid(self.policy), valid)

    def test_admission(self):
        self.assertEqual(self.invoke()["decision"], "permit")
        for event in self.pep.audit_log:
            proxy.validator("event").validate(event)
        self.assertEqual(self.pep.audit_log[-1]["type"], "openagcp.execution.budget.reserved")

    def test_non_permits_never_reserve(self):
        self.pep.reserve_once = lambda *args: self.fail("unexpected reservation")
        for decision in ("indeterminate", "not_applicable", "deny"):
            self.response["decision"] = decision
            self.assertEqual(self.invoke()["decision"], decision)
            self.assertEqual(self.pep.audit_log[-1]["type"], "openagcp.tool.invocation.denied")

    def test_unsupported_obligation(self):
        self.response["obligations"].append({"type": "restrict_columns"})
        with self.assertRaises(proxy.EnforcementFailure):
            self.invoke()

    def test_closed(self):
        self.reserved = False
        with self.assertRaises(proxy.EnforcementFailure):
            self.invoke()
        self.reserved = True
        self.response["budget_id"] = "other"
        with self.assertRaises(proxy.EnforcementFailure):
            self.invoke()
        self.request["verified_subject"]["sender_constraint_verified"] = False
        with self.assertRaises(ValidationError):
            self.invoke()

    @unittest.skipUnless(shutil.which("opa"), "requires OPA")
    def test_policy(self):
        actor = self.request["verified_subject"]["actor_id"]
        self.policy["spec"]["target"]["agentIds"] = [actor]
        data = {"policies": {"acme": self.policy}, "high_risk_tools": {"acme": []},
                "assigned_tools": {"acme": {actor: ["monitoring.query"]}}}
        for risk, depth, expected in [(False, 1, True), (False, 4, False), (True, 1, False)]:
            data["high_risk_tools"]["acme"] = ["monitoring.query"] if risk else []
            self.request["context"]["approval_reference"] = "untrusted"
            self.request["verified_subject"]["delegation_depth"] = depth
            query = "data.openagcp.authz.allow" + "".join(
                f" with data.{k} as {json.dumps(v)}" for k, v in data.items())
            result = subprocess.check_output(
                ["opa", "eval", "-f", "raw", "-d", str(ADAPTER / "agcp_policy.rego"),
                 "--stdin-input", query], input=json.dumps(self.request), text=True)
            self.assertEqual(json.loads(result), expected)
