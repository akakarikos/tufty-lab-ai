"""Play Code breaker or the word game with the AI designs and log every game. This spends real money.

    pip install -r eval/requirements.txt
    python eval/run.py --designs A --games 5 --max-usd 1        # a small pilot
    python eval/report.py

Needs an API key with a low spending limit in ANTHROPIC_API_KEY. Games already in the log are
skipped, so a stopped run can be continued with the same command.
"""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import anthropic

from harness import DESIGNS, GAMES, LOG_VERSION, PRICES, Budget, BudgetReached, hidden, key, play_game, play_rules

EFFORTS = ("low", "medium", "high", "xhigh", "max")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--game", default="codes", choices=GAMES)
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
    spec = GAMES[args.game]
    names = args.designs.split(",")
    unknown = [n for n in names if n not in DESIGNS]
    if unknown:
        parser.error("unknown designs {}; choose from {}".format(unknown, ", ".join(DESIGNS)))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    done = {key(json.loads(line)) for line in args.out.open()} if args.out.exists() else set()
    client = anthropic.Anthropic()
    budget = Budget(args.max_usd)

    def ask(request):
        return client.messages.create(**request).to_dict()

    # Secret by secret, so that a run stopped by the budget still has comparable games.
    todo = []
    for secret in hidden(args.games, args.game):
        todo.append(("Z", secret, None, None))
        for name in names:
            todo.append((name, secret, args.model, args.plus_effort if DESIGNS[name][1] else args.effort))
    todo = [t for t in todo if key(dict(log=LOG_VERSION, game=args.game, design=t[0], secret=t[1], model=t[2], effort=t[3])) not in done]

    def play(name, secret, model, effort):
        return play_rules(secret, spec) if name == "Z" else play_game(name, secret, ask, model, effort, budget, spec)

    failed = 0
    with ThreadPoolExecutor(args.workers) as pool, args.out.open("a") as log:
        jobs = {pool.submit(play, *t): t for t in todo}
        for job in as_completed(jobs):
            name, secret, _, _ = jobs[job]
            try:
                rec = job.result()
            except BudgetReached:
                failed += 1
                continue
            except (anthropic.AuthenticationError, anthropic.PermissionDeniedError, anthropic.BadRequestError):
                pool.shutdown(cancel_futures=True)      # every other game would fail the same way
                raise
            except (anthropic.APIStatusError, anthropic.APIConnectionError) as error:
                failed += 1
                print("{} {}: not logged, {}".format(name, secret, error))
                continue
            log.write(json.dumps(rec) + "\n")
            log.flush()
            print("{:8} {} {} in {}  ${:.4f}  {}".format(
                name, spec.show(secret), "won" if rec["won"] else "lost", len(rec["guesses"]), rec["usd"],
                "" if rec["end"] == "finished" else rec["end"]))
    print("Spent ${:.2f}. {} games not finished{}.".format(
        budget.spent, failed, ", run the same command again to continue" if failed else ""))


if __name__ == "__main__":
    main()
