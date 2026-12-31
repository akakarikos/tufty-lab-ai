# The AI designs: different ways of finding the code with a language model.
# No badge imports and no network here, so the same file runs on the badge and on a laptop.
#
# A design is a generator that plays one game:
#     reply = yield (role, request)
# It yields a request for the Anthropic Messages API and is resumed with the reply (a dict).
# Whoever runs it does the network call, so the badge can keep drawing while it waits.
# The runner adds the model name and applies the limits. Designs only see `seat`, never the secret.

import json
from game import SLOTS, COLOURS, MAX_GUESSES, Game, clue, is_valid

MAX_TOKENS = 16000
PLAN_SIZE = 5
FITS = "Fits all clues."

FIT_RULE = ("Every guess must fit all the clues so far. A guess fits when, if it were the hidden {}, every earlier "
            "guess would have received exactly the clue it received.")


class CodeBreaker:
    """Everything the designs need to know about one game. Another game is another class like this."""
    name = "codes"
    field = "code"               # what a guess is called in the tools
    max_guesses = MAX_GUESSES
    new_game = Game
    clue = staticmethod(clue)

    rules = """You are playing a code-breaking game. The hidden code is {slots} numbers, each from 1 to {colours}. Numbers can repeat. You have {guesses} guesses.

After each guess you get a clue:
- "right place" counts positions where your guess has the correct number.
- "wrong place" counts further numbers that are in the code but in another position. Each number in the code is counted at most once.

{fit}

Solve the code in as few guesses as possible.""".format(
        slots=SLOTS, colours=COLOURS, guesses=MAX_GUESSES, fit=FIT_RULE.format("code"))
    schema = {"type": "array", "items": {"type": "integer", "enum": list(range(1, COLOURS + 1))},
              "description": "Exactly {} numbers from 1 to {}, in order.".format(SLOTS, COLOURS)}
    start = "Find the code."
    found = "Correct, you found the code."
    valid_guess = "a guess is exactly {} numbers from 1 to {}.".format(SLOTS, COLOURS)

    @staticmethod
    def parse(value):
        """The model's guess in the game's own form, or None if it isn't valid."""
        return tuple(value) if is_valid(value) else None

    @staticmethod
    def show(guess):
        return " ".join(str(n) for n in guess)

    @staticmethod
    def show_clue(guess, result):
        return "{} right place, {} wrong place".format(result[0], result[1])


def tool(name, description, properties):
    return {"name": name, "description": description, "strict": True,
            "input_schema": {"type": "object", "properties": properties,
                             "required": list(properties), "additionalProperties": False}}


def make_guess(spec):
    return tool("make_guess", "Play a guess. Uses one of your guesses and returns its clue.", {spec.field: spec.schema})


def check_guess(spec):
    return tool("check_guess", "Check whether a guess fits all the clues so far, without playing it. "
                "Free: it does not use a guess. Names the clues that don't fit.", {spec.field: spec.schema})


def plan_guesses(spec):
    return tool("plan_guesses", "Submit all {} planned guesses at once. They are played in order.".format(PLAN_SIZE),
                {"guesses": {"type": "array", "items": spec.schema,
                             "description": "Exactly {} guesses.".format(PLAN_SIZE)}})


VERDICT = {"type": "json_schema", "schema": {
    "type": "object", "additionalProperties": False, "required": ["problem", "fits"],
    "properties": {
        "problem": {"type": "string", "description": "The clue that doesn't fit and why, in one sentence. Empty if all fit."},
        "fits": {"type": "boolean", "description": "True if the proposed guess fits every clue."}}}}


class Seat:
    """What a design may use: the clues so far and the right to guess."""

    def __init__(self, game, spec=CodeBreaker):
        self._game = game
        self.spec = spec
        self.informed = []          # for each guess: could the player see the earlier clues?
        self.invalid = 0
        self.nudges = 0             # replies without the expected tool call
        self.objections = 0         # challenger said no

    @property
    def history(self):
        return list(self._game.history)

    @property
    def over(self):
        return self._game.status != "playing"

    def guess(self, value, informed=True):
        """Play a guess. Returns (ok, text for the model)."""
        guess = self.spec.parse(value)
        if guess is None:
            self.invalid += 1
            return False, "Not played: " + self.spec.valid_guess
        result = self._game.guess(guess)
        self.informed.append(informed)
        if self._game.status == "won":
            return True, self.spec.found
        return True, "{}. {} guesses left.".format(
            self.spec.show_clue(guess, result), self.spec.max_guesses - len(self._game.history))


def history_text(spec, history):
    return "\n".join("Guess {}: {} -> {}".format(i + 1, spec.show(g), spec.show_clue(g, r))
                     for i, (g, r) in enumerate(history))


def check(spec, history, value):
    """The checking tool of game version 2. Returns (ok, text)."""
    guess = spec.parse(value)
    if guess is None:
        return False, "Not checked: " + spec.valid_guess
    problems = ["guess {} would have scored {}, but scored {}".format(
                    i + 1, spec.show_clue(g, spec.clue(guess, g)), spec.show_clue(g, r))
                for i, (g, r) in enumerate(history) if spec.clue(guess, g) != r]
    return True, "Does not fit: " + "; ".join(problems) + "." if problems else FITS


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
