# Lifecycle and evidence

The project `docs/proposals/README.md` and template are authoritative. A proposal is a record of work and decisions, not authorization to act. Preserve exactly the twelve existing YAML keys, using the scalar conventions and dates required by the project. Do not add a second status registry.

| Transition | Evidence required before writing the destination status |
| --- | --- |
| new → `proposed` | Unique stable ID, initial date, actual full original base SHA, evidence and scoped plan. |
| `proposed` → `reviewed` | Completed evaluation of current integration code with reviewer, date, current full SHA, findings, sources, and conclusion in the body. Reading or summarizing is not evaluation. |
| `reviewed` → `accepted` | Explicit owner approval of the specific implementation scope, recorded with date and decision reference. |
| `accepted` → `in_progress` | Current request authorizes starting the recorded approved scope; record branch and scope in the decision log. |
| `in_progress` → `implemented` | Actual implementation PR or full commit, changed files, test commands, results and any outstanding checks. A documentation-only PR is not implementation. |
| `implemented` → `verified` | Match the actual integrated full 40-character commit SHA on the integration branch and record passed acceptance evidence for that integrated scope. A PR link, successful merge, or successful documentary CI alone is insufficient. |

Keep `deferred`, `rejected` and `superseded` decisions with reasons, date and successor link where applicable. Reopen only on a recorded decision and re-evaluation; do not silently discard a previous decision or automatically regress an advanced status during review. A proposal reporting that all work already exists is not automatically verified; capture the exact evidence and ask the owner to decide its disposition or authorize verification under the contract.

When changing a document:

1. Keep stable `id`, `created_at`, and original `base_commit`. Preserve previous history. Record each subsequent review SHA and date in the body, and update `reviewed_by` and `reviewed_at` when a real review occurs. Update `updated_at` when anything changes.
2. Append a dated review, authorization, implementation or verification decision with rationale and evidence. Unknown metadata stays `null`. Keep Spanish proposals in Spanish where the project uses `.es.md`.
3. Use `implementation_pr` and `implementation_commit` only for actual implementation; do not point them at a proposal-only PR. For `verified`, use the full actual integrated SHA (not a pre-squash feature head or placeholder) and `verification: "passed: <evidence>"`. If evidence is failed or blocked, keep the appropriate non-verified status and record the failure or blocker. A `null` result means no checks run.
4. Record the exact check command, date, observed result and reference in the body. Distinguish local checks, CI, mocks, manual host smoke and live evidence. Never invent results or promote acceptance evidence beyond the scope it proves.
5. Add or maintain the index by ID, title and link; get the current status only from the proposal YAML. Keep legacy material and historical decisions; do not retroactively force the current schema onto legacy files.
6. Validate the changed metadata, paths, links, policy and relevant tests with trusted project tooling. Review the exact diff. Only open or merge an authorized PR under the project branch policy. If a squash merge's SHA is not known yet, remain implemented and record verification later in an authorized follow-up.

Stop and report when authorization, integration lineage, evidence, metadata validity or a safe worktree cannot be established. Never substitute an assumption for evidence.
