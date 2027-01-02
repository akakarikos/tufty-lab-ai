"""The games a run can choose from, with the word lists loaded from disk."""
from pathlib import Path

from ..agents.briefs import CodeBreaker, Words

WORDS = Path(__file__).parent / "words"


def load_games():
    answers = (WORDS / "answers.txt").read_text().split()             # may be the hidden word
    allowed = frozenset((WORDS / "allowed.txt").read_text().split())  # accepted as a guess
    return {"codes": CodeBreaker(), "words": Words(answers, allowed)}
