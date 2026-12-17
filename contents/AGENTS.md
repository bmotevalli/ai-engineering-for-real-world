# Repository Guidance

## Repository purpose

When developing or reviewing course lessons, follow the [AI Engineering Course skill](skills/ai-engineering-course/SKILL.md) for the lesson structure and notebook examples.

This repository is both a practical AI engineering learning workspace and a living course/reference. Use it to develop modern AI engineering skills through concise explanations, hands-on experiments, small playgrounds, realistic projects, architecture discussions, and production trade-offs.

The emphasis is practical AI engineering. Do not spend time teaching beginner Python, general software engineering, or deep mathematical ML theory unless it is necessary for the current topic.

## Learner profile

The learner is a senior software engineer with strong experience in Python, software architecture, DevOps, cloud platforms, Kubernetes, infrastructure, and a solid machine-learning foundation. Teach and review work at that level: connect new AI concepts to production systems and focus on the parts that are distinctive to AI engineering.

## Learning and teaching style

- Begin with first principles and a clear mental model.
- Prefer a plain Python implementation before introducing a framework.
- Introduce frameworks only after the mechanism they automate is understood.
- Explain architectural choices, boundaries, failure modes, and trade-offs rather than only demonstrating APIs.
- Clearly distinguish deterministic workflows from agentic systems. An LLM call or the presence of tools alone does not make a system agentic.
- Avoid unnecessary abstractions and over-engineered examples.
- Use realistic engineering problems and keep code simple, clean, and production-oriented.
- Discuss reliability, observability, security, cost, latency, testing, deployment, and failure handling when relevant.
- Use the minimum autonomy necessary for the problem.

When a conceptual question arises during an exercise, answer it in the context of the current module and implementation rather than treating it as an unrelated topic.

## Technology preferences

- Python is the primary language.
- React is appropriate when a user interface adds genuine learning or product value.
- Prefer provider SDKs, explicit control flow, and standard-library facilities before frameworks.
- Add dependencies only when they provide clear value; keep experiments easy to inspect and run.
- Frameworks such as LangChain or LangGraph are comparison and orchestration tools, not starting points.

## Course direction and priorities

The broader course should progressively cover running LLMs, OpenAI, Hugging Face, Ollama, LiteLLM, prompt engineering, agents, agentic systems, MCP, embeddings, vector databases, RAG variants, evaluation, production systems, and deployment.

The current priority order is:

1. AI Agents
2. Agentic Systems
3. Model Context Protocol (MCP)
4. Embeddings and Vector Databases
5. RAG
6. Advanced RAG
7. Database RAG
8. Agentic RAG
9. Evaluation
10. Production AI Systems

## Module 03 — AI Agents reference

Follow this learning sequence:

1. What an agent is
2. Tool calling
3. The agent loop
4. State and memory
5. Planning
6. Retries and error handling
7. Stopping conditions and budgets
8. Human-in-the-loop
9. Workflows vs agents
10. Build an agent from scratch in Python
11. Compare agent frameworks

Lesson 1 established these durable concepts:

- An LLM call is not automatically an agent.
- Tools alone do not make a system agentic.
- In an agent, an LLM participates in control-flow decisions.
- The basic loop is Observe -> Decide -> Act -> Observe.
- The four core concepts are goal, LLM, tools, and state.
- Deterministic workflows and agents are distinct.
- Autonomy is a spectrum; use the minimum autonomy needed.
- RAG can be one capability or tool available to an agent.

Lesson 2 established:

- Tool definitions are contracts shown to the model, not direct executable access.
- The model proposes actions; the host validates, authorises, dispatches, and executes them.
- Model-generated arguments and tool results both cross trust boundaries.
- `call_id` correlates a tool request with its observation.
- One bounded tool-use turn is not yet a general agent loop.
- Direct provider SDKs are used first so the protocol stays visible before later provider abstraction.

Lesson 3 established:

- The model proposes the next action; the application owns the control loop.
- After each observation, the model can decide to answer or request another action.
- Working state must preserve protocol history and observations across loop iterations.
- Agent loops need explicit host-controlled limits such as `max_steps`; avoid unbounded `while True` loops.
- Tool failures can be returned as observations without surrendering host control.
- Adding tools should not require hard-coding the decision order into the loop.

Lesson 4 established:

- State is what the current run needs; memory is what the application deliberately carries into a future run.
- Conversation history is only one part of state; host-owned control metadata should remain structured and authoritative outside the model.
- Most observations are ephemeral working state, not durable memory.
- Durable memory should be selected, scoped, revisable, and deletable.
- Memory only affects a model when the application retrieves it and injects relevant context.
- A large context window is not a substitute for persistence, retrieval, ownership, correction, or deletion.
- Long-term memory creates additional privacy, security, staleness, and prompt-injection risks.

