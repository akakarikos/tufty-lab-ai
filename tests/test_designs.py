"""The AI designs, played with scripted model replies. No network, no key, no cost."""
import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "eval"))
import details
import report
from harness import MAX_CALLS, Budget, BudgetReached, hidden_codes, play_game, play_rules

MODEL = "claude-haiku-5-5"
SECRET = (1, 2, 3, 4)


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


def play(design, script, budget=1.0):
    return play_game(design, SECRET, script, MODEL, "low", Budget(budget))


def last_message(script):
    return json.dumps(script.requests[-1]["messages"][-1])


def test_single_wins_and_logs_cost():
    script = Script(guess(1, 1, 2, 2), guess(1, 2, 3, 4))
    rec = play("A", script)
    assert rec["won"] and rec["end"] == "finished" and len(rec["calls"]) == 2
    assert rec["clues"] == [[1, 1], [4, 0]] and rec["fits"] == [True, True]
    assert rec["tokens_in"] == 2000 and rec["usd"] == pytest.approx(2 * (1000 * 0.10 + 200 * 0.50) / 1e6)
    assert "1 right place, 1 wrong place" in last_message(script)
    json.dumps(rec)


def test_conversation_only_ever_grows():
    # Thinking blocks are only valid if earlier messages are sent back unchanged.
    script = Script(guess(6, 6, 6, 6), guess(5, 5, 5, 5), guess(1, 2, 3, 4))
    play("A", script)
    for earlier, later in zip(script.requests, script.requests[1:]):
        assert later["messages"][:len(earlier["messages"])] == earlier["messages"]
    assert script.requests[1]["messages"][1]["content"][0]["type"] == "thinking"


@pytest.mark.parametrize("design", ["A", "A+", "B", "D", "A-check", "D-check", "A-gate"])
def test_the_secret_is_never_sent(design):
    plan = call("plan_guesses", guesses=[[6, 6, 6, 6]] * 5)
    script = Script(plan, guess(6, 6, 6, 5)) if design == "B" else Script(guess(6, 6, 6, 6), reply(stop="refusal"))
    play(design, script)
    sent = json.dumps(script.requests)
    assert "1 2 3 4" not in sent and "1, 2, 3, 4]," not in sent.replace("1, 2, 3, 4, 5, 6", "")


def test_eight_wrong_guesses_is_a_loss():
    rec = play("A", Script(guess(6, 6, 6, 6)))
    assert not rec["won"] and len(rec["guesses"]) == 8 and rec["fits"].count(False) == 7


def test_invalid_guess_and_missing_tool_call_are_counted_but_not_played():
    script = Script(guess(1, 2, 3), reply({"type": "text", "text": "Hmm"}, stop="end_turn"), guess(1, 2, 3, 4))
    rec = play("A", script)
    assert rec["won"] and len(rec["guesses"]) == 1 and rec["invalid"] == 1 and rec["nudges"] == 1
    assert "is_error" in json.dumps(script.requests[1]["messages"])


def test_a_model_that_never_plays_hits_the_call_limit():
    rec = play("A", Script(reply({"type": "text", "text": "Hmm"}, stop="end_turn")))
    assert rec["end"] == "call limit" and len(rec["calls"]) == MAX_CALLS and not rec["won"]


@pytest.mark.parametrize("stop", ["refusal", "max_tokens"])
def test_partial_replies_are_never_acted_on(stop):
    bad = guess(1, 2, 3, 4)
    bad["stop_reason"] = stop
    rec = play("A", Script(bad))
    assert rec["end"] == stop and rec["guesses"] == [] and not rec["won"]


def test_schema_failure_is_retried_once():
    bad = reply(stop="schema_enforcement_failed")
    assert play("A", Script(bad, guess(1, 2, 3, 4)))["won"]
    assert play("A", Script(bad))["end"] == "schema_enforcement_failed"


def test_budget_stops_the_game():
    with pytest.raises(BudgetReached):
        play("A", Script(guess(6, 6, 6, 6)), budget=0.0003)


def test_plan_then_run():
    plan = call("plan_guesses", guesses=[[1, 1, 2, 2], [3, 3, 4, 4], [5, 5, 6, 6], [1, 3, 5, 1], [2, 4, 6, 2]])
    script = Script(plan, guess(1, 2, 3, 4))
    rec = play("B", script)
    assert rec["won"] and len(rec["guesses"]) == 6 and len(rec["calls"]) == 2
    assert rec["informed"] == [False] * 5 + [True]
    assert "Guess 5: 2 4 6 2" in last_message(script)


def test_plan_gets_one_final_guess_and_stops_early_on_a_hit():
    wrong = [[6, 6, 6, 6]] * 5
    assert not play("B", Script(call("plan_guesses", guesses=wrong), guess(5, 5, 5, 5)))["won"]
    rec = play("B", Script(call("plan_guesses", guesses=[[1, 2, 3, 4]] * 5)))
    assert rec["won"] and len(rec["guesses"]) == 1


