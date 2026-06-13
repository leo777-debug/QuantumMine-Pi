"""Raspberry Pi / Wokwi-style client for the QuantumMine Pi API."""

from __future__ import annotations

import argparse
import json
import urllib.request


def post_json(url: str, payload: dict[str, object]) -> dict[str, object]:
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--api", default="http://localhost:8000")
    parser.add_argument("--seed", default="quantummine-pi-pi-demo")
    parser.add_argument("--difficulty", type=int, default=4)
    parser.add_argument("--max-nonce", type=int, default=100_000)
    args = parser.parse_args()

    payload = {
        "seed": args.seed,
        "difficulty": args.difficulty,
        "max_nonce": args.max_nonce,
        "previous_solutions": [],
    }
    window = post_json(f"{args.api}/optimize", payload)
    print("Optimized window:")
    print(json.dumps(window, indent=2))

    result = post_json(f"{args.api}/mine", payload)
    print("Mining result:")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