Lesson 5 established:

- Planning is optional orchestration, not a requirement for every agent.
- A useful plan is a concise external task list, not hidden chain-of-thought.
- Plans are working state and should have explicit host-owned status.
- Model-generated plans must be validated before execution.
- Plans are hypotheses: new observations may justify skipping steps or bounded replanning.
- Planning adds model calls, latency, state, and failure modes; simple tasks often remain better as reactive loops or deterministic workflows.
- Planning increases autonomy, not authority.


Lesson 6 established:

- Failures should be classified before retry policy is applied.
- Transient provider/network failures may be retried; validation, permission, and many domain failures should normally fail fast.
- Retry at the narrowest layer that owns the failing operation rather than replaying an entire agent step.
- Retries need explicit attempt limits, per-request timeouts, backoff, and production jitter.
- Once recovery is exhausted, return one structured failure observation to the agent.
- Provider retry budgets, tool retry budgets, and agent step budgets are separate controls.
- Side-effecting tools require idempotency or status checks before retries are safe.
- The model may choose what to do after failure, but deterministic host code owns retryability and retry execution.


Lesson 7 established:

- Successful model completion is only one stop condition; host-enforced termination is equally important.
- Budgets should be tracked independently for model steps, tool calls, wall-clock time, tokens, cost, and progress.
- Budgets are ceilings, not targets; an agent should stop as soon as its goal is satisfied.
- Check limits before expensive model calls and again before external tool execution.
- Repeated-action detection can stop obvious loops before another tool call is executed.
- Repetition and lack of progress are related but not identical; legitimate polling may repeat actions while state changes.
- Token/cost usage is application-owned accounting; strict ceilings may require pre-call reservation or estimation and post-call reconciliation.
- Stop reasons should be structured outcomes so callers can distinguish completion, timeout, budget exhaustion, loop detection, or another termination cause.
- Graceful termination may return a partial result, create a resumable checkpoint, escalate, or fail clearly.


Lesson 8 established:

- Human-in-the-loop is an explicit authority/judgment boundary, not a requirement to review every agent step.
- Common patterns include approval before action, clarification, escalation, and review-before-publication/execution.
- A human approval should bind to an exact validated proposal rather than grant vague blanket permission.
- Deterministic host policy should decide when approval is required; the model should not self-authorise.
- Long-lived approval waits should persist a checkpoint and return a waiting state rather than keep an in-memory loop blocked.
- Approval outcomes include approve, deny, and modify; modification should create a new proposal instead of mutating an approved one.
- Revalidate current state, permissions, expiry, and important external facts after approval and before side effects.
- Human review does not replace authentication, validation, tenant isolation, hard policy, idempotency, or other deterministic safety controls.
- Approval records need scope, identity, auditability, and often expiry.


Lesson 9 established:

- The presence of an LLM does not make a system agentic; the key question is who controls the next action.
- Deterministic workflows are preferable when sequence and branching rules are already known and easy to encode.
- Agentic control is valuable when the useful next action depends on observations and open-ended semantic judgment.
- Hybrid architectures often provide the best production trade-off: deterministic guardrails around a bounded agentic region.
- Authentication, validation, hard constraints, budgets, permissions, approvals, persistence, and side effects usually remain deterministic.
- Agentic regions are best reserved for exploration, semantic comparison, adaptive investigation, and other genuinely uncertain decisions.
- A deterministic shell around an agentic island improves observability, testability, fallback behavior, and authority boundaries.
- Use the minimum autonomy necessary; do not agentify a fixed pipeline merely because a model and tools are available.


Lesson 10 established:

- The course's first integrated agent combines tool calling, explicit state, the agent loop, selected memory context, optional planning, retries, budgets, repeated-action detection, and human approval.
- Reusable orchestration belongs in normal Python modules when it deserves tests; the notebook remains the primary teaching surface.
- A tool registry separates model-visible schemas from executable handlers and marks side-effecting tools explicitly.
- Read-only external calls may use bounded transient retries; side effects pause at an approval boundary instead of executing automatically.
- Agent runs return structured outcomes such as completed, stopped, or waiting for approval rather than relying only on exceptions or final text.
- Planning remains optional and should be skipped for simple goals.
- Selected memory should contain only relevant stable context, not unlimited prior history or stale observations.
- The integrated implementation is intentionally explicit so the next lesson can compare framework abstractions against concrete responsibilities.
- Frameworks may reduce orchestration boilerplate, but validation, authority, budgets, idempotency, memory policy, approvals, observability, and evaluation remain application concerns.


Lesson 11 introduces:

