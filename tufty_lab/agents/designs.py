# The AI designs: different ways of finding the code with a language model.
# No badge imports and no network here, so the same file runs on the badge and on a laptop.
#
# A design is a generator that plays one game:
#     reply = yield (role, request)
# It yields a request for the Anthropic Messages API and is resumed with the reply (a dict).
# Whoever runs it does the network call, so the badge can keep drawing while it waits.
# The runner adds the model name and applies the limits. Designs only see `seat`, never the secret.

import json

from .seat import FITS, check, history_text
from .tools import PLAN_SIZE, VERDICT, check_guess, make_guess, plan_guesses

MAX_TOKENS = 16000


def request(spec, messages, effort, tools=None, output=None):
    body = {"max_tokens": MAX_TOKENS, "system": spec.rules, "messages": list(messages),
            "output_config": {"effort": effort}}
    if tools:
        body["tools"] = tools
        body["tool_choice"] = {"type": "auto", "disable_parallel_tool_use": True}
    if output:
        body["output_config"]["format"] = output
    return body


def tool_turn(seat, messages, effort, tools):
    """Ask until the model calls a tool. Adds the reply to `messages` unchanged."""
    while True:
        reply = yield "player", request(seat.spec, messages, effort, tools)
        if reply["content"]:
            messages.append({"role": "assistant", "content": reply["content"]})
        for block in reply["content"]:
            if block["type"] == "tool_use":
                return block
        seat.nudges += 1
        messages.append({"role": "user", "content": "Continue by calling {}.".format(tools[0]["name"])})


def tool_result(messages, block, ok, text):
    result = {"type": "tool_result", "tool_use_id": block["id"], "content": text}
    if not ok:
        result["is_error"] = True
    messages.append({"role": "user", "content": [result]})


def single(seat, effort, with_check=False, challenger=None):
    """A: one agent, one guess at a time. The other step-by-step designs add to this loop."""
    spec = seat.spec
    tools = [make_guess(spec)] + ([check_guess(spec)] if with_check else [])
    messages = [{"role": "user", "content": spec.start + " Play one guess at a time with make_guess."}]
    challenged = False
    while not seat.over:
        block = yield from tool_turn(seat, messages, effort, tools)
        value = block["input"].get(spec.field)
        if block["name"] == "check_guess":
            ok, text = check(spec, seat.history, value)
        else:
            objection = None
            if challenger and seat.history and not challenged and spec.parse(value) is not None:
                objection = yield from challenger(spec, seat.history, spec.parse(value), effort)
            if objection is not None:
                challenged = True           # at most one revision per guess
                seat.objections += 1
                ok, text = True, ("Not played yet. A reviewer objects: {} The reviewer can be wrong. "
                                  "Send your final guess.".format(objection))
            else:
                ok, text = seat.guess(value)
                if ok:
                    challenged = False
        tool_result(messages, block, ok, text)


def review(spec, history, guess, effort):
    """The challenger. It starts fresh each time and never sees the player's reasoning."""
    reply = yield "challenger", request(spec, [{"role": "user", "content": (
        "Another player is about to make a guess. Check it against each clue.\n\n"
        "{}\n\nProposed guess: {}").format(history_text(spec, history), spec.show(guess))}],
        effort, output=VERDICT)
    texts = [b["text"] for b in reply["content"] if b["type"] == "text"]
    verdict = json.loads(texts[-1])
    return None if verdict["fits"] else verdict["problem"]


def gate(spec, history, guess, effort):
    """The challenger's job done by code: same moment, same message, same single revision, no model."""
    _, text = check(spec, history, guess)
    return None if text == FITS else text
    yield                       # never reached; makes this a generator, like review()


def plan_then_run(seat, effort):
    """B: plan guesses before any clue, play them all, then one final guess."""
    spec = seat.spec
    tools = [plan_guesses(spec), make_guess(spec)]
    messages = [{"role": "user", "content": (
        "For this game you plan ahead. Choose {} guesses now, before seeing any clue, so that their clues "
        "together tell you as much as possible. They don't have to fit each other. Submit them with plan_guesses. "
        "Afterwards you see all the clues and make one final guess.").format(PLAN_SIZE)}]
    while True:
        block = yield from tool_turn(seat, messages, effort, tools)
        plan = block["input"].get("guesses")
        if (block["name"] == "plan_guesses" and isinstance(plan, list) and len(plan) == PLAN_SIZE
                and all(spec.parse(value) is not None for value in plan)):
            break
        seat.invalid += 1
        tool_result(messages, block, False, "Nothing played: call plan_guesses with exactly {} valid guesses.".format(PLAN_SIZE))
    for value in plan:
        seat.guess(value, informed=False)
        if seat.over:
            return
    tool_result(messages, block, True, history_text(spec, seat.history) +
                "\n\nNow make your one final guess with make_guess.")
    while True:
        block = yield from tool_turn(seat, messages, effort, tools)
        if block["name"] == "make_guess":
            ok, text = seat.guess(block["input"].get(spec.field))
            if ok:
                return
        else:
            seat.invalid += 1
            text = "The plan is finished. Use make_guess."
        tool_result(messages, block, False, text)


# name: (design, takes the higher thinking effort)
DESIGNS = {
    "A": (single, False),
    "A+": (single, True),
    "B": (plan_then_run, False),
    "D": (lambda seat, effort: single(seat, effort, challenger=review), False),
    "A-check": (lambda seat, effort: single(seat, effort, with_check=True), False),
    "A-gate": (lambda seat, effort: single(seat, effort, challenger=gate), False),
    "D-check": (lambda seat, effort: single(seat, effort, with_check=True, challenger=review), False),
}
