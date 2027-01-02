"""Score the no-AI players for Code breaker, on a laptop: python eval/codebreaker_baselines.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from tufty_lab.evaluation.baselines import baselines

if __name__ == "__main__":
    print(baselines())
