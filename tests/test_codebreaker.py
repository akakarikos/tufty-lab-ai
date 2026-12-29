import random
import sys
from pathlib import Path

import pytest

APP = Path(__file__).parent.parent / "badge" / "apps" / "codebreaker"
sys.path.insert(0, str(APP))
from fake_badge import run_app
from game import LOST, MAX_GUESSES, PLAYING, WON, Game, all_codes, clue
from players import rules_player


@pytest.mark.parametrize("secret, guess, expected", [
    ((1, 2, 3, 4), (1, 2, 3, 4), (4, 0)),
    ((1, 2, 3, 4), (4, 3, 2, 1), (0, 4)),
    ((1, 2, 3, 4), (5, 5, 6, 6), (0, 0)),
    ((1, 1, 2, 2), (1, 2, 1, 1), (1, 2)),   # repeated colours count once each
    ((1, 2, 3, 4), (1, 1, 1, 1), (1, 0)),
])
def test_clue(secret, guess, expected):
    assert clue(secret, guess) == expected


def test_there_are_1296_codes():
    assert len(set(all_codes())) == 1296


def test_win_and_codes_left():
    game = Game((1, 2, 3, 4))
    assert game.guess((1, 1, 2, 2)) == (1, 1)
    assert game.left == [208]
    game.guess([1, 2, 3, 4])
    assert game.status == WON and game.left[-1] == 1
    with pytest.raises(ValueError):
        game.guess((1, 2, 3, 4))


def test_loss_and_guesses_that_ignore_clues():
    game = Game((1, 2, 3, 4))
    for _ in range(MAX_GUESSES):
        assert game.status == PLAYING
        game.guess((6, 6, 6, 6))
    assert game.status == LOST
    assert game.broke_clues == MAX_GUESSES - 1   # only the first was sensible


@pytest.mark.parametrize("bad", [(1, 2, 3), (0, 1, 2, 3), (1, 2, 3, 7), "1234", None, (1, 2, 3, "4"), (True, 1, 1, 1)])
def test_bad_guess_is_refused_and_costs_nothing(bad):
    game = Game((1, 2, 3, 4))
    with pytest.raises(ValueError):
        game.guess(bad)
    assert game.history == []


def test_rules_player_always_follows_the_clues():
    random.seed(1)
    for _ in range(30):
        game = Game()
        while game.status == PLAYING:
            game.guess(rules_player(game.history))
        assert game.broke_clues == 0


# The whole app, played with scripted buttons on a fake badge.

def assert_on_screen(screen):
    assert (screen.width, screen.height) == (320, 240)
    for text, x, y in screen.texts:
        width, height = screen.measure_text(text)
        assert 0 <= x and x + width <= 320 and 0 <= y and y + height <= 240, text
    for circle, _ in screen.circles:
        assert circle.r <= circle.x <= 320 - circle.r and circle.r <= circle.y <= 240 - circle.r


def words(screen):
    return " | ".join(text for text, _, _ in screen.texts)


def test_app_you_play_lose_and_return_to_menu(monkeypatch):
    monkeypatch.setattr(random, "randint", lambda low, high: 6)   # secret 6666

    def script(screen):
        yield None
        assert "you play" in words(screen)
        yield "BUTTON_A"
        for _ in range(MAX_GUESSES):
            assert "left" not in words(screen)     # no hints while playing
            yield "BUTTON_B"
            assert_on_screen(screen)
        assert "Not solved" in words(screen)
        yield "BUTTON_B"
        assert "you play" in words(screen)

    run_app(APP, script)


def test_app_enter_a_guess_with_the_buttons(monkeypatch):
    monkeypatch.setattr(random, "randint", lambda low, high: 1)   # secret 1111

    def script(screen):
        yield "BUTTON_A"
        yield "BUTTON_UP"                          # 2 1 1 1
        yield "BUTTON_A"                           # wraps to the last slot
        yield "BUTTON_DOWN"                        # 2 1 1 6
        yield "BUTTON_B"
        assert "Solved" not in words(screen)
        yield "BUTTON_UP"                          # the draft is kept: 2 1 1 1
        yield "BUTTON_C"
        yield "BUTTON_DOWN"                        # 1 1 1 1
        yield "BUTTON_B"
        assert "Solved in 2" in words(screen)
        assert_on_screen(screen)

    run_app(APP, script)


def test_app_watch_the_rules_play():
    random.seed(1)

    def script(screen):
        yield "BUTTON_C"
        for _ in range(1000):
            yield None
            if "Solved" in words(screen):
                assert_on_screen(screen)
                return
        pytest.fail("the rules player never finished")

    run_app(APP, script)
