# ADR 003: Repeat the test with a word game

- **Status:** accepted
- **Date:** 31 December 2026

## Context

The first release found that checking every guess helps an agent follow the rules, that code checks as well as a second agent, and that an offered tool goes unused. All of that comes from one game with one model.

## Decision

Play the same designs, with the same model, settings and number of games, in a second game: find a five-letter word in six guesses, with a mark for every letter, as in Wordle. No hints about the word's meaning.

The designs stay in one file. Each game describes itself in one class (rules, guess format, clue format), so a design can't be tuned for one game.

## Why this game

- It has the same shape: guess, clue, and the rule that every guess must fit all clues.
- The material differs: letters and vocabulary instead of numbers. Models read text in chunks of letters, so checking spelling may be harder for them.

## Consequences

- Findings that hold in both games are more believable. Findings that don't show where the first ones depended on numbers.
- Average guesses can't be compared between the games. We compare each design's effect against the single agent in the same game.
- The rules player knows the list of possible answers and the AI doesn't, so here it has an advantage.
- The model has probably seen many Wordle games in training. Our word list isn't the newspaper's, which limits remembered answers but not remembered strategy.
- Entering words with five buttons is slow, so this game stays on the laptop.
