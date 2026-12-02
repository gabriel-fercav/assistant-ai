from agents import Agent, ModelSettings
from dotenv import load_dotenv

from ..tools import add_expenses, read_expenses, delete_expenses
from ..guardrails import audit_guardrail
from ..context import dynamic_instructions

load_dotenv()

financial_agent = Agent(
    name="Financial Assistant",
    handoff_description="Secretary agent for daily tasks",
    instructions=dynamic_instructions,
    model="gpt-4o-mini",
    model_settings=ModelSettings(
        parallel_tool_calls=False,
    ),
    tools=[add_expenses, delete_expenses, read_expenses],
    output_guardrails=[audit_guardrail]
)