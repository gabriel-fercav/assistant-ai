import os
from agents import Agent, ModelSettings
from pydantic import BaseModel
from dotenv import load_dotenv

from ..tools import read_expenses, read_expenses_by_month, calculate_total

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

        - Independently retrieve current financial records
        before validating financial claims.
        - Use read_expenses for general expense queries.
        - Use read_expenses_by_month when validating expenses
        for a specific month and year.
        - Always use calculate_total when validating totals
        for the retrieved expenses.
        - Never calculate expense totals yourself.
        - Avoid redundant tool calls.
        - Return your evaluation once all necessary information
        has been verified.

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
    model_settings=ModelSettings(parallel_tool_calls=False),
    tools=[read_expenses, read_expenses_by_month, calculate_total],
    output_type=DatabaseFeedback,
)