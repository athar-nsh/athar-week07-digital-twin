"""The public chat page of the digital twin (Gradio)."""

from __future__ import annotations

import logging
from datetime import date

import gradio as gr

import config
from agent import run_agent
from theme import AVATAR, CSS, THEME, identity_html
from tools import TWIN_TOOLS

logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(message)s")
logging.getLogger("agent").setLevel(logging.INFO)


def plain_text(content) -> str:
    """Gradio may store a message as a string or as a list of parts. Keep the text."""
    if isinstance(content, str):
        return content
    if isinstance(content, dict):
        return content.get("text") or ""
    if isinstance(content, list):
        return "\n".join(filter(None, (plain_text(part) for part in content)))
    return ""


def clean_history(history: list[dict]) -> list[dict]:
    """Only role and text, only the latest turns."""
    turns = [
        {"role": turn["role"], "content": plain_text(turn["content"])}
        for turn in history
        if turn["role"] in ("user", "assistant")
    ]
    return turns[-config.MAX_HISTORY_MESSAGES :]


_usage = {"day": None, "count": 0}


def within_daily_limit() -> bool:
    """Count today's messages. The count is kept in memory and restarts with the app."""
    today = date.today()
    if _usage["day"] != today:
        _usage.update(day=today, count=0)
    _usage["count"] += 1
    return _usage["count"] <= config.MAX_MESSAGES_PER_DAY


def chat(message: str, history: list[dict]) -> str:
    if len(message) > config.MAX_MESSAGE_CHARS:
        return f"Please keep the message under {config.MAX_MESSAGE_CHARS} characters."
    if not within_daily_limit():
        return "The daily message limit has been reached. Please come back tomorrow."
    try:
        return run_agent(
            message,
            history=clean_history(history),
            system_prompt=config.twin_system_prompt(message),
            tools=TWIN_TOOLS,
        )
    except Exception:  # visitors get a short message; the details stay in the log
        logging.exception("the model request failed")
        return "The assistant is not available right now. Please try again later."


with gr.Blocks(title=f"Digital Twin of {config.OWNER_NAME}") as demo:
    with gr.Row(elem_id="layout"):
        with gr.Column(scale=4, min_width=300, elem_id="identity"):
            gr.HTML(identity_html())
        with gr.Column(scale=7, min_width=340):
            gr.ChatInterface(
                chat,
                chatbot=gr.Chatbot(
                    elem_id="twin-chat", show_label=False, height=600, avatar_images=(None, AVATAR)
                ),
                textbox=gr.Textbox(
                    elem_id="twin-input",
                    show_label=False,
                    placeholder="Ask a question - اكتب سؤالك",
                    submit_btn=True,
                    stop_btn=True,
                ),
                examples=[
                    "What are your research interests?",
                    "ما هي مجالات أبحاثك؟",
                    "Which courses do you teach?",
                    "I would like to get in touch with you.",
                ],
                cache_examples=False,
            )

if __name__ == "__main__":
    demo.launch(theme=THEME, css=CSS, footer_links=[])
