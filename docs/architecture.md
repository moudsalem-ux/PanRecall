# Architecture and governance
Local client -> stdio server -> configured workspace -> SQLite memory and conflict tables -> bounded context response. Separate operator CLI approves skill drafts and resolves conflicts. Tool dispatcher only executes two in-process synthetic functions; no network, file path inputs or shell.

| Boundary | Current control | Remaining work |
|---|---|---|
| Memory | Source labels, version, pending conflicts withheld | Verified source identities, sensitivity labels |
| Skills | Local approval, dependency freshness check | Import/export, trusted approval UI |
| Tools | Fixed allowlist and exact arguments | Independent authorization, scoped credentials |
| Access | Configured workspace filtering | Authentication, separate OS users, network isolation |
| Data deletion | Logical row deletion, dependent skill retirement | Secure erasure, backup policy |
| Evaluation | Deterministic unit tests and stdio smoke test | SDK conformance, real client testing and adversarial testing |

See https://modelcontextprotocol.io/ and https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html for protocol and security guidance. This project is an independent experiment, not a compliance or certification claim.
