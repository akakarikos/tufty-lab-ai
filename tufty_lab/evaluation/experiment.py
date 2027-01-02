"""Plans a run and plays its games side by side. What to play with, save to and print to is passed in."""
import random
from concurrent.futures import ThreadPoolExecutor, as_completed

from ..agents.designs import DESIGNS
from .budget import BudgetReached
from .match import LOG_VERSION, ModelUnavailable, key, play_game, play_rules


def hidden(count, spec, seed=2026):
    """The same list for every design: a shorter list is the start of a longer one."""
    secrets = list(spec.secrets())
    random.Random(seed).shuffle(secrets)
    return secrets[:count]


def plan(spec, designs, count, model, effort, plus_effort, done):
    """The games still to play, as (design, secret, model, effort). `done` holds the keys of logged games."""
    todo = []
    # Secret by secret, so that a run stopped by the budget still has comparable games.
    for secret in hidden(count, spec):
        todo.append(("Z", secret, None, None))
        for name in designs:
            todo.append((name, secret, model, plus_effort if DESIGNS[name][1] else effort))
    return [t for t in todo if key(dict(log=LOG_VERSION, game=spec.name, design=t[0], secret=t[1],
                                        model=t[2], effort=t[3])) not in done]


def run(todo, spec, ask, budget, save, workers=4, tell=print):
    """Play the games and save each record as it finishes. Returns how many were not finished."""
    def play(name, secret, model, effort):
        return play_rules(secret, spec) if name == "Z" else play_game(name, secret, ask, model, effort, budget, spec)

    unfinished = 0
    with ThreadPoolExecutor(workers) as pool:
        jobs = {pool.submit(play, *t): t for t in todo}
        for job in as_completed(jobs):
            name, secret, _, _ = jobs[job]
            try:
                rec = job.result()
            except BudgetReached:
                unfinished += 1
                continue
            except ModelUnavailable as error:
                unfinished += 1
                tell("{} {}: not logged, {}".format(name, secret, error))
                continue
            except Exception:
                pool.shutdown(cancel_futures=True)      # every other game would fail the same way
                raise
            save(rec)
            tell("{:8} {} {} in {}  ${:.4f}  {}".format(
                name, spec.show(secret), "won" if rec["won"] else "lost", len(rec["guesses"]), rec["usd"],
                "" if rec["end"] == "finished" else rec["end"]))
    return unfinished
