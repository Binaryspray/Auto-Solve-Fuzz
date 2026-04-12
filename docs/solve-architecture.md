# Solve Architecture

## One-Line Definition

`Solve = take RR.json from Recon, validate each attack point with an AI-driven tool loop, and write structured findings into SR.json`

## Related Docs

- `docs/tool-install-checklist.md`
- `docs/solve-vulnerability-tool-mapping.md`

## Boundary

`Solve` does not repeat `Recon`.

It only consumes:

- `RR.json`
- scope and policy rules
- saved request samples
- observations generated during solve

## Product Flow

```mermaid
flowchart LR
    A[Recon] --> B[RR.json]
    B --> C[Solve]
    C --> D[SR.json]
    D --> E[Auto-PoC / Report]
```

## Solve Internal Flow

```mermaid
flowchart LR
    A[RR.json Input]
    B[AP Loader]
    C[Context Builder]
    D[Policy Context]
    E[AI Strategy Planner]
    F[AI Query Generator]
    G[Policy Enforcer]
    H[Tool Selector]
    I[Tool Executor]
    J[Observation Store]
    K[AI Analyzer]
    L[Coverage Controller]
    M[Verifier]
    N[Finding Builder]
    O[SR.json]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K --> L --> M --> N --> O
    L --> F
```

## Solve Layers

### 1. Intake Layer

- `AP Loader`
- `Context Builder`

Meaning:

- read `RR.json`
- make one solve job per attack point
- compact the attack point context for downstream reasoning

Rule:

- `1 attack_point = 1 solve job`

### 2. Reasoning Layer

- `Policy Context`
- `AI Strategy Planner`
- `AI Query Generator`

Meaning:

- provide the AI with policy defaults before it reasons
- identify the likely issue type
- choose what to validate first
- generate the first probe
- mutate request details for follow-up probes

This is where the fuzzing-like idea fits.

### 3. Execution Layer

- `Policy Enforcer`
- `Tool Selector`
- `Tool Executor`

Meaning:

- block dangerous plans before they become real traffic
- choose and run only allowed tools

Tools stay separate:

- `Burp`
- `Raw HTTP`
- `Browser`
- `Template Scanner`
- `Response Diff`
- `Auth Inspector`
- `Schema / Surface Explorer`

### 4. Evidence Layer

- `Observation Store`
- `AI Analyzer`
- `Coverage Controller`
- `Verifier`
- `Finding Builder`
- `SR.json`

Meaning:

- collect results
- interpret them
- decide whether more probing is justified
- verify before emitting a structured candidate

## Fuzzing-Like Loop Mapping

The fuzzing-style image maps to one internal loop inside `Solve`.

```mermaid
flowchart TD
    A[Policy Context] --> B[AI Strategy Planner]
    B --> C[AI Query Generator]
    C --> D[Policy Enforcer]
    D --> E[Tool Executor]
    E --> F[Observation Store]
    F --> G[AI Analyzer]
    G --> H[Coverage Controller]
    H --> C
```

Interpretation:

- `mutate` happens in `AI Query Generator`
- `Policy Context` gives the AI the default safety and scope rules
- `Policy Enforcer` blocks unsafe actions before execution
- `AI Analyzer` detects behavior changes and anomaly signals
- `Coverage Controller` decides whether exploration should continue
- feedback loop is `Coverage Controller -> AI Query Generator`

## Policy Context

`Policy Context` is the policy that the AI reads before it plans or mutates.

It belongs near the reasoning stage because it shapes:

- what the AI is allowed to propose
- which risk level is acceptable
- what categories need extra caution
- what stop conditions should be preferred by default

Typical contents:

- scope boundaries
- category defaults
- low-risk probing rules
- preferred tool families
- disallowed mutation patterns

## Policy Enforcer

`Policy Enforcer` is the hard gate before real execution.

It belongs between query generation and tool execution because it prevents:

- dangerous HTTP methods
- out-of-scope destinations
- unsafe file upload tests
- excessive retries or brute-force behavior
- sensitive path execution
- invalid auth-context switching

Typical checks:

- tool allowlist
- method allowlist
- path denylist
- retry limit
- target allowlist
- per-category hard blocks

## Coverage Controller

Coverage should not depend only on LLM judgement.

Recommended split:

