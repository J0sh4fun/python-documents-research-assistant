# Agent Team Reference Guide

Use this guide when planning or running Codex subagent work. The parent agent owns the outcome. It defines the work, resolves decisions, verifies the combined result, and reports to the user. Give each subagent a bounded assignment with evidence the parent can check.

**To use this guide in a future task**, ask Codex to read `docs/agent-team-reference.md`, state the deliverable, and say whether you want subagents. Include any constraints on edits, tools, or verification.

- [Choose a team](#choose-a-team)
- [Prepare repository guidance and roles](#prepare-repository-guidance-and-roles)
- [Delegate and integrate](#delegate-and-integrate)
- [Apply the patterns to this repository](#apply-the-patterns-to-this-repository)
- [Improve the next run](#improve-the-next-run)

## Choose a team

Start with the smallest team that can shorten the critical path or provide an independent check that could change the outcome. For a small change with one obvious owner and a quick verification step, one agent usually finishes faster. Costs include each agent's model and tool work, the time spent writing handoffs, and the parent's integration and review time. [OpenAI subagent guide](https://learn.chatgpt.com/docs/agent-configuration/subagents?surface=cli)

| Work shape | Team pattern | Parent responsibility |
| --- | --- | --- |
| Open-ended investigation with independent questions | Parallel read-only explorers, each tracing a different part of the system | Reconcile findings and decide what to change |
| A change with an uncertain interface | One explorer to trace the contract, followed by one implementer | Settle the interface before edits start |
| A change with stable interfaces and disjoint files | Parallel implementers with explicit file ownership | Own shared files and integrate after both handoffs |
| A change whose failure would be costly | One implementer, then an independent reviewer or verifier | Give the reviewer the exact revision and check scope |
| Many small, similar items | A few workers with disjoint batches and a common rubric | Check completeness, deduplicate outputs, and spot-check quality |

Before spawning, write down what depends on what. A test writer can work alongside an implementer if both have the same fixed contract and own different files. A verifier that needs the final build should wait for integration. If two tasks need the same file or mutable service, assign a single owner, sequence the work, or isolate it with separate worktrees or runtime state where supported.

## Prepare repository guidance and roles

### Where to put guidance

| Location | What belongs there |
| --- | --- |
| Task prompt | Current goal, base revision, roles, ownership, constraints, acceptance criteria |
| Repository `AGENTS.md` | Durable repository conventions, entry points, and verification commands |
| Nested `AGENTS.md` | Guidance specific to work in that directory |
| Custom agent file | A recurring role's responsibilities and behavior across tasks |
| This guide | Team patterns, reusable prompts, and examples to consult when planning delegation |

### How Codex loads `AGENTS.md`

Codex builds the instruction chain at startup. It starts with guidance in Codex home, then walks from the project root to the current working directory. At each project level it picks the first non-empty file in this order: `AGENTS.override.md`, `AGENTS.md`, then configured fallback names. More specific guidance appears later. The byte limit is set by `project_doc_max_bytes` and defaults to 32 KiB. Start a fresh session in the target directory and confirm the active sources when troubleshooting scope or truncation. [OpenAI AGENTS.md guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md)

If you decide to link this guide from repository guidance later, a short pointer is enough:

```markdown
## Agent teamwork

When a task calls for subagents, consult `docs/agent-team-reference.md` before dividing the work. Assign one owner to each shared file and name the final integration checks.
```

### Use built-in roles first

Codex provides `default`, `worker`, and `explorer`. Use the task prompt to specialize a one-off role. For a recurring role, use a standalone TOML file under project `.codex/agents/` or personal `~/.codex/agents/`. The required keys are `name`, `description`, and `developer_instructions`. [OpenAI custom agent setup](https://learn.chatgpt.com/docs/agent-configuration/subagents?surface=cli#custom-agents)

Example project role for a recurring verification assignment:

```toml
# .codex/agents/change-verifier.toml
name = "change_verifier"
description = "Independently checks a candidate change against a fixed revision and acceptance criteria."
developer_instructions = """
Treat the assigned candidate as read-only. Verify the requested behavior through its normal entry point.
Run the checks in the assignment when available. Keep generated output in the designated scratch path.
Report each finding with its impact and the evidence needed to verify it.
Return the tested revision, exact commands, outcomes, and any checks you could not run.
"""
```

Use the inherited model settings as a starting point. Change them when the assignment calls for a different speed or depth. A custom role can set `model` and `model_reasoning_effort` for that role. Use `agents.max_concurrent_threads_per_session` to set a CLI concurrency cap when needed. The cap excludes the parent thread. [OpenAI model and agent configuration](https://learn.chatgpt.com/docs/agent-configuration/subagents?surface=cli)

Subagents inherit the parent session's sandbox and approval settings. A read-only instruction defines the role's scope. Enforce filesystem restrictions through the session sandbox or workspace controls. If an agent lacks access needed for its assignment, have it report the exact blocker and the evidence it was able to collect. Keep tool access and external actions within the user's authorization. [OpenAI subagent permissions](https://learn.chatgpt.com/docs/agent-configuration/subagents?surface=cli)

## Delegate and integrate

### Parent prompt

```text
Use subagents for <goal>. First read docs/agent-team-reference.md and the
applicable repository guidance. Use <branch, commit, or snapshot> as the base.

Delegate <assignment A> to <role A> and <assignment B> to <role B>.
Run them in parallel once <shared prerequisite> is settled.
Assign file ownership and give each agent the acceptance checks for its part.
Keep <shared files, interfaces, or decisions> with the parent.
If an agent needs a shared change, have it propose the change to the parent.

While they work, handle <independent parent task>. Wait for <required handoffs>
before integrating. Run <final checks> against the combined result.
Report the deliverable, observed results, and any verification gaps.
```

### Individual assignment and handoff

```text
Objective: <one outcome and why it matters>
Starting point: <revision, working directory, and relevant paths>
Ownership: <files or artifact you may edit, or read-only>
Dependencies: <fixed contract, inputs, and who owns shared changes>
Output: <patch, findings, test report, or specific artifact>
Acceptance: <observable behavior or exact checks>
Escalation: <when to report a blocker, conflict, or scope change>

Return:
- Result and paths or tested revision
- Evidence (file and line, command and outcome, or source URL)
- Checks run and checks skipped with reasons
- Integration notes, open decisions, and remaining risks
```

Give agents enough background to evaluate their assignments independently. For an independent review, provide the intended behavior and the candidate revision. Let the reviewer form findings before sharing the implementer's conclusions. Ask for compact handoffs and keep full logs at a named path when they are needed for diagnosis.

### Run the team

1. **Establish the baseline.** Inspect the worktree, note existing changes, and identify the relevant instruction files. Record the commit and any uncommitted diff a reviewer needs. Pin data and configuration too when results depend on them.
2. **Assign work.** Name the owner of each writable area, shared interface, and integration decision. In shared workspaces, tell agents which paths others may edit. Give test agents separate ports, output directories, or volumes when they would otherwise contend.
3. **Follow the dependencies.** Start independent work first. Inspect active CLI subagents with `/subagents`. Steer agents when new evidence changes the scope, or stop work that is no longer useful. [OpenAI CLI subagent controls](https://learn.chatgpt.com/docs/agent-configuration/subagents?surface=cli)
4. **Reconcile evidence.** Check that handoffs refer to the intended revision and inputs. When findings disagree, inspect the cited code or reproduce the decisive check using the same setup. Ask a focused follow-up when the discrepancy matters.
5. **Integrate and verify.** Review the combined diff for overlap and unintended changes. Run acceptance checks through the entry point users will use. Confirm final code and verified behavior refer to the same revision. Close finished subagents after collecting their results.

| Symptom | Recovery |
| --- | --- |
| Two agents need to change the same contract or file | Pause overlapping edits, name one owner, settle the contract, and reissue the remaining assignments. Preserve work already done by both agents. |
| A result refers to an older patch | Give the verifier the new revision and rerun the checks whose behavior could have changed. |
| An agent reports a service or approval blocker | Collect its current evidence, continue unaffected work, and resolve the specific dependency through the authorized workflow. |
| An agent returns conclusions without evidence | Ask for the exact file, command, or artifact that supports the decision. Verify it before treating the conclusion as settled. |
| Several agents are stalled on the same dependency | Have one owner resolve it and narrow or stop redundant assignments. |

## Apply the patterns to this repository

### Example 1 · Ship the Python Docs API

The parent records the existing `rag-project ask` behavior and agrees on the request, response, error, and readiness contracts. A worker owns `src/rag_project/api.py` and any explicitly assigned shared ask changes. A second worker can write API tests against the agreed contract in a separate test file. The parent owns dependency and packaging edits. Once integrated, a verifier checks the final entry points.

For the verification assignment, ask for English and Vietnamese cases, citation metadata, and a simulated Ollama failure. For a Docker change, start Compose with a dedicated test project and volumes, verify `GET /health` and `POST /ask`, then restart and verify again. Record the image and index ID used for live checks. [Ask implementation](../src/rag_project/ask.py) · [API implementation](../src/rag_project/api.py)

### Example 2 · Compare retrieval configurations

The parent records the corpus snapshot, index, model, prompt settings, and question file hash before the run. One agent reviews metric definitions and the scoring rubric. Another inspects the biggest differences between configurations once their outputs exist. Assign one owner to run timed configurations sequentially on the same Ollama instance and machine. That keeps competing workloads from distorting the comparison.

Use `evaluation/dev.jsonl` for development and configuration selection. Reserve `evaluation/test.jsonl` for the final evaluation after the configuration is frozen. Report source coverage, answer quality, and latency for both languages, with counts behind the rates. Have the parent verify the recommendation against the recorded selection rule and the raw results. [Evaluation workflow](../evaluation/README.md) · [Week 2 comparison](python-docs-week-2.md)

### Example 3 · Validate an index update

Give an explorer a read-only assignment to map snapshot validation, index building, and session loading. The parent uses that trace to settle the publication contract before a worker changes sync behavior. Once the change is integrated, a verifier uses two fixture versions and isolated output paths to check an unchanged sync, a changed anchor, and a failed update. The acceptance evidence is the active index ID, the returned citation URL, and the number of new embeddings for each run. [Snapshot implementation](../src/rag_project/python_docs/snapshot.py) · [Retrieval implementation](../src/rag_project/retrieval.py)

## Improve the next run

After a substantial run, record the task, team shape, accepted outputs, checks passed, and any rework. Useful signals are end-to-end time including integration, overlap between assignments, findings that led to a correction, and token usage where available. If a similar single-agent run exists, compare both against the same acceptance criteria.

For the next comparable task, change one thing based on the evidence. Combine overlapping assignments, move a dependency check earlier, narrow a reviewer's brief, or turn a recurring assignment into a custom role. Add durable repository instructions when a convention recurs and can be stated precisely.

## Official references

- [Custom instructions with AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- [Subagents in Codex CLI](https://learn.chatgpt.com/docs/agent-configuration/subagents?surface=cli)
