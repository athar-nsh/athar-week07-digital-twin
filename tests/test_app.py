import app
import config


def test_prompt_holds_the_bio_the_role_and_the_language():
    prompt = config.twin_system_prompt("Hello")
    assert "digital twin" in prompt and "neutrosophic computing" in prompt and "whole reply in English" in prompt
    assert "whole reply in Arabic" in config.twin_system_prompt("ما هي مواد CS؟")


def test_history_is_reduced_to_role_and_text():
    history = [
        {"role": "user", "content": [{"type": "text", "text": "Hi"}], "metadata": None},
        {"role": "assistant", "content": "Hello", "options": None},
    ]
    assert app.clean_history(history) == [
        {"role": "user", "content": "Hi"},
        {"role": "assistant", "content": "Hello"},
    ]
    assert len(app.clean_history(history * 50)) == config.MAX_HISTORY_MESSAGES


def test_long_message_is_refused_before_calling_the_model(monkeypatch):
    monkeypatch.setattr(app, "run_agent", lambda *a, **k: 1 / 0)
    assert "2000" in app.chat("x" * 2001, [])


def test_visitor_does_not_see_internal_errors(monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("secret detail")

    monkeypatch.setattr(app, "run_agent", fail)
    assert "secret" not in app.chat("Hi", [])


def test_page_says_it_is_an_ai():
    html = app.identity_html()
    assert "AI assistant" in html and "not a real person" in html


def test_daily_limit(monkeypatch):
    monkeypatch.setattr(config, "MAX_MESSAGES_PER_DAY", 2)
    monkeypatch.setitem(app._usage, "day", None)
    monkeypatch.setattr(app, "run_agent", lambda *a, **k: "ok")
    assert [app.chat("Hi", []) for _ in range(2)] == ["ok", "ok"]
    assert "daily message limit" in app.chat("Hi", [])
