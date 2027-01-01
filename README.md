# OpenAGCP

[Open Agent Governance & Capability Protocol, v1.1.0 draft](specification/OpenAGCP-SPEC-v1.1.0-draft.md) defines the `openagcp/v1alpha1` wire profile.

- [Protocol reference](specification/OpenAGCP-SPEC-v1.1.0-draft.md) covers roles, resources, messages, security and conformance.
- [Sample index](samples/README.md) pairs YAML and JSON examples with [Draft 2020-12 schemas](schemas/). Parse YAML before validation. The schemas describe the illustrated profiles. Validation alone cannot verify signatures, permissions or runtime behavior.
- [Implementation notes](docs/implementation.md) cover optional deployment choices and open design questions.
- [MCP adapter](adapters/mcp-pep-proxy/) demonstrates pre-dispatch checks with Python and OPA.

## Adapter and tests

The adapter accepts a tool ID, immutable version, JSON parameters and a stable
attempt ID. Its module docstring describes the required integrations. Only a
returned `permit` admits dispatch. Exceptions and every other decision block it.
The in-memory audit log is for demonstration. Production deployments need a
durable sink and dispatch ledger.

Run `python -m unittest discover -s tests` with Python 3.10+, jsonschema
4.18+ with format support and PyYAML. Install OPA 1.x on PATH for policy tests.

## License

[MIT](LICENSE)
