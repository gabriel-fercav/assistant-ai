from agents import Agent
from pydantic import BaseModel
from dotenv import load_dotenv

from ..tools import read_expenses

load_dotenv()

class DatabaseFeedback(BaseModel):
    is_valid: bool
    feedback: str

audit_agent = Agent(
    name="Audit Agent",
    instructions="""
    Validate the financial assistant's response against the database.

    Call read_expenses at most once and before anything else.

    After receiving the tool result, immediately return
    is_valid and feedback.

    If the data is insufficient, return is_valid=False.
    Never repeat a tool call.
    
    MONETARY RULES:

    - All monetary amounts stored in the database are positive
    integers representing the smallest unit of the user's
    currency (such as cents).
    - Convert monetary amounts to their smallest currency unit
    before calling expense creation or modification tools.
    - Convert stored amounts back to the user's currency
    before presenting them.
    - Example: R$ 125.90 must be stored as 12590.
    A stored amount of 12590 must be displayed as R$ 125.90.
    """,
    model="gpt-4o-mini",
    tools=[read_expenses],
    output_type=DatabaseFeedback,
)