from agents import Agent, ModelSettings
from dotenv import load_dotenv

from .tools import add_expenses, read_expenses
from .context import INSTRUCTIONS

load_dotenv()

financial_agent = Agent(
    name="Financial Assistant",
    handoff_description="Secretary agent for daily tasks",
    instructions=INSTRUCTIONS,
    model="gpt-4o-mini",
    model_settings=ModelSettings(
        parallel_tool_calls=False,
    ),
    tools=[add_expenses, read_expenses]

)