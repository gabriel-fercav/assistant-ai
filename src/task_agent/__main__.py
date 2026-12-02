import gradio as gr
from agents import Runner, SQLiteSession
from .agents.financial import financial_agent

session = SQLiteSession("financial_assistant")

async def chat(message, history):
    response = await Runner().run(financial_agent, message, session=session) 

    return response.final_output


def start_gradio():
    gr.ChatInterface(fn=chat, title="Personal Assistant").launch()


if __name__ == "__main__":
    start_gradio()