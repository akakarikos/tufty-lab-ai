"""Look behind the averages: python eval/details.py [results/runs.jsonl or results/words.jsonl]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from tufty_lab.evaluation.details import details
from tufty_lab.infrastructure import game_log
from tufty_lab.infrastructure.games import load_games

if __name__ == "__main__":
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "results/runs.jsonl")
    print(details(game_log.read(path), load_games()))
