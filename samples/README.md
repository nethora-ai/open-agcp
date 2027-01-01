# Protocol samples

These examples use synthetic identities, digests and signatures. They illustrate message structure only. The OCSAP-1 fixture has reproducible digests.

| Section | Sample | JSON Schema |
| --- | --- | --- |
| 5.2 | [skill.yaml](skill.yaml) | [Schema](../schemas/skill.schema.json) |
| 6.1 | [capability.yaml](capability.yaml) | [Schema](../schemas/capability.schema.json) |
| 7.1 | [tool.yaml](tool.yaml) | [Schema](../schemas/tool.schema.json) |
| 7.2 | [plugin.yaml](plugin.yaml) | [Schema](../schemas/plugin.schema.json) |
| 8.1 | [script.yaml](script.yaml) | [Schema](../schemas/script.schema.json) |
| 9.3 | [memory-store.yaml](memory-store.yaml) | [Schema](../schemas/memory-store.schema.json) |
| 9.5 | [memory-item.json](memory-item.json) | [Schema](../schemas/memory-item.schema.json) |
| 10.2 | [assignment.yaml](assignment.yaml) | [Schema](../schemas/assignment.schema.json) |
| 10.4 | [resolved-manifest.json](resolved-manifest.json) | [Schema](../schemas/resolved-manifest.schema.json) |
| 11.1 | [runtime-registration.json](runtime-registration.json) | [Schema](../schemas/runtime-registration.schema.json) |
| 12.2.4 | [authorization-request.json](authorization-request.json) | [Schema](../schemas/authorization-request.schema.json) |
| 12.3 | [authorization-response.json](authorization-response.json) | [Schema](../schemas/authorization-response.schema.json) |
| 12.6 | [policy.yaml](policy.yaml) | [Schema](../schemas/policy.schema.json) |
| 12.6 | [execution.json](execution.json) | [Schema](../schemas/execution.schema.json) |
| 12.6 | [budget-reservation.json](budget-reservation.json) | [Schema](../schemas/budget-reservation.schema.json) |
| 13.1 | [event.json](event.json) | [Schema](../schemas/event.schema.json) |
| 13.2 | [budget-exhausted.json](budget-exhausted.json) | [Schema](../schemas/event.schema.json) |
| 14 | [revocation.yaml](revocation.yaml) | [Schema](../schemas/revocation.schema.json) |
| 14.4 | [lifecycle-response.json](lifecycle-response.json) | [Schema](../schemas/lifecycle-response.schema.json) |
| 15.2 | [discovery-result.json](discovery-result.json) | [Schema](../schemas/discovery-result.schema.json) |
| 18.3 | [conformance-report.yaml](conformance-report.yaml) | [Schema](../schemas/conformance-report.schema.json) |

## Additional examples

- [Enterprise governance scenario](enterprise.md)
- [OCSAP-1 fixture](ocsap-1.py) for §5.8
- [OAuth exchange form](token-exchange.txt) and [decoded token claims](access-token-claims.json) for §12.2.2. These are OAuth illustrations without valid credentials.
