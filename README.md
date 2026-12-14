# PanRecall · v0.1.0
**Different models. Shared understanding.**

Local, synthetic-data research prototype for persistent AI memory, approved skills and a restricted Model Context Protocol (MCP) interface. The goal is user-controlled context portability, not a new chatbot. Based on the PanRecall master build handbook (4 December 2026).

## What works in this version
- SQLite persistence with explicit source references, versioning, duplicates and conflict proposals.
- Local operator resolves conflicts with ADD, UPDATE, IGNORE or REVIEW. Conflicted facts are withheld from recall.
- Draft skills require local CLI approval; changed/conflicted source memories prevent stale skills from appearing.
- Bounded keyword recall and context assembly, with two fixed synthetic read-only tools.
- Experimental newline-delimited MCP stdio JSON-RPC subset: initialize, ping, tools/list, tools/call. No network endpoint.
- 14 automated tests including subprocess transport smoke test.

## Run (Mac / Windows / Linux)
Install Python 3.10+ from https://python.org/. Unzip and open a terminal in the folder containing this README. No external dependencies or API keys needed.

```sh
python -m unittest discover -s tests -v
python -m panrecall remember budget 40000 synthetic-demo
python -m panrecall recall budget
python -m panrecall remember budget 50000 synthetic-correction
python -m panrecall conflicts
```
If `python` is unavailable on Mac, use `python3`; on Windows try `py -3`. Copy the actual conflict ID from the output:

```sh
python -m panrecall resolve YOUR_CONFLICT_ID UPDATE
python -m panrecall context budget
python -m panrecall draft reporting "Compare budget and actual" --tools calculate_variance
python -m panrecall approve YOUR_SKILL_ID
python -m panrecall context budget
```
To attach memory dependencies to a skill, use `--sources MEMORY_ID` (copy an ID from recall). To erase a key from the logical database use `python -m panrecall forget budget`.

## MCP integration (experimental)
Use a compatible local stdio MCP client. Example configuration shape (adapt to your client):

```json
{"mcpServers":{"panrecall":{"command":"/absolute/path/to/python","args":["-m","panrecall.mcp_server"],"env":{"PYTHONPATH":"/absolute/path/to/panrecall-repository","PANRECALL_DB":"/absolute/path/outside-repo/panrecall.sqlite","PANRECALL_WORKSPACE":"demo"}}}}
```
Use an absolute Python executable path, real repository path and data path. The process must see the package through PYTHONPATH. No cloud hosting. In two clients use the same DB path and workspace. Invoke `remember` from client A then `recall` from client B; do not claim interoperability until tested in those actual clients. `resolve`, `approve` and `forget` are intentionally not exposed as MCP tools. See `docs/architecture.md` and `docs/test-results.txt`.

## Limitations and safety
Single trusted operator only. Workspace scoping is not authentication or a hostile-process security boundary. No encryption, reliable secret detection, secure disk erasure, resource quotas, full MCP conformance, SDK-based compatibility testing, automatic capture, model-generated skills, semantic retrieval, arbitrary tools, hosted service or production claims. Do not enter personal, client or confidential data. Text returned from memory is untrusted. The CLI has the operator's privileges; never give it to a model as an unrestricted shell. Context reads are not a single atomic snapshot across concurrent writers. SQLite may retain deleted bytes in storage/backups. `ADD` intentionally preserves competing active facts; resolution UI and consolidated reconciliation are future work. Stale proposals are blocked; operator may reset the affected synthetic key. Use synthetic fixtures only.

## Roadmap
1. Replace experimental transport with official SDK and verify two real clients.
2. Improve conflict reconciliation, transaction consistency, deletion and provenance.
3. Add validated Markdown SKILL.md import/export and local review UI.
4. Add scoped downstream MCP integration, authentication and security review before any remote deployment.
5. Measure retrieval and task performance using reproducible synthetic benchmarks.

License selection and third-party review remain pending; no open-source license is granted by this draft. Review and choose a license before public release. No affiliation with MCP, BlueDot or any referenced body.
