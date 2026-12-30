"""The agent loop, written by hand with no framework.

    call the model -> tool calls? -> run them, append the results -> call again
                   -> no tool calls -> return the text
"""

from __future__ import annotations

import logging

import config
from tools import LAB_TOOLS, run_tool

log = logging.getLogger("agent")

STOP_MESSAGE = "I stopped because I reached the maximum number of steps. Please rephrase the question."


def assistant_entry(message) -> dict:
    """The assistant message as a plain dict, including its tool calls."""
    entry = {"role": "assistant", "content": message.content or ""}
    if message.tool_calls:
        entry["tool_calls"] = [
            {
                "id": call.id,
                "type": "function",
                "function": {"name": call.function.name, "arguments": call.function.arguments},
            }
            for call in message.tool_calls
        ]
    return entry


def run_agent(
    user_message: str,
    *,
    history: list[dict] | None = None,
    system_prompt: str = config.LAB_SYSTEM_PROMPT,
    tools: list[dict] = LAB_TOOLS,
    max_iterations: int = config.MAX_ITERATIONS,
    client=None,
    model: str | None = None,
) -> str:
    """Answer one user message, running tools for the model until it returns text."""
    client = client or config.make_client()
    allowed = {tool["function"]["name"] for tool in tools}
    messages = [
        {"role": "system", "content": system_prompt},
        *(history or []),
        {"role": "user", "content": user_message},
    ]

    iteration = 0
    while iteration < max_iterations:
        iteration += 1
        response = client.chat.completions.create(
            model=model or config.LLM_MODEL, messages=messages, tools=tools, **config.LLM_OPTIONS
        )
        message = response.choices[0].message

        if not message.tool_calls:
            log.info("step %d | final answer", iteration)
            return message.content or ""

        # The assistant message goes first: each tool result refers to a call id inside it.
        messages.append(assistant_entry(message))
        for call in message.tool_calls:
            name, arguments = call.function.name, call.function.arguments
            result = run_tool(name, arguments, allowed)
            log.info("step %d | tool=%s | arguments=%s | result=%s", iteration, name, arguments, result)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})

    log.warning("stopped after %d iterations", max_iterations)
    return STOP_MESSAGE


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    log.setLevel(logging.INFO)
    question = "What time is it in Cairo and in Tokyo, and what is (17.5 + 4) * 12?"
    print("Question:", question)
    print("Answer:", run_agent(question))
