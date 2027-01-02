"""The game log: one JSON record per line, only ever added to."""
import json


def read(path):
    with path.open() as log:
        return [json.loads(line) for line in log]


def append(path, rec):
    with path.open("a") as log:
        log.write(json.dumps(rec) + "\n")
