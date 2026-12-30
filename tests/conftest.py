import pytest

import config


@pytest.fixture(autouse=True)
def no_real_notifications(monkeypatch):
    for name in ("PUSHOVER_USER", "PUSHOVER_TOKEN", "NTFY_TOPIC"):
        monkeypatch.setattr(config, name, "")
