"""Play Code breaker or the word game with the AI designs and log every game. This spends real money.

    pip install -r eval/requirements.txt
    python eval/run.py --designs A --games 5 --max-usd 1        # a small pilot
    python eval/report.py

Needs an API key with a low spending limit in ANTHROPIC_API_KEY. Games already in the log are
skipped, so a stopped run can be continued with the same command.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from tufty_lab.agents.designs import DESIGNS
from tufty_lab.evaluation.budget import PRICES, Budget
from tufty_lab.evaluation.experiment import plan, run
from tufty_lab.evaluation.match import key
from tufty_lab.infrastructure import claude, game_log
from tufty_lab.infrastructure.games import load_games

EFFORTS = ("low", "medium", "high", "xhigh", "max")


def main():
    games = load_games()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--game", default="codes", choices=games)
    parser.add_argument("--designs", default="A,A+,B,D,A-check,D-check,A-gate")
    parser.add_argument("--games", type=int, default=50)
    parser.add_argument("--model", default="claude-opus-5-6", choices=PRICES)
    parser.add_argument("--effort", default="medium", choices=EFFORTS)
    parser.add_argument("--plus-effort", default="high", choices=EFFORTS, help="effort for A+")
    parser.add_argument("--max-usd", type=float, required=True, help="stop starting new calls after this much")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--out", type=Path, help="default: results/runs.jsonl for codes, results/words.jsonl for words")
    args = parser.parse_args()
    args.out = args.out or Path("results", "words.jsonl" if args.game == "words" else "runs.jsonl")
    spec = games[args.game]
    names = args.designs.split(",")
    unknown = [n for n in names if n not in DESIGNS]
    if unknown:
        parser.error("unknown designs {}; choose from {}".format(unknown, ", ".join(DESIGNS)))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    done = {key(rec) for rec in game_log.read(args.out)} if args.out.exists() else set()
    todo = plan(spec, names, args.games, args.model, args.effort, args.plus_effort, done)
    budget = Budget(args.max_usd)
    unfinished = run(todo, spec, claude.connect(), budget, lambda rec: game_log.append(args.out, rec), args.workers)
    print("Spent ${:.2f}. {} games not finished{}.".format(
        budget.spent, unfinished, ", run the same command again to continue" if unfinished else ""))


if __name__ == "__main__":
    main()
