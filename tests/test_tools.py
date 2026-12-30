import inspect
import re
from pathlib import Path

import pytest

import config
import tools
from tools import DISPATCH, LAB_TOOLS, TWIN_TOOLS, calculate, get_time, run_tool


@pytest.mark.parametrize(
    "expression, expected",
    [("2 + 3 * 4", "14"), ("(17.5 + 4) * 12", "258.0"), ("-7 // 2", "-4"), ("2 ** 10", "1024"), ("10 % 4", "2")],
)
def test_calculate(expression, expected):
    assert calculate(expression) == expected


@pytest.mark.parametrize(
    "expression",
    ["__import__('os').system('dir')", "open('x')", "a + 1", "'a' * 3", "[1, 2]", "True + 1", "2 ** 9999",
     "9 ** 99 ** 9", "(-8) ** 0.5", "1 +", "1 + " * 100 + "1"],
)
def test_calculate_refuses(expression):
    assert run_tool("calculate", f'{{"expression": "{expression}"}}').startswith("Error:")


def test_division_by_zero_is_returned_as_text():
    assert "ZeroDivisionError" in run_tool("calculate", '{"expression": "1/0"}')


def test_get_time():
    assert re.match(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d EES?T", get_time("Africa/Cairo"))
    assert "unknown time zone" in run_tool("get_time", '{"timezone": "Mars/Base"}')


@pytest.mark.parametrize("name", ["delete_files", "print", "run_tool", "push", ""])
def test_unknown_tool_returns_error(name):
    assert run_tool(name, "{}") == f"Error: unknown tool '{name}'"


def test_tool_not_offered_is_refused():
    assert run_tool("calculate", '{"expression": "1+1"}', {"get_time"}) == "Error: unknown tool 'calculate'"


@pytest.mark.parametrize("arguments", ["not json", "[1]", "{}", '{"wrong": 1}'])
def test_bad_arguments_return_error(arguments):
    assert run_tool("get_time", arguments).startswith("Error:")


def test_schemas_match_the_functions():
    schemas = LAB_TOOLS + TWIN_TOOLS
    assert {s["function"]["name"] for s in schemas} == set(DISPATCH)
    for schema in schemas:
        function = schema["function"]
        parameters = inspect.signature(DISPATCH[function["name"]]).parameters
        assert set(function["parameters"]["properties"]) == set(parameters)
        required = [n for n, p in parameters.items() if p.default is inspect.Parameter.empty]
        assert function["parameters"]["required"] == required


def test_no_eval_and_no_globals():
    source = Path(tools.__file__).read_text(encoding="utf-8")
    assert "globals()" not in source
    assert not re.search(r"(?<![\w.])eval\((?!\))", source)


def test_record_tools_print_without_a_key(capsys):
    assert run_tool("record_user_details", '{"email": "a@b.com", "name": "Sara"}').startswith("Recorded")
    assert run_tool("record_unknown_question", '{"question": "Favourite film?"}').startswith("Recorded")
    output = capsys.readouterr().out
    assert "Sara <a@b.com>" in output and "Favourite film?" in output


def test_invalid_email_is_not_recorded(capsys):
    assert run_tool("record_user_details", '{"email": "unknown"}').startswith("Error:")
    assert capsys.readouterr().out == ""


class Response:
    def __init__(self, status):
        self.status_code, self.ok = status, status < 400


def test_push_channels(monkeypatch):
    sent = []
    monkeypatch.setattr(tools.requests, "post", lambda url, **k: sent.append(url) or Response(200))
    monkeypatch.setattr(config, "NTFY_TOPIC", "secret-topic")
    assert tools.push("hi") == "ntfy"
    monkeypatch.setattr(config, "PUSHOVER_USER", "u")
    monkeypatch.setattr(config, "PUSHOVER_TOKEN", "t")
    assert tools.push("hi") == "pushover"
    assert sent == ["https://ntfy.sh/secret-topic", "https://api.pushover.net/1/messages.json"]


def test_failed_push_is_reported_without_the_topic(monkeypatch):
    monkeypatch.setattr(config, "NTFY_TOPIC", "secret-topic")
    monkeypatch.setattr(tools.requests, "post", lambda *a, **k: Response(500))
    result = run_tool("record_unknown_question", '{"question": "x"}')
    assert result.startswith("Error:") and "secret-topic" not in result
