from agents import function_tool
from datetime import datetime

from .database import supabase
from .context import CATEGORIES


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
def read_expenses():
    """Use this tool to retrieve user expenses information."""

    response = supabase.table("expenses").select("*").execute()

    return response.data
    