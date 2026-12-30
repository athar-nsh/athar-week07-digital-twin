"""The tools: Python functions, hand-written JSON schemas, and a safe dispatch table.

The model never runs anything. It returns a tool name and arguments as text,
and run_tool() decides whether that name is known and calls the function.
"""

from __future__ import annotations

import ast
import json
import operator
import re
from datetime import datetime
from zoneinfo import ZoneInfo

import requests

import config

# ---------------------------------------------------------------- Part 1 tools


def get_time(timezone: str) -> str:
    """Current date and time in an IANA time zone, for example Africa/Cairo."""
    try:
        now = datetime.now(ZoneInfo(timezone))
    except Exception:
        raise ValueError(f"unknown time zone '{timezone}'. Use an IANA name such as Africa/Cairo") from None
    return now.strftime("%Y-%m-%d %H:%M:%S %Z (%A)")


BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}
MAX_EXPRESSION_CHARS = 200
MAX_EXPONENT = 100
MAX_ABS_VALUE = 1e100


def _evaluate(node: ast.AST) -> int | float:
    """Walk the syntax tree. Anything that is not a number or a listed operator is refused."""
    if isinstance(node, ast.Expression):
        return _evaluate(node.body)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        value = node.value
    elif isinstance(node, ast.BinOp) and type(node.op) in BINARY_OPERATORS:
        left, right = _evaluate(node.left), _evaluate(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > MAX_EXPONENT:
            raise ValueError(f"exponent is larger than {MAX_EXPONENT}")
        value = BINARY_OPERATORS[type(node.op)](left, right)
    elif isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPERATORS:
        value = UNARY_OPERATORS[type(node.op)](_evaluate(node.operand))
    else:
        raise ValueError(f"'{type(node).__name__}' is not allowed. Use numbers and + - * / // % ** ( ) only")
    if isinstance(value, complex) or abs(value) > MAX_ABS_VALUE:
        raise ValueError("the result is outside the supported range")
    return value


def calculate(expression: str) -> str:
    """Evaluate arithmetic without eval()."""
    if len(expression) > MAX_EXPRESSION_CHARS:
        raise ValueError(f"expression is longer than {MAX_EXPRESSION_CHARS} characters")
    try:
        tree = ast.parse(expression.strip(), mode="eval")
    except SyntaxError:
        raise ValueError(f"'{expression}' is not a valid arithmetic expression") from None
    return str(_evaluate(tree))


# ---------------------------------------------------------------- Part 3 tools


def push(text: str) -> str:
    """Send a notification with Pushover or ntfy.sh. Print it if neither is configured."""
    if config.PUSHOVER_USER and config.PUSHOVER_TOKEN:
        response = requests.post(
            "https://api.pushover.net/1/messages.json",
            data={"user": config.PUSHOVER_USER, "token": config.PUSHOVER_TOKEN, "message": text},
            timeout=10,
        )
        channel = "pushover"
    elif config.NTFY_TOPIC:
        response = requests.post(
            f"https://ntfy.sh/{config.NTFY_TOPIC}", data=text.encode("utf-8"), timeout=10
        )
        channel = "ntfy"
    else:
        print(f"[PUSH] {text}", flush=True)
        return "printed"
    if not response.ok:  # the URL is left out of the error because it can hold the topic
        raise RuntimeError(f"the {channel} notification failed with status {response.status_code}")
    return channel


def record_user_details(email: str, name: str = "not provided") -> str:
    email = email.strip()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError(f"'{email}' is not a valid email address. Ask the visitor for it")
    push(f"Digital twin - contact request: {name.strip()[:100]} <{email[:200]}>")
    return "Recorded. The contact details were passed on."


def record_unknown_question(question: str) -> str:
    push(f"Digital twin - unanswered question: {question.strip()[:500]}")
    return "Recorded. The question was passed on. Tell the visitor you do not have this information."


# ---------------------------------------------------------------- schemas (written by hand)

GET_TIME_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_time",
        "description": "Get the current date and time in a given time zone.",
        "parameters": {
            "type": "object",
            "properties": {
                "timezone": {
                    "type": "string",
                    "description": "IANA time zone name, for example Africa/Cairo or Asia/Tokyo",
                }
            },
            "required": ["timezone"],
            "additionalProperties": False,
        },
    },
}

CALCULATE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "calculate",
        "description": "Evaluate an arithmetic expression exactly. Use it for every calculation.",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Numbers with + - * / // % ** and parentheses, for example (17 + 3) * 2.5",
                }
            },
            "required": ["expression"],
            "additionalProperties": False,
        },
    },
}

RECORD_USER_DETAILS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "record_user_details",
        "description": "Record a visitor who wants to get in touch and has given an email address.",
        "parameters": {
            "type": "object",
            "properties": {
                "email": {"type": "string", "description": "The email address the visitor typed"},
                "name": {"type": "string", "description": "The visitor's name, if they gave it"},
            },
            "required": ["email"],
            "additionalProperties": False,
        },
    },
}

RECORD_UNKNOWN_QUESTION_SCHEMA = {
    "type": "function",
    "function": {
        "name": "record_unknown_question",
        "description": (
            "Always use this tool when the visitor asks something about her that the bio does not answer, "
            "including personal questions such as age, family, salary or favourite things."
        ),
        "parameters": {
            "type": "object",
            "properties": {"question": {"type": "string", "description": "The question, as the visitor asked it"}},
            "required": ["question"],
            "additionalProperties": False,
        },
    },
}

LAB_TOOLS = [GET_TIME_SCHEMA, CALCULATE_SCHEMA]
TWIN_TOOLS = [RECORD_USER_DETAILS_SCHEMA, RECORD_UNKNOWN_QUESTION_SCHEMA]

# ---------------------------------------------------------------- dispatch

DISPATCH = {
    "get_time": get_time,
    "calculate": calculate,
    "record_user_details": record_user_details,
    "record_unknown_question": record_unknown_question,
}


def run_tool(name: str, arguments: str, allowed: set[str] | None = None) -> str:
    """Run one requested tool. Every failure comes back as text the model can read.

    `allowed` holds the tools offered in this conversation, so the public twin
    cannot be talked into calling a tool it was not given.
    """
    function = DISPATCH.get(name)
    if function is None or (allowed is not None and name not in allowed):
        return f"Error: unknown tool '{name}'"
    try:
        parsed = json.loads(arguments or "{}")
        if not isinstance(parsed, dict):
            raise ValueError("arguments must be a JSON object")
        return str(function(**parsed))
    except Exception as error:
        return f"Error: {type(error).__name__}: {error}"
