"""Plays one game with one design, applies the shared limits and returns a log record.

The limits live here, outside the designs, so every design runs under the same ones.
"""
import json
import random
import time

from ..agents.designs import DESIGNS
from ..agents.seat import Seat
from .budget import cost

MAX_CALLS = 40               # model calls per game; hitting it is a loss
LOG_VERSION = 1              # raise this when prompts, limits or the log change: old games are not reused


class ModelUnavailable(Exception):
    """`ask` raises this when a call failed but may work later. The game is not logged."""


def play_game(design, secret, ask, model, effort, budget, spec):
    """Play one game. `ask(request)` returns the API reply as a dict.

    Problems caused by the model count as a loss, with the reason in `end`. Network and API
    errors are raised instead, so the game can be run again.
    """
    game = spec.new_game(secret)
    seat = Seat(game, spec)
    calls = []
    end = "finished"
    started = time.time()
    player = DESIGNS[design][0](seat, effort)
    reply = None
    while True:
        try:
            role, body = player.send(reply)
        except StopIteration:
            break
        if len(calls) >= MAX_CALLS:
            end = "call limit"
            break
        for attempt in range(2):
            budget.check()
            asked = time.time()
            reply = ask(dict(body, model=model))
            usd = cost(model, reply["usage"])
            budget.add(usd)
            calls.append({
                "role": role, "stop": reply["stop_reason"], "ms": round((time.time() - asked) * 1000),
                "in": reply["usage"]["input_tokens"], "out": reply["usage"]["output_tokens"], "usd": usd,
                "said": [b.get("text") or {"tool": b.get("name"), "input": b.get("input")}
                         for b in reply["content"] if b["type"] in ("text", "tool_use")]})
            if reply["stop_reason"] != "schema_enforcement_failed":
                break                    # that one is worth a single retry
        if reply["stop_reason"] not in ("tool_use", "end_turn"):
            end = reply["stop_reason"]   # refusal, max_tokens, ...: never act on a partial reply
            break
    return record(design, spec, game, end, calls, time.time() - started, model, effort,
                  informed=seat.informed, invalid=seat.invalid, nudges=seat.nudges, objections=seat.objections)


def play_rules(secret, spec):
    """Z: the no-AI player. Guesses any possible secret that fits every clue."""
    game = spec.new_game(secret)
    rng = random.Random(str(secret))
    started = time.time()
    while game.status == "playing":
        game.guess(rng.choice(game.possible))
    return record("Z", spec, game, "finished", [], time.time() - started, None, None,
                  informed=[True] * len(game.history), invalid=0, nudges=0, objections=0)


def plain(guess):
    return list(guess) if isinstance(guess, tuple) else guess


def record(design, spec, game, end, calls, seconds, model, effort, **counts):
    return dict(
        log=LOG_VERSION, at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        game=spec.name, design=design, model=model, effort=effort, secret=plain(game.secret),
        won=game.status == "won", end=end,
        guesses=[plain(g) for g, _ in game.history], clues=[list(r) for _, r in game.history],
        left=game.left, fits=game.fits, **counts,
        tokens_in=sum(c["in"] for c in calls), tokens_out=sum(c["out"] for c in calls),
        usd=sum(c["usd"] for c in calls), seconds=round(seconds, 3), calls=calls)


def key(rec):
    """Games with the same key are the same experiment."""
    return json.dumps([rec["log"], rec.get("game", "codes"), rec["design"], rec["model"], rec["effort"], rec["secret"]])
