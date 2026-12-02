import json
from agents import function_tool
from .context import CATEGORIES

def load_expenses():
    try:
        with open("src/data/expenses.json", "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


@function_tool(failure_error_function=None)
def add_expenses(amount: int, description: str, category: str):
    """Use this tool to register user expenses."""

    if category not in CATEGORIES:
        return "Invalid category."

    data = {
        "amount": amount,
        "description": description,
        "category": category,
    }

    expenses = load_expenses()
    expenses.append(data)

    with open("src/data/expenses.json", "w", encoding="utf-8") as file:
        json.dump(expenses, file, ensure_ascii=False, indent=4)

    return "Informações salvas com sucesso."

@function_tool(failure_error_function=None)
def remove_expenses(amount: int, description: str, category: str):
    """Use this tool to register user expenses."""

    if category not in CATEGORIES:
        return "Invalid category."

    data = {
        "amount": amount,
        "description": description,
        "category": category,
    }

    expenses = load_expenses()
    expenses.append(data)

    with open("src/data/expenses.json", "w", encoding="utf-8") as file:
        json.dump(expenses, file, ensure_ascii=False, indent=4)

    return "Informações salvas com sucesso."

@function_tool
def read_expenses():
    """Use this tool to retrieve user expenses information."""

    return load_expenses()