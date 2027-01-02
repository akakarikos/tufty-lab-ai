"""What calls cost, and the spending limit of a run."""
import threading

# Dollars per million tokens (input, output), first-party API prices, checked December 2026.
PRICES = {
    "claude-opus-5-6": (4.00, 20.00),
    "claude-sonnet-5-6": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}


class BudgetReached(Exception):
    """The run's spending limit was reached. The game is not logged."""


class Budget:
    def __init__(self, limit):
        self.limit, self.spent, self.lock = limit, 0.0, threading.Lock()

    def check(self):
        with self.lock:
            if self.spent >= self.limit:
                raise BudgetReached()

    def add(self, usd):
        with self.lock:
            self.spent += usd


def cost(model, usage):
    price_in, price_out = PRICES[model]
    return (usage["input_tokens"] * price_in + usage["output_tokens"] * price_out) / 1e6
