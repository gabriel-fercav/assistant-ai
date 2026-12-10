from agents import function_tool, RunContextWrapper
from datetime import datetime, date

from .database import supabase
from .context import CATEGORIES, FinancialContext


@function_tool(failure_error_function=None)
def add_expenses(amount: int, description: str, category: str, expense_date: str):
    """
    Use this tool to register user expenses.
    Amount must be a positive integer in the smallest unit of the user's currency (such as cents).
    Date must be in the format ISO 8601 (YYYY-MM-DD), no other format is allowed. 
    If the user does not specify an expense date, use the current date provided in the agent instructions.
    """

    payload = {
        "amount": amount,
        "description": description,
        "category": category,
        "expense_date": expense_date,
    }
    
    if category not in CATEGORIES:
        return "Invalid category."
    if amount <= 0:
        return "Amount must be a positive integer."
    
    try:
        parsed_date = datetime.strptime(expense_date, "%Y-%m-%d")

        if parsed_date.strftime("%Y-%m-%d") != expense_date:
            return "Invalid date format. Use YYYY-MM-DD."
    except ValueError:
        return "Invalid date. Use a valid date in YYYY-MM-DD format."

    try:
        supabase.table("expenses").insert(payload).execute()
        return "Expenses added successfully."
    except Exception as e:
        return f"Error adding expenses: {e}"


@function_tool(failure_error_function=None)
def delete_expenses(id: int, amount: int):
    """
    Use this tool to delete user expenses.
    An expense should only be deleted if the user expressly asks for it.
    """

    try:
        supabase.table("expenses").delete().eq("id", id).execute()
    except Exception as e:
        return f"Error deleting entry: {e}"

    return "Expense deleted successfully."


@function_tool
def read_expenses(ctx: RunContextWrapper[FinancialContext]):
    """Use this tool to retrieve user expenses information. """

    response = supabase.table("expenses").select("*").execute()

    ctx.context.expenses = response.data

    return response.data    


@function_tool
def read_expenses_by_month(
    ctx: RunContextWrapper[FinancialContext],
    month: int,
    year: int
):
    """Retrieve expenses for a given month and year.

    Month must be between 1 and 12.
    """

    start_date = date(year, month, 1)

    if month == 12:
        end_date = date(year + 1, 1, 1)
    else:
        end_date = date(year, month + 1, 1)

    response = (
        supabase.table("expenses")
        .select("*")
        .gte("expense_date", start_date.isoformat())
        .lt("expense_date", end_date.isoformat())
        .execute()
    )

    ctx.context.expenses = response.data

    return response.data


@function_tool(failure_error_function=None)
def update_expenses(
    id: int,
    amount: int | None = None,
    description: str | None = None,
    category: str | None = None,
    expense_date: str | None = None
):
    """
    Update an existing expense identified by its ID.

    Retrieve the existing expense before updating it.
    Only provide fields the user explicitly wants to change.
    Leave all other fields as None to preserve their values.
    The expense ID must never be updated and never presented
    to the user.

    Amount must be a positive integer in the smallest unit
    of the user's currency (such as cents).
    Date must follow ISO 8601 (YYYY-MM-DD).
    """

    payload = {}

    if amount is not None:
        if amount <= 0:
            return "Amount must be a positive integer."
        payload["amount"] = amount

    if description is not None:
        if not description.strip():
            return "Description cannot be empty."
        payload["description"] = description

    if category is not None:
        if category not in CATEGORIES:
            return "Invalid category."
        payload["category"] = category

    if expense_date is not None:
        try:
            parsed_date = datetime.strptime(
                expense_date, "%Y-%m-%d"
            )

            if parsed_date.strftime("%Y-%m-%d") != expense_date:
                return "Invalid date format. Use YYYY-MM-DD."

        except ValueError:
            return "Invalid date. Use YYYY-MM-DD."

        payload["expense_date"] = expense_date

    if not payload:
        return "No fields provided to update."

    try:
        response = (
            supabase.table("expenses")
            .update(payload)
            .eq("id", id)
            .select("*")
            .execute()
        )

        if not response.data:
            return "Expense not found or not accessible."

        return response.data[0]

    except Exception as e:
        return f"Error updating expense: {e}"


@function_tool
def calculate_total(ctx: RunContextWrapper[FinancialContext]) -> int | str:
    """Calculate the total amount of expenses retrieved by the last read tool. This total is in cents and must be converted before being presented to the user."""

    if ctx.context.expenses is None:
        return "Retrieve expenses before calculating the total."

    return sum(
        expense["amount"]
        for expense in ctx.context.expenses
    )
