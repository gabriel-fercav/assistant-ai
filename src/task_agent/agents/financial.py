import os
from agents import Agent, ModelSettings
from dotenv import load_dotenv

from ..tools import add_expenses, read_expenses, delete_expenses, read_expenses_by_month, calculate_total, update_expenses
from .audit import audit_agent
from ..context import dynamic_instructions

load_dotenv()

model = os.environ.get("BEST_MODEL")

audit_response = audit_agent.as_tool(
    tool_name="audit_response",
    tool_description=(
        """Validate the proposed financial response against
        current database records and the original user request.
        Provide both the original request and the proposed response.
        """
    )
)

financial_agent = Agent(
    name="Financial Assistant",
    handoff_description="Secretary agent for daily tasks",
    instructions=dynamic_instructions,
    model=model,
    model_settings=ModelSettings(
        parallel_tool_calls=False,
    ),
    tools=[add_expenses, delete_expenses, update_expenses, read_expenses, read_expenses_by_month, calculate_total, audit_response]
)