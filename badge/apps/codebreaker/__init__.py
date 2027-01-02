# Code breaker for the Tufty 2350 (BadgeOS). You play, or watch the rules player.
# This file only does buttons, drawing and timing. badge/build.py adds the game rules from tufty_lab/
# and makes the folder that goes on the badge.
# badge, screen, shape, color, font, run and the BUTTON_ names are built in on the badge.

import sys
sys.path.insert(0, "/system/apps/codebreaker")   # /apps on the USB drive is /system/apps in code

from tufty_lab.domain.codebreaker import Game, SLOTS, COLOURS, MAX_GUESSES, PLAYING, WON
from tufty_lab.domain.rules_player import rules_player

WATCH_DELAY_MS = 1500        # pause between guesses when watching
ROW_H = 24
TOP = 26

badge.mode(HIRES | VSYNC)    # the default is 160x120
screen.antialias = image.X4
screen.font = font.smart

BACK = color.rgb(20, 24, 38)
SLOT = color.rgb(52, 58, 80)
DIM = color.rgb(140, 150, 175)
BRIGHT = color.rgb(240, 240, 245)
INK = color.rgb(15, 15, 20)
PEGS = (                     # every peg also shows its number, so colour is never the only cue
    color.rgb(240, 90, 90),
    color.rgb(250, 165, 50),
    color.rgb(245, 225, 85),
    color.rgb(95, 205, 110),
    color.rgb(90, 175, 250),
    color.rgb(205, 135, 240),
)

view = "title"               # title -> game -> title
watching = False
game = None
draft = [1] * SLOTS          # the guess being entered
slot = 0
last_guess_at = 0


def say(text, x, y, pen=BRIGHT):
    screen.pen = pen
    screen.text(text, x, y)


def say_centred(text, y, pen=BRIGHT):
    width, _ = screen.measure_text(text)
    say(text, (screen.width - width) / 2, y, pen)


def draw_peg(number, x, y):
    screen.pen = PEGS[number - 1]
    screen.shape(shape.circle(x, y, 10))
    width, height = screen.measure_text(str(number))
    say(str(number), x - width / 2, y - height / 2, INK)


def draw_clue(result, x, y):
    """Filled dot: right place. Ring: right colour, wrong place."""
    exact, misplaced = result
    screen.pen = BRIGHT
    for i in range(exact + misplaced):
        dot = shape.circle(x + i * 13, y, 4)
        screen.shape(dot if i < exact else dot.stroke(1.5))


def draw_title():
    say_centred("CODE BREAKER", 24)
    for i in range(COLOURS):
        draw_peg(i + 1, 95 + i * 26, 64)
    say_centred("Find the 4 hidden colours in {} guesses".format(MAX_GUESSES), 88, DIM)
    draw_clue((1, 0), 80, 122)
    say("right colour, right place", 96, 114, DIM)
    draw_clue((0, 1), 80, 142)
    say("right colour, wrong place", 96, 134, DIM)
    say_centred("A: you play", 172)
    say_centred("C: watch the rules play", 196)


def draw_game():
    over = game.status != PLAYING
    say("Rules player" if watching else "Your game", 8, 4)
    if over:
        say("Solved in {}".format(len(game.history)) if game.status == WON else "Not solved", 160, 4)

    for row in range(MAX_GUESSES):
        y = TOP + row * ROW_H + ROW_H // 2
        say(str(row + 1), 8, y - 8, DIM)
        played = row < len(game.history)
        entering = row == len(game.history) and not over and not watching
        for i in range(SLOTS):
            x = 40 + i * 28
            if played:
                draw_peg(game.history[row][0][i], x, y)
            elif entering:
                if i == slot:
                    screen.pen = BRIGHT
                    screen.shape(shape.circle(x, y, 12))
                draw_peg(draft[i], x, y)
            else:
                screen.pen = SLOT
                screen.shape(shape.circle(x, y, 4))
        if played:
            draw_clue(game.history[row][1], 160, y)
            if watching or over:         # a hint, so not shown while you play
                left = game.left[row]
                say("found" if game.status == WON and row == len(game.history) - 1
                    else "{} left".format(left), 226, y - 8, DIM)

    if over:
        say("Code", 8, 221, DIM)
        for i in range(SLOTS):
            draw_peg(game.secret[i], 60 + i * 28, 229)
        say("B: menu", 226, 221)
    elif watching:
        say("Any code that fits every clue", 8, 221, DIM)
    else:
        say("A/C: move  UP/DOWN: colour  B: guess", 8, 221, DIM)


def start(watch):
    global view, watching, game, draft, slot, last_guess_at
    view = "game"
    watching = watch
    game = Game()
    draft = [1] * SLOTS
    slot = 0
    last_guess_at = badge.ticks


def handle_input():
    global view, slot, last_guess_at
    if view == "title":
        if badge.pressed(BUTTON_A):
            start(watch=False)
        elif badge.pressed(BUTTON_C):
            start(watch=True)
    elif game.status != PLAYING:
        if badge.pressed(BUTTON_B):
            view = "title"
    elif watching:
        if badge.ticks - last_guess_at >= WATCH_DELAY_MS:
            game.guess(rules_player(game.history))
            last_guess_at = badge.ticks
    else:
        if badge.pressed(BUTTON_A):
            slot = (slot - 1) % SLOTS
        if badge.pressed(BUTTON_C):
            slot = (slot + 1) % SLOTS
        if badge.pressed(BUTTON_UP):
            draft[slot] = draft[slot] % COLOURS + 1
        if badge.pressed(BUTTON_DOWN):
            draft[slot] = (draft[slot] - 2) % COLOURS + 1
        if badge.pressed(BUTTON_B):
            game.guess(draft)


def update():
    handle_input()
    screen.pen = BACK
    screen.clear()
    if view == "title":
        draw_title()
    else:
        draw_game()


run(update)
