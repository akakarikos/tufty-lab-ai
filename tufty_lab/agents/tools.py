"""The tools and output format offered to the model."""

PLAN_SIZE = 5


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
