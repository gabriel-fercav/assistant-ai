import gradio as gr
from agents import Runner, SQLiteSession, MaxTurnsExceeded
from .agents.financial import financial_agent
from .context import FinancialContext


session = SQLiteSession("financial_assistant")


async def chat(message, history):
    try:
        response = await Runner.run(
            financial_agent,
            message,
            session=session,
            context=FinancialContext(),
            max_turns=10
        )

        return response.final_output

    except MaxTurnsExceeded:
        return "Não consegui concluir sua solicitação."


def start_gradio():
    gr.ChatInterface(fn=chat, title="Personal Assistant").launch()


if __name__ == "__main__":
    start_gradio()