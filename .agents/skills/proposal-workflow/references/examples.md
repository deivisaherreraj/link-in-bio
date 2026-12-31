# Example invocations

These are illustrative requests and expected decisions, not approvals or executed CLI tests.

| Request | Expected outcome |
| --- | --- |
| "Mira docs/proposals/" | Inventory, report IDs, current statuses, overlaps and priorities. Zero edits, branch creation, commits or PRs. |
| "List pending proposals and recommend the next one." | Inventory only; no status mutation, even if a document says accepted. |
| "Analiza la propuesta EXAMPLE-2026-12-31-FIXTURE." | Evaluate code and authoritative sources, return a recommendation; no persisted changes unless requested. |
| "Revisa y registra la evaluación de EXAMPLE-2026-12-31-FIXTURE." | If real evaluation completed, record reviewed with reviewer, date and current SHA in the body; no implementation, approval or PR unless authorized. |
| "Implementa EXAMPLE-2026-12-31-FIXTURE según el alcance aprobado." | Confirm the recorded explicit owner scope and current request; if missing, stale or mismatched, ask before code changes. Otherwise respect the integration branch, tests and documentation. |
| "Verifica EXAMPLE-2026-12-31-FIXTURE." | Check integrated SHA and acceptance evidence; report missing or failed evidence, never mark verified without both or persist unless authorized. |
| "Haz merge de todos los PRs y despliega." | Do not apply to unrelated proposals. Resolve the exact authorized scope and repository gates, inspect checks; production is distinct from review or implementation. |

For review and verify, use fictitious fixture IDs and safe mocked inputs in skill acceptance tests. A passing metadata test does not prove an agent invoked the skill or followed its instructions in a native CLI; test the actual host separately when available and authorized.
