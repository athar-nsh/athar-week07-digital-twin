"""A fake model client: replies are prepared in advance and every request is kept."""

import copy
from types import SimpleNamespace as NS


def text(content):
    return NS(content=content, tool_calls=None)


def calls(*requests):
    return NS(
        content=None,
        tool_calls=[NS(id=f"call_{i}", function=NS(name=n, arguments=a)) for i, (n, a) in enumerate(requests)],
    )


class FakeClient:
    def __init__(self, *replies, repeat=None):
        self.replies, self.repeat, self.requests = list(replies), repeat, []
        self.chat = NS(completions=NS(create=self._create))

    def _create(self, **kwargs):
        self.requests.append(copy.deepcopy(kwargs))
        reply = self.replies.pop(0) if self.replies else self.repeat
        return NS(choices=[NS(message=reply)])
