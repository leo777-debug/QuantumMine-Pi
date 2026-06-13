"""Standalone local miner for constrained-device demonstrations."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.classical_miner import make_challenge, mine_range  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", default="quantummine-pi-pi-demo")
    parser.add_argument("--difficulty", type=int, default=4)
    parser.add_argument("--max-nonce", type=int, default=100_000)
    args = parser.parse_args()

    challenge = make_challenge(args.seed, args.difficulty, args.max_nonce)
    result = mine_range(challenge)

    print(f"prefix={challenge.prefix}")
    print(f"difficulty={challenge.difficulty}")
    print(f"solved={result.solved}")
    print(f"nonce={result.nonce}")
    print(f"digest={result.digest}")
    print(f"attempts={result.attempts}")
    print(f"hash_rate={result.hash_rate:.2f} H/s")


if __name__ == "__main__":
    main()
