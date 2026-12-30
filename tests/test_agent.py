import logging

from agent import STOP_MESSAGE, run_agent
from tests.fakes import FakeClient, calls, text
from tools import TWIN_TOOLS

TIME = ("get_time", '{"timezone": "Africa/Cairo"}')
MATH = ("calculate", '{"expression": "6 * 7"}')


def test_direct_answer():
    client = FakeClient(text("Hello"))
    assert run_agent("Hi", client=client) == "Hello"
    assert [m["role"] for m in client.requests[0]["messages"]] == ["system", "user"]


def test_two_calls_in_one_response_and_message_order():
    client = FakeClient(calls(TIME, MATH), text("done"))
    assert run_agent("q", client=client) == "done"
    messages = client.requests[1]["messages"]
    assert [m["role"] for m in messages] == ["system", "user", "assistant", "tool", "tool"]
    assert [c["id"] for c in messages[2]["tool_calls"]] == [m["tool_call_id"] for m in messages[3:]]
    assert messages[4]["content"] == "42"


def test_calls_in_sequence():
    client = FakeClient(calls(TIME), calls(MATH), text("done"))
    assert run_agent("q", client=client) == "done"
    assert len(client.requests) == 3


def test_errors_go_back_to_the_model():
    client = FakeClient(calls(("calculate", '{"expression": "1/0"}'), ("nope", "{}")), text("sorry"))
    assert run_agent("q", client=client) == "sorry"
    results = [m["content"] for m in client.requests[1]["messages"] if m["role"] == "tool"]
    assert "ZeroDivisionError" in results[0] and results[1] == "Error: unknown tool 'nope'"


def test_stops_after_eight_iterations_by_default():
    client = FakeClient(repeat=calls(MATH))
    assert run_agent("q", client=client) == STOP_MESSAGE
    assert len(client.requests) == 8


def test_twin_cannot_use_lab_tools():
    client = FakeClient(calls(MATH), text("ok"))
    run_agent("q", client=client, tools=TWIN_TOOLS)
    assert client.requests[1]["messages"][-1]["content"] == "Error: unknown tool 'calculate'"


def test_each_step_is_logged(caplog):
    with caplog.at_level(logging.INFO, logger="agent"):
        run_agent("q", client=FakeClient(calls(MATH), text("ok")))
    assert 'tool=calculate | arguments={"expression": "6 * 7"} | result=42' in caplog.text
