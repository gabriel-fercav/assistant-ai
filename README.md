## LLM-as-a-Judge & Self-Correction

The application implements an agentic Evaluator-Optimizer
workflow using the OpenAI Agents SDK.

The Financial Agent delegates response validation to an
independent Audit Agent through the Agent-as-a-Tool pattern.
The auditor retrieves current database records independently
and evaluates the proposed response for factual accuracy,
monetary consistency, and alignment with the user's request.

When an inconsistency is detected, the Financial Agent
receives structured feedback, refines its proposed response,
and submits it for another evaluation before responding
to the user.

### Architecture

```mermaid
flowchart TD
    U[User Request] --> F[Financial Agent]
    F --> T[Financial Tools]
    T --> F
    F --> A[Audit Agent]
    A --> D[Independent Database Query]
    D --> A
    A --> V{Response Valid?}
    V -->|No: Structured Feedback| F
    V -->|Yes: Approval| R[Financial Agent]
    R --> O[Final Response]
```

### Self-Correction Validation Example

During a regular expense retrieval request, the Financial
Agent incorrectly grouped a December expense under November,
despite presenting the correct transaction date and amount.

The Audit Agent independently queried the database,
identified the semantic inconsistency, and returned
structured feedback.

**Initial evaluation:**

```json
{
  "is_valid": false,
  "feedback": "An internet expense of R$ 110.00 was grouped under November, but its registered date is December 2, 2026. It should appear under December."
}
```

The Financial Agent processed the feedback and submitted
a revised response for a second evaluation, which was
successfully approved.

This example demonstrates the evaluator's ability to detect
contextual and semantic inconsistencies beyond simple
numerical discrepancies.

### Engineering Highlights

- LLM-as-a-Judge with Pydantic structured outputs.
- Agent-as-a-Tool orchestration without handoffs.
- Independent database verification.
- Autonomous response refinement based on evaluator feedback.
- Deterministic monetary calculations through Python tools.
- Shared runtime context for dependent tool execution.
- Bounded agent execution to prevent unbounded loops.
- Observable multi-agent execution through SDK tracing.

### Execution Trace

The validation and refinement workflow was observed through
the OpenAI Agents SDK tracing platform.

| Metric | Observed result |
|---|---:|
| Financial Agent turns | 5 |
| Audit Agent executions | 2 |
| Total LLM calls | 11 |
| Database queries | 3 |
| Initial evaluation | Rejected |
| Second evaluation | Approved |
| Total execution time | 31.06 seconds |

The entire evaluation and refinement cycle was orchestrated
by the Financial Agent without external retry loops or
manual reconstruction of conversation history.

Audit invocation and response refinement are currently
instruction-driven, while execution limits are enforced
programmatically.