# AI Financial Assistant

A conversational personal finance assistant built with the **OpenAI Agents SDK**, Python, and Supabase. It combines natural-language expense management with a multi-agent evaluation workflow designed to improve the reliability of financial responses.

Unlike a conventional chatbot, the assistant interacts with a real database through typed function tools, maintains conversational context, delegates monetary calculations to Python, and uses a dedicated auditing agent to detect factual and semantic inconsistencies before delivering financial information.

> **Project status:** Active development — single-user prototype and AI engineering portfolio project. All demonstration data is fictional.

## Features

- Register expenses using natural language, with automatic category selection and date interpretation.
- Retrieve stored expenses, including queries for a specific month and year.
- Delete expenses through explicit natural-language requests.
- Maintain conversational context across successive messages using SQLite sessions.
- Use integer-based monetary storage and dedicated calculation tools instead of relying on LLM arithmetic.
- Validate proposed financial responses through an independent, read-only auditing agent.
- Refine rejected responses using structured evaluator feedback.
- Inspect agent execution, tool calls, and nested evaluations through SDK tracing.

## Architecture

The application follows a manager-style multi-agent architecture. The Financial Agent owns the conversation and delegates response evaluation to the Audit Agent through the **Agent-as-a-Tool** pattern, rather than transferring conversation ownership through a handoff.

```mermaid
flowchart TD
    U[User] --> UI[Gradio Chat Interface]
    UI --> F[Financial Agent]
    S[(SQLite Session)] <--> F
    F <-->|Read and write tools| DB[(Supabase / PostgreSQL)]
    F <-->|Calculation tools| C[Python Runtime Context]
    F -->|Original request and proposed response| A[Audit Agent]
    A <-->|Read-only tools| DB
    A <-->|Calculation tools| C
    A -->|Structured evaluation| V{Valid response?}
    V -->|Rejected: feedback| F
    V -->|Approved: return control| F
    F -->|Final response| UI
```

### Financial Agent

Responsible for interpreting user intent, choosing appropriate tools, managing expenses, preparing responses, and coordinating the auditing workflow. Dynamic instructions provide the current date, category definitions, monetary conventions, and operational rules.

### Audit Agent

A specialized LLM-as-a-Judge that independently retrieves database records and checks the proposed response against both the stored data and the original request. It has no access to expense creation or deletion tools.

Its evaluation is returned as a typed Pydantic model:

```python
class DatabaseFeedback(BaseModel):
    is_valid: bool
    feedback: str
```

The evaluator checks factual accuracy, monetary equivalence, relevant dates and categories, misleading omissions, and consistency between the response's organization and the underlying records.

## Evaluator-Optimizer Workflow

The project implements an instruction-driven **Evaluator-Optimizer** pattern using nested agent execution:

1. The Financial Agent retrieves or modifies financial records as required by the request.
2. It prepares a response and invokes the Audit Agent, passing the original request and the proposed response.
3. The Audit Agent independently retrieves relevant records and returns structured feedback.
4. If rejected, the Financial Agent is instructed to refine its response and submit it for another evaluation without repeating database writes.
5. If approved, the Financial Agent delivers the response to the user.

```mermaid
sequenceDiagram
    actor User
    participant F as Financial Agent
    participant D as Supabase
    participant A as Audit Agent
    User->>F: Request expenses
    F->>D: Retrieve records
    D-->>F: Financial data
    F->>A: Original request + draft response
    A->>D: Independently retrieve records
    D-->>A: Financial data
    A-->>F: Rejected + structured feedback
    F->>F: Refine proposed response
    F->>A: Submit revised response
    A->>D: Verify current records
    D-->>A: Financial data
    A-->>F: Approved
    F-->>User: Final response
```

### Observed Self-Correction Example

During a regular expense retrieval test using fictional data, the Financial Agent generated a response containing a subtle semantic inconsistency: an internet expense dated December 2 was grouped under November, despite displaying the correct date and amount.

**Initial response excerpt (translated):**

```text
November 2026
- 02/11 — Internet: R$ 150.00
- 02/12 — Internet: R$ 110.00
```

The Audit Agent detected the conflict between the transaction date and the month heading and rejected the proposed response.

**Evaluator feedback (translated):**

```json
{
  "is_valid": false,
  "feedback": "The R$ 110.00 internet expense is listed under November, but its recorded date is December 2, 2026. It should appear under December; November already contains another internet expense of R$ 150.00 dated November 2."
}
```

The Financial Agent received the feedback, submitted a revised response, and obtained an approved second evaluation (`is_valid: true`). The workflow then returned a final response without manual intervention.

This demonstrates why semantic evaluation is useful alongside deterministic validation: individual record fields can be correct while their presentation still communicates incorrect information. The inconsistency emerged spontaneously during testing rather than being injected into the proposed response.

### Observed Execution Trace

| Metric | Observed result |
| --- | ---: |
| Audit Agent executions | 2 |
| Initial evaluation | Rejected |
| Second evaluation | Approved |
| Total execution time | 31.06 seconds |

These results describe one observed execution, not a benchmark or a general accuracy guarantee. The additional model calls and database queries introduce a reliability-versus-latency trade-off that will be evaluated as the project evolves.

## Function Calling and Data Integrity

The agents interact with the application through typed Python functions exposed using the SDK's `@function_tool` decorator.

| Tool | Responsibility | Access |
| --- | --- | --- |
| `add_expenses` | Validate and insert an expense | Financial Agent |
| `delete_expenses` | Delete an expense by ID | Financial Agent |
| `read_expenses` | Retrieve stored expenses | Both agents |
| `read_expenses_by_month` | Query a specific month and year | Both agents |
| `calculate_total` | Sum the records retrieved by the preceding read tool | Both agents |
| `audit_response` | Invoke the evaluator with the request and proposed response | Financial Agent |