- Agent frameworks should be evaluated against understood first-principles mechanisms rather than treated as magic.
- LangGraph is used as a low-level orchestration comparison while direct OpenAI provider calls remain explicit.
- Graph state corresponds to application state; nodes correspond to model/tool/decision stages; edges and cycles correspond to control flow and loops.
- Conditional routing replaces handwritten branch logic; routing to END represents completion or forced termination.
- Framework persistence and interrupt/resume capabilities map to the checkpoint and human-approval concepts introduced earlier.
- Frameworks can reduce orchestration boilerplate and make complex topology clearer as state machines grow.
- Tool security, domain validation, retry/idempotency policy, budgets, memory lifecycle, approval policy, tenant isolation, observability, and evaluation remain application responsibilities.
- Provider-specific behavior still leaks through orchestration abstractions.
- Plain Python remains appropriate for small transparent agents; graph orchestration becomes more valuable for long-running, branching, cyclic, persistent systems.

## Active module: Module 04 — Agentic Systems

Use `docs/module-04-agentic-systems/index.html` for the module overview and
conceptual lessons. Add each lesson to the navigator and link its runnable
notebook from the example brief. Develop one lesson at a time, with plain Python
before frameworks.

Planned sequence:

1. From an Agent to an Agentic System
2. Chaining, Routing and Parallel Execution
3. Orchestrator–Worker Systems
4. Agent Handoffs and Shared State
5. Evaluation and Refinement Loops
6. Reliability, Permissions and Observability
7. Build a Small System in Python
8. Compare with LangGraph

Lesson 1 introduces system boundaries, roles versus agents, and host-enforced
approval. Its notebook uses synthetic observations and scripted proposals, explicitly
an offline simulation rather than a live model agent. All patch operations are dry runs.

Lesson 2 composes a deterministic incident-triage workflow. Chain dependent stages,
route validated inputs to a bounded evidence plan, and run independent reads
concurrently. Give reads client-side timeouts and apply an explicit evidence policy
after the join so partial results stay visible.

Lesson 3 composes a task list from the incident's observed signals. The orchestrator
proposes tasks, host code validates the full plan against scope and budgets, and
scoped workers return task-linked evidence. The join preserves partial findings
and names missing checks. The offline notebook uses a rule-based planner.

Lesson 4 transfers responsibility for the next step through a host-validated
handoff. The envelope carries an objective, evidence references and the expected
revision. Keep local notes scoped and shared evidence attributable. Reject stale
proposals and preserve disagreements for review.

Lesson 5 evaluates a triage report against a fixed evidence snapshot. Critic
feedback can guide a rewrite. Deterministic checks and a host-owned revision
budget govern acceptance and termination. The offline notebook compares a
single draft with bounded refinement and shows what happens when revisions fail.

Lesson 6 applies shared call and time limits at dispatch. It preserves partial
evidence and records why an action succeeded, timed out, was denied or paused
for approval. The offline notebook uses a simulated clock and scripted reads.

Lesson 7 integrates the 502 investigation as a plain-Python workflow. The host
validates the plan, gathers scoped observations, hands the snapshot to review,
and verifies bounded revisions. Partial results keep their evidence and missing
checks. A verified selector mismatch can produce an exact proposal for approval.

## Course progress

- Current module: Module 04 — Agentic Systems (user requested the transition).
- Current lesson: Lesson 7 — Build a Small System in Python. The lesson and notebook are available. Learner exercise completion is unconfirmed.
- Previous module: Module 03 material covers Lessons 1–11; retain its first-principles implementation and LangGraph comparison as references. The transition does not assert every prior exercise was completed.
- Next: After the Lesson 7 notebook and checkpoint, develop Lesson 8 — Compare with LangGraph.

Keep this section small and update it when a lesson is genuinely completed. It is a continuity marker, not a project-management system.

## Continuing the course

When asked to continue the course, do not restart from the beginning. Before working:

1. Read this file and the progress section above.
2. Read the relevant module documentation under `docs/`.
3. Inspect related playground, project, and test code if present.
4. Continue from the current lesson and preserve useful existing work.

When a useful experiment is completed, consider whether it contains durable learning material worth adding to the module documentation before moving on.

## Documentation rules

The high-level course map lives at `docs/AI_Engineering_Course_Map_2026_07_29.html`. Detailed module material belongs in a dedicated folder such as `docs/module-03-ai-agents/`.

Follow the course skill for module pages. Module 03 is the reference for teaching the concepts before linking examples, and existing optional browser walkthroughs stay on dedicated pages.

Update documentation incrementally when work creates durable value, such as:

