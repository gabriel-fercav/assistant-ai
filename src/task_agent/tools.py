from agents import function_tool

from .database import supabase
from .context import CATEGORIES


@function_tool(failure_error_function=None)
def add_expenses(amount: int, description: str, category: str, date: str):
    """
    Use this tool to register user expenses.
    Amount must be a positive integer in the smallest unit of the user's currency (such as cents).
    Date must be in the format ISO 8601 (YYYY-MM-DD), no other format is allowed. 
    If the date is not provided, the current date must be used.
    """

    if category not in CATEGORIES:
        return "Invalid category."

    payload = {
        "amount": amount,
        "description": description,
        "category": category,
        "date": date,
    }

    try:
        supabase.table("expenses").insert(payload).execute()
        return "Expenses added successfully."
    except Exception as e:
        return f"Error adding expenses: {e}"


# @function_tool(failure_error_function=None)
# def remove_expenses(amount: int, description: str, category: str):
#     """Use this tool to register user expenses."""

#     if category not in CATEGORIES:
#         return "Invalid category."
# # 
#     data = {
#         "amount": amount,
#         "description": description,
#         "category": category,
#     }

#     expenses = load_expenses()
#     expenses.append(data)

#     with open("src/data/expenses.json", "w", encoding="utf-8") as file:
#         json.dump(expenses, file, ensure_ascii=False, indent=4)

#     return "Informações salvas com sucesso."


@function_tool
def read_expenses():
    """Use this tool to retrieve user expenses information."""

    response = supabase.table("expenses").select("*").execute()

    return response.data