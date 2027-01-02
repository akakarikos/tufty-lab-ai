"""Do the findings hold in both games? python eval/compare.py [results/runs.jsonl results/words.jsonl]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from tufty_lab.evaluation.comparison import table
from tufty_lab.infrastructure import game_log

if __name__ == "__main__":
    paths = sys.argv[1:] or ["results/runs.jsonl", "results/words.jsonl"]
    print(table(*[game_log.read(Path(p)) for p in paths]))