- `AI Analyzer`
  - detect new signals
  - summarize anomalies
  - suggest a next action

- `Coverage Controller`
  - apply deterministic progress rules
  - decide continue vs stop
  - decide whether the next probe is allowed

Examples of explicit coverage rules:

- stop after `N` probe loops
- continue only if a new response class appeared
- continue only if status/body/auth signals changed
- stop immediately after one strong finding
- downgrade weak signals to informational

## CLI Agent Implementation

If the AI backend is `Codex CLI` or `Claude CLI`, the clean implementation is:

- use the CLI only for `reasoning`
- keep tool execution in your own runtime
- enforce structured JSON contracts for every plan/analyze pass
- apply policy once before reasoning and again before execution

Runtime shape:

```text
RR.json
  -> Solve Job Queue
  -> Policy Context
  -> Agent Adapter
  -> Structured Plan JSON
  -> Policy Enforcer
  -> Tool Runtime
  -> Observation Bundle
  -> Agent Adapter
  -> Structured Analysis JSON
  -> Coverage Controller
  -> SR.json
```

## Runtime Components

### `solve_runner`

- top-level loop over AP jobs
- loads `RR.json`
- creates per-AP solve tasks
- writes final `SR.json`

### `agent_adapter`

- common interface for all AI backends
- hides backend-specific CLI behavior

Contract:

```text
plan(ap_context) -> plan_json
analyze(observation_bundle) -> analysis_json
```

### `policy_context`

- injects safe defaults into the AI input
- keeps planning grounded in explicit rules
- recommended source: `configs/policy.yaml`

### `policy_enforcer`

- validates generated probes before execution
- strips or blocks disallowed actions
- recommended source: `configs/policy.yaml`

### `tool_runtime`

- receives selected tools from the plan
- runs only those tools
- collects observation output

### `coverage_controller`

- receives analysis output
- decides whether another probe loop should run
- keeps progress deterministic
- recommended source: `configs/policy.yaml`

### `result_writer`

- converts verified findings into `SR.json`

## Backend Strategy

Treat `Codex CLI` and `Claude CLI` as interchangeable backends behind one adapter.

```text
Solve Engine
  -> Agent Adapter
      -> Claude CLI Backend
      -> Codex CLI Backend
```

This keeps:

- one solve pipeline
- one AP job format
- one observation format
- backend swap without changing the rest of solve

## Required JSON Contracts

Never let the rest of solve depend on raw free-text model output.

### Plan JSON

```json
{
  "ap_id": "ap_004",
  "category": "IDOR",
  "hypothesis": "object reference may be accessible across identities",
  "selected_tools": [
    "burp_replay",
    "session_diff_runner"
  ],
  "probe_plan": [
    "replay baseline request",
    "mutate object identifier",
    "compare response across identity contexts"
  ],
  "stop_condition": "stop after 3 low-risk probes or one high-signal delta",
  "metadata": {}
}
```

### Analysis JSON

```json
{
  "ap_id": "ap_004",
  "verdict": "suspicious",
  "confidence": 0.78,
  "summary": "response changed after object identifier mutation",
  "evidence_signals": [
    "status code delta",
    "body field delta"
  ],
  "next_action": "run one more identity-based comparison",
  "emit_finding": false,
  "metadata": {}
}
```

## Recommended Solve Loop

```text
for each attack_point in RR.json:
  1. build AP context
  2. add policy context
  3. ask agent backend for plan JSON
  4. validate the generated probe through policy enforcer
  5. run selected tools
  6. collect observation bundle
  7. ask agent backend for analysis JSON
  8. ask coverage controller whether to continue
  9. if continue:
       generate next probe and loop
     else:
       verify and write candidate result
```

## Team Rule

Keep this stable:

- `Recon` decides what exists
- `Solve` decides how to validate it
- AI backends return structured decisions
- `Policy Context` shapes what the AI is allowed to think about
- `Policy Enforcer` controls what is allowed to execute
- `Coverage Controller` controls how long exploration continues
- tool runtime performs real execution

That prevents the CLI from turning into an unbounded free-form actor.

## Suggested Policy File

Recommended starting point:

```text
configs/policy.yaml
```

This file should define:

- AI planning defaults
- execution allow/deny rules
- category-specific defaults
- explicit coverage progress rules
- verifier thresholds