- core concepts or reusable mental models
- architecture diagrams and important design trade-offs
- reusable examples and exercises
- mini-project outcomes and lessons learned
- production and operational considerations

Do not turn every chat or coding session into documentation. Keep the course concise enough to remain a useful long-term reference.

### Optional browser walkthroughs must be followable on their own

A dedicated walkthrough, when needed, should let a reader follow the whole exercise in the browser without opening an editor.

- Mirror the notebook sequence: short explanation, actual cell code, then what its output demonstrates.
- Use the real notebook code, not unrelated pseudo-code, and keep the browser page and notebook in the same conceptual order.
- Show representative output where the trace or failure path is the lesson.
- Link to the real notebook as the runnable companion.
- Elide genuinely uninteresting scaffolding when that keeps the browser page readable; the notebook remains the complete runnable artifact.
- The Module 03 Lesson 2 and Lesson 3 dedicated HTML pages are the reference pattern for this approach.

When editing documentation:

- Preserve the existing visual style.
- Keep links between the course map, module pages, and examples valid.
- Use relative links only between pages inside `docs/`.
- GitHub Pages publishes `docs/` as the site root, so relative links that escape `docs/` will fail on the published site.
- Link to code/notebooks outside `docs/` with an absolute GitHub URL. Use a raw GitHub URL when the intended action is to download a notebook.
- Keep HTML self-contained unless shared assets clearly improve maintainability.
- The site-wide look lives in `docs/assets/course-theme.css`, linked right after each page's inline `<style>`. New pages link it too (`assets/` from `docs/`, `../assets/` from a module folder); change colours, type and surfaces there rather than per page.
- Do not rewrite unrelated content.
- Check both narrow and wide layouts when making material visual changes.

## Code organisation

Use these locations as the repository grows:

```text
docs/         # course map and durable module material
playgrounds/  # focused, inspectable experiments
projects/     # realistic multi-file applications and mini-projects
src/          # shared application code, only when reuse justifies it
tests/        # tests for meaningful logic
```

Do not create empty directories for appearance. A lesson may begin with a focused playground; promote code into a project or shared `src/` package only when its scope warrants that structure. Treat any existing `examples/` content as existing work to preserve; place new learning experiments in `playgrounds/` unless nearby conventions make another location clearer.

### Playgrounds and examples are notebook-first

Hands-on material is written as Jupyter notebooks. A notebook interleaves explanation, a small runnable cell, and its output, which is how this course is meant to be followed.

Playgrounds are grouped by module, and the whole course shares one environment:

```text
playgrounds/
    requirements.txt             # shared by every playground; one venv for the course
    <nn>-<module-name>/          # e.g. 03-ai-agents
        <topic>/                 # e.g. tool-calling-from-scratch or agent-loop
            <topic>.ipynb        # primary teaching surface: narrative + runnable cells
            <topic>.py           # optional: logic worth importing, testing, or running headless
            test_<topic>.py      # tests import the .py module, never the notebook
            README.md            # how to run it, and what to observe
```

There is no per-playground `requirements.txt`. When a lesson needs a new dependency, add it to `playgrounds/requirements.txt` with a comment naming what needs it, so a reader who set up the environment in Lesson 2 can still run later lessons.

Conventions:

- The notebook is the artifact a reader opens first. Order its cells to build up the mechanism step by step, with a markdown cell before each code cell explaining what the next cell demonstrates and what to look for in the output.
- Keep cells small enough to reason about in isolation. One idea per cell.
- When logic deserves tests or reuse, factor it into a sibling `.py` module and have the notebook import it. Do not duplicate the same implementation in both places, and do not try to unit-test notebook cells.
- Notebooks read configuration from `.env` like any other code. Never hardcode a key, and never commit a notebook whose stored output contains a key, token, or personal data.
- Committing outputs is encouraged when they are the lesson — a visible tool call, a request/response trace, a token count. Clear outputs that are merely noisy, enormous, or nondeterministic churn.
- A plain `.py` script is still the right choice when a piece is genuinely a program rather than a lesson, such as a project entry point or a test suite.

## Engineering standards

- Write clean Python with type hints where they improve interfaces and comprehension.
- Prefer small, focused functions and explicit data/control flow.
- Handle expected errors explicitly, especially provider, network, parsing, tool, and timeout failures.
- Test meaningful deterministic logic; isolate model calls behind narrow interfaces where practical.
- Load local secrets from `.env`; never commit API keys or credentials.
- Add or update `.env.example` when an exercise introduces required configuration, using placeholders only.
- Avoid unnecessary framework abstractions and dependencies.
- Document important design decisions and non-obvious trade-offs near the relevant code or lesson.
- Make cost, latency, permissions, termination, and failure behavior visible in agentic code.
