"""The word game, and the AI designs playing it with scripted replies. No network, no cost."""
import json

import pytest

from scripted_model import MODEL, Script, call, reply, verdict
from tufty_lab.domain.wordgame import WordGame, clue
from tufty_lab.evaluation import comparison, details
from tufty_lab.evaluation.budget import Budget
from tufty_lab.evaluation.experiment import hidden
from tufty_lab.evaluation.match import key, play_game, play_rules
from tufty_lab.evaluation.scoring import checks, score
from tufty_lab.infrastructure.games import WORDS, load_games

GAMES = load_games()
CODES, WORD_GAME = GAMES["codes"], GAMES["words"]
ANSWERS = WORD_GAME.secrets()
ALLOWED = set((WORDS / "allowed.txt").read_text().split())
SECRET = "crane"


def word(text):
    return call("make_guess", word=text)


def play(design, script, secret=SECRET):
    return play_game(design, secret, script, MODEL, "low", Budget(1), WORD_GAME)


def last_message(script):
    return json.dumps(script.requests[-1]["messages"][-1])


@pytest.mark.parametrize("secret, guess, marks", [
    ("crane", "crane", "22222"),
    ("crane", "moist", "00000"),
    ("crane", "nacre", "11112"),
    ("abbey", "babes", "11220"),   # both b's are in the word
    ("crane", "eerie", "00102"),   # one e in the word: the one in place counts, the others don't
    ("robot", "floor", "00121"),   # hand-checked repeated o
    ("those", "geese", "00022"),
])
def test_clue(secret, guess, marks):
    assert "".join(map(str, clue(secret, guess))) == marks


def test_word_lists():
    assert set(ANSWERS) <= ALLOWED and len(ANSWERS) == len(set(ANSWERS)) > 2000
    assert all(len(w) == 5 and w.isalpha() and w.islower() for w in ALLOWED)


def test_six_guesses_and_fits():
    game = WordGame(SECRET, ANSWERS, ALLOWED)
    for _ in range(6):
        game.guess("moist")
    assert game.status == "lost" and game.fits == [True] + [False] * 5
    assert SECRET in game.possible


def test_single_plays_words():
    script = Script(word("Slate"), word("zzzzz"), word("crane"))
    rec = play("A", script)
    assert rec["won"] and rec["guesses"] == ["slate", "crane"] and rec["invalid"] == 1 and rec["game"] == "words"
    sent = json.dumps(script.requests[1]["messages"])
    assert "S absent, L absent, A right place, T absent, E right place. 5 guesses left." in sent
    assert "in the word list" in last_message(script)
    assert "crane" not in json.dumps(script.requests).lower()
    assert details.replay_matches(rec, GAMES)


def test_challenger_and_gate():
    rec = play("D", Script(word("slate"), word("moist"), verdict(False, "S is absent."), word("zzzzz"), word("crane")))
    assert rec["won"] and rec["objections"] == 1 and rec["invalid"] == 1
    assert list(details.reviews(rec, GAMES)) == [(True, False, False, True)]
    script = Script(word("slate"), word("moist"), word("crane"))
    rec = play("A-gate", script)
    assert rec["won"] and rec["objections"] == 1 and "Does not fit: guess 1 would have scored" in last_message(script)


def test_plan_and_checking_tool():
    rec = play("B", Script(call("plan_guesses", guesses=["slate", "moist", "pound", "chirp", "badge"]), word("crane")))
    assert rec["won"] and len(rec["guesses"]) == 6 and len(rec["calls"]) == 2
    rec = play("A-check", Script(word("slate"), call("check_guess", word="moist"), word("crane")))
    assert rec["won"] and checks(rec) == 1


def test_both_games_can_be_compared():
    assert key(play_rules(SECRET, WORD_GAME)) != key(play_rules((1, 2, 3, 4), CODES))
    lost = play("A", Script(word("moist")))
    assert score(lost) == 7
    codes, words = [], []
    for secret in hidden(20, CODES):
        for design in comparison.DESIGNS[:2]:
            codes.append(play_rules(secret, CODES) if design == "Z" else
                         play_game("A", secret, Script(call("make_guess", code=list(secret))), MODEL, "low", Budget(1), CODES))
    for secret in hidden(20, WORD_GAME):
        words += [play_rules(secret, WORD_GAME), play("A", Script(word(secret)), secret)]
    text = comparison.table(codes, words)
    assert "| A | 100% | 100% | 0% | 0% | - | - | 1.0x | 1.0x |" in text and text.count("\n") == 3
