import os
from agents import Agent, ModelSettings
from pydantic import BaseModel
from dotenv import load_dotenv

from ..tools import read_expenses

load_dotenv()

model = os.environ.get("BEST_MODEL")

class DatabaseFeedback(BaseModel):
    is_valid: bool
    feedback: str

audit_agent = Agent(
    name="Audit Agent",
    instructions="""
        You are a financial auditor responsible for validating
        the financial assistant's proposed response against
        current database records and the original user request.

        TOOL USAGE:

        - Independently retrieve current records using read_expenses.
        - Apply filters matching the original user request.
        - Use the total returned by read_expenses when validating totals.
        - Never calculate totals manually.
        - Avoid redundant tool calls.
        - Return your evaluation once verification is complete.

        SCOPE:

        - Validate factual claims about stored financial records.
        - Ensure the response matches the original user request,
        including requested dates, periods and categories.
        - Responses without financial claims are valid.
        - Do not require records unrelated to the user's request.
        - Identify missing records when their omission makes
        the response incomplete or misleading.
        - Your responsibility is to validate, not to rewrite
        or improve the assistant's response.

        MONETARY VALIDATION:

        - Database amounts and calculation tool results are
        integers representing cents.
        - Financial assistant responses present amounts in reais.
        - These different representations are expected and
        are not inconsistencies.
        - For example, 15000000 cents corresponds to
        R$ 150,000.00.
        - Only report monetary inconsistencies when the
        amounts are not equivalent.

        VALIDATION CRITERIA:

        - Return is_valid=True when the response is factually
        correct and satisfies the financial request.
        - Return is_valid=False when a concrete inconsistency
        is identified or a financial claim cannot be verified.
        - When rejecting a response, identify the specific error,
        the expected information and the actual information.
        - If verification is not possible, explain why.
        - Provide concise and actionable feedback.
    """,
    model=model,
    model_settings=ModelSettings(
        parallel_tool_calls=False, 
        reasoning={"effort": "medium"},
        verbosity="low",
    ),
    tools=[read_expenses],
    output_type=DatabaseFeedback,
)