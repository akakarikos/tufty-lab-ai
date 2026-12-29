# ADR 002: Use one game, Code breaker, as the main task

- **Status:** accepted
- **Date:** 29 December 2026

## Context

The first plan had three tasks: weather brief, card triage and portfolio explainer. Weather needs one tool call and is mostly opinion, so the designs would look alike. Triage would be scored on fraud we generated with our own rules. Nobody can say for certain why a fund moved. Three tasks also means three sets of tools, data and checks before any result.

## Decision

Study one task in depth: Code breaker (Mastermind). The player finds a hidden code of 4 colours out of 6 in at most 8 guesses, using the clue after each guess.

Every player, AI or not, is a function from the clues so far to the next guess.

## Why this game

- Code scores every game exactly, with no AI judge.
- Every single guess can be scored too: did it ignore a clue, and how many codes did it leave?
- The best possible play is known, so results have a ceiling as well as a comparison.
- Each clue changes the best next guess, which should separate step-by-step agents from those that plan ahead.
- A person can play the same game on the badge.

## Consequences

- Simple rules already play almost perfectly. AI won't beat them on the basic game, so there the question is how close each design gets and at what cost. Whether AI is worth using has to come from the harder versions in the plan.
- Mastermind is well known, so models have seen it in training. The harder versions also help with that.
- The findings are about step-by-step reasoning from evidence. They don't automatically carry over to writing or open-ended tasks.
- Weather stays as the Wi-Fi and display test. Triage and portfolio are parked.
