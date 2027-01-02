"""The run loop, the game log and the API connection, without calling the API."""
from types import SimpleNamespace

import pytest

from scripted_model import MODEL, guess
from tufty_lab.evaluation.budget import Budget
from tufty_lab.evaluation.experiment import plan, run
from tufty_lab.evaluation.match import ModelUnavailable, key
from tufty_lab.infrastructure import game_log
from tufty_lab.infrastructure.games import load_games

CODES = load_games()["codes"]


def todo(done=(), designs=("A", "A+"), count=3):
    return plan(CODES, designs, count, MODEL, "low", "high", done)


def wrong_guess(request):
    return guess(6, 6, 6, 6)


def test_plan_goes_secret_by_secret_and_sets_the_effort():
    games = todo()
    assert [(g[0], g[3]) for g in games[:3]] == [("Z", None), ("A", "low"), ("A+", "high")]
    assert len({g[1] for g in games[:3]}) == 1 and len(games) == 9


def test_logged_games_are_skipped(tmp_path):
    path = tmp_path / "log.jsonl"
    assert run(todo(count=2), CODES, wrong_guess, Budget(1), lambda rec: game_log.append(path, rec), tell=str) == 0
    done = {key(rec) for rec in game_log.read(path)}
    assert len(done) == 6 and todo(done, count=2) == [] and len(todo(done)) == 3


def test_budget_and_outages_leave_games_unfinished():
    saved = []
    assert run(todo(), CODES, wrong_guess, Budget(0), saved.append, tell=str) == 6
    assert [r["design"] for r in saved] == ["Z"] * 3

    def down(request):
        raise ModelUnavailable("overloaded")
    told = []
    assert run(todo(), CODES, down, Budget(1), [].append, tell=told.append) == 6
    assert sum("not logged, overloaded" in line for line in told) == 6


def test_any_other_error_stops_the_run():
    asked = []

    def broken(request):
        asked.append(1)
        raise ValueError("bad key")
    with pytest.raises(ValueError):
        run(todo(count=50), CODES, broken, Budget(1), [].append, workers=1, tell=str)
    assert len(asked) < 100


@pytest.mark.parametrize("error, stops_the_run", [
    ("AuthenticationError", True), ("BadRequestError", True), ("InternalServerError", False), ("APIConnectionError", False)])
def test_api_errors_are_sorted_into_fatal_and_try_later(monkeypatch, error, stops_the_run):
    anthropic = pytest.importorskip("anthropic")        # the other tests run without it
    from tufty_lab.infrastructure import claude
    kind = getattr(anthropic, error)

    def create(**request):
        raise kind.__new__(kind)
    monkeypatch.setattr(anthropic, "Anthropic", lambda: SimpleNamespace(messages=SimpleNamespace(create=create)))
    with pytest.raises(kind if stops_the_run else ModelUnavailable):
        claude.connect()({})
