"""Stands in for the Anthropic API: scripted replies, no network, no key, no cost."""
import copy
import json

MODEL = "claude-haiku-5-5"


class Script:
    """Stands in for the API: returns the scripted replies and keeps the requests."""

    def __init__(self, *replies):
        self.replies, self.requests = list(replies), []

    def __call__(self, request):
        self.requests.append(copy.deepcopy(request))
        return self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]


def reply(*content, stop):
    return {"content": list(content), "stop_reason": stop, "usage": {"input_tokens": 1000, "output_tokens": 200}}


def call(name, **arguments):
    return reply({"type": "thinking", "thinking": "", "signature": "s"},
                 {"type": "tool_use", "id": "t1", "name": name, "input": arguments}, stop="tool_use")


def guess(*code):
    return call("make_guess", code=list(code))


def verdict(fits, problem=""):
    return reply({"type": "text", "text": json.dumps({"problem": problem, "fits": fits})}, stop="end_turn")