def test_bad_plan_is_refused():
    script = Script(call("plan_guesses", guesses=[[1, 2, 3, 4]]), call("plan_guesses", guesses=[[1, 2, 3, 4]] * 5))
    rec = play("B", script)
    assert rec["invalid"] == 1 and rec["won"]


def test_challenger_objection_leads_to_one_revision():
    script = Script(guess(1, 1, 2, 2),                               # no clues yet, so no review
                    guess(6, 6, 6, 6), verdict(False, "Guess 1 needs a 1 or 2."),
                    guess(1, 2, 3, 4))                               # final, not reviewed again
    rec = play("D", script)
    assert [c["role"] for c in rec["calls"]] == ["player", "player", "challenger", "player"]
    assert rec["won"] and len(rec["guesses"]) == 2 and rec["objections"] == 1
    assert "Guess 1 needs a 1 or 2." in last_message(script)
    review = script.requests[2]
    assert "tools" not in review and "Proposed guess: 6 6 6 6" in json.dumps(review["messages"])


def test_every_later_guess_is_reviewed():
    rec = play("D", Script(guess(1, 1, 2, 2), guess(1, 2, 1, 5), verdict(True), guess(1, 2, 3, 4), verdict(True)))
    assert rec["won"] and [c["role"] for c in rec["calls"]].count("challenger") == 2


def test_gate_objects_like_the_challenger_but_without_a_model_call():
    script = Script(guess(1, 1, 2, 2), guess(6, 6, 6, 6), guess(1, 2, 3, 4))
    rec = play("A-gate", script)
    assert rec["won"] and len(rec["guesses"]) == 2 and rec["objections"] == 1
    assert [c["role"] for c in rec["calls"]] == ["player"] * 3
    assert "Not played yet. A reviewer objects: Does not fit: guess 1 would have scored" in last_message(script)
    assert play("A-gate", Script(guess(1, 1, 2, 2), guess(1, 2, 3, 4)))["objections"] == 0


def test_checking_tool_is_free_and_names_the_problem():
    script = Script(guess(1, 1, 2, 2), call("check_guess", code=[6, 6, 6, 6]), guess(1, 2, 3, 4))
    rec = play("A-check", script)
    assert rec["won"] and len(rec["guesses"]) == 2 and report.checks(rec) == 1
    assert "guess 1 would have scored 0 right place, 0 wrong place, but scored 1 right place, 1 wrong place" in last_message(script)
    plain = Script(guess(1, 2, 3, 4))
    play("A", plain)
    assert [t["name"] for t in plain.requests[0]["tools"]] == ["make_guess"]


def test_hidden_codes_are_stable_and_distinct():
    assert hidden_codes(5) == hidden_codes(50)[:5] and len(set(hidden_codes(50))) == 50


def test_report_pairs_games_and_skips_planned_guesses():
    records = [play_rules(s) for s in hidden_codes(20)]
    for secret in hidden_codes(20):
        records.append(play_game("A", secret, Script(guess(*secret)), MODEL, "low", Budget(1)))
        records.append(play_game("D", secret, Script(guess(6, 5, 6, 5), guess(*secret), verdict(True)), MODEL, "low", Budget(1)))
    text = report.report(records)
    assert "| D | low | 20 | 100% | 2.00 | +1.00 (+1.00 to +1.00), 20 pairs |" in text
    few = [r for r in records if tuple(r["secret"]) in hidden_codes(5)]
    assert "| D | low | 5 | 100% | 2.00 | +1.00, too few games |" in report.report(few)
    assert "| A | low | 20 | 100% | 1.00 | -1.00 (-1.00 to -1.00), 20 pairs |" in report.report(records, against="D")
    planned = play("B", Script(call("plan_guesses", guesses=[[6, 6, 6, 6]] * 5), guess(6, 6, 6, 5)))
    assert report.ignored_clues([planned]) == 1.0      # only the final guess counts


def test_details_judges_the_challenger_and_the_revision():
    rec = play("D", Script(guess(1, 1, 2, 2),
                           guess(6, 6, 6, 6), verdict(False, "x"), guess(6, 6, 6, 6),   # right, not listened to
                           guess(1, 2, 3, 4), verdict(True)))
    assert details.replay_matches(rec)
    assert list(details.reviews(rec)) == [(True, False, True, False), (False, True, True, True)]
    gated = play("A-gate", Script(guess(1, 1, 2, 2), guess(6, 6, 6, 6), guess(1, 2, 3, 4)))
    assert list(details.reviews(gated)) == [(True, False, False, True)]


def test_published_log_matches_the_rules():
    log = ROOT / "results" / "runs.jsonl"
    assert all(details.replay_matches(json.loads(line)) for line in log.open())
