"""Compare the designs from the game log: python eval/report.py [results/runs.jsonl] [--against A]"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from tufty_lab.evaluation.report import report
from tufty_lab.infrastructure import game_log

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", nargs="?", type=Path, default=Path("results/runs.jsonl"))
    parser.add_argument("--against", default="A", help="the design to compare the others with")
    args = parser.parse_args()
    print(report(game_log.read(args.log), args.against))