Expense creation validates positive monetary amounts, supported categories, and ISO 8601 calendar dates before inserting records. Monthly retrieval applies database-side date filtering using an inclusive start date and exclusive end date, including December-to-January transitions.

The application currently defines nine expense categories: food, housing, transportation, health, leisure, subscriptions, education, personal shopping, and other expenses.

### Monetary Representation

Amounts are stored as integers in the smallest currency unit to avoid floating-point rounding issues in storage and arithmetic. For example, `R$ 125.90` is stored as `12590` cents. The calculation tool is designed to sum these integer values in Python; the model handles interpretation and presentation rather than performing the arithmetic itself.

### Context and Conversation State

Two distinct mechanisms manage state:

- **Conversational state:** `SQLiteSession` maintains conversation history across requests during the running application. It is currently configured without a persistent database file.
- **Runtime context:** a `FinancialContext` dataclass stores the most recently retrieved expense records for dependent tools. A new context is created for each user request and is shared within its agent workflow.

Financial records remain in Supabase. Conversation history is not treated as the authoritative source of financial data.

## Execution Controls and Observability

The application uses sequential tool execution (`parallel_tool_calls=False`) to support dependencies between retrieval and calculation tools. The main agent is limited to 10 turns per run, and each delegated audit execution is limited to 5 turns. The main application handles `MaxTurnsExceeded` with a user-facing fallback.

The financial instructions also limit evaluation to two attempts per request and prohibit repeated database writes during refinement. These two policies are prompt-based, not independently enforced counters or transactional guarantees. Turn limits bound agent execution but do not impose a fixed token or monetary budget.

The OpenAI Agents SDK provides tracing for model generations, function calls, delegated agent executions, and timing. Traces are used to inspect failures, verify evaluation outcomes, and identify performance bottlenecks.

## Tech Stack

| Technology | Purpose |
| --- | --- |
| Python 3.12+ | Application and agent tools |
| OpenAI Agents SDK | Agent orchestration, tool calling, sessions, and tracing |
| OpenAI models | Natural-language reasoning and response evaluation |
| Pydantic | Typed evaluator output |
| Supabase / PostgreSQL | Financial data persistence and querying |
| SQLite | Conversation session management |
| Gradio | Interactive development interface |
| uv | Dependency and environment management |
| python-dotenv | Environment configuration |

## Getting Started

### Prerequisites

- Python 3.12 or later and [uv](https://docs.astral.sh/uv/).
- An OpenAI API key with access to the configured model.
- A Supabase project with an `expenses` table and appropriate access permissions.

### Installation

```bash
git clone https://github.com/gabriel-fercav/assistant-ai.git
cd assistant-ai
uv sync
```

Create a `.env` file in the project root:

```dotenv
OPENAI_API_KEY=your_openai_api_key
BEST_MODEL=your_supported_openai_model_id
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_key
```

Both agents currently use the model configured by `BEST_MODEL`. Keep API keys out of version control and use an isolated development database for experiments.

### Database Setup

The application expects an `expenses` table in the `public` schema with at least the following fields. An example minimal schema for local development is provided below; it is not a migration shipped with the project.

```sql
create table public.expenses (
    id bigint generated by default as identity primary key,
    amount bigint not null check (amount > 0),
    description text not null,
    category text not null,
    expense_date date not null,
    created_at timestamptz not null default now()
);
```

Configure database permissions for the server-side key used by the application. Do not expose a privileged key to a browser or disable security policies simply to make the prototype work.

### Run the Application

```bash
uv run -m task_agent
```

Open the local URL printed by Gradio in your browser.

### Example Prompts

The following examples use Portuguese, reflecting the current financial categories and currency formatting:

```text
Gastei R$ 85,90 no supermercado hoje.
Quais são meus gastos?
Quanto gastei em novembro de 2026?
Exclua a conta de internet de R$ 110,00.
```

## Project Structure

```text
assistant-ai/
├── src/
│   └── task_agent/
│       ├── agents/
│       │   ├── financial.py    # Main agent and evaluator orchestration
│       │   └── audit.py        # Read-only evaluator and structured output
│       ├── __init__.py
│       ├── __main__.py         # Gradio interface and agent execution
│       ├── context.py          # Runtime state, categories, and instructions
│       ├── database.py         # Supabase client configuration
│       ├── guardrails.py       # Earlier output-guardrail experiment
│       └── tools.py            # Database operations and monetary tools
├── pyproject.toml
├── uv.lock
├── LICENSE
└── README.md
```

The current evaluator workflow uses `Agent.as_tool()`. The earlier output guardrail implementation remains in the repository but is not attached to the active Financial Agent.

## Roadmap

- [ ] Automated evaluations for financial accuracy and evaluator false positives/negatives.
- [ ] Stronger programmatic enforcement of evaluation and write-operation policies.
- [ ] Latency and token-cost optimization, including model selection per agent.
- [ ] Additional financial queries and supported expense operations.
- [ ] Receipt image ingestion and expense extraction.
- [ ] FastAPI backend and React frontend.
- [ ] Authentication, per-user data isolation, and persistent user-specific sessions.

## Current Scope

This is an experimental single-user application, not a production-ready financial platform. Its primary engineering focus is reliable agent orchestration, grounded tool use, semantic response evaluation, and iterative improvement. The evaluator remains probabilistic, and successful test executions do not establish a guarantee of accuracy or safe database mutation.

## License

See [LICENSE](LICENSE) for licensing information.
