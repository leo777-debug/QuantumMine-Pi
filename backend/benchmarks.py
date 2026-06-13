"""Benchmark classical vs optimized nonce search."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import mean

from .classical_miner import make_challenge, mine_range
from .ml_predictor import PredictionInput, predict_nonce_range
from .quantum_optimizer import suggest_window


def run_once(seed: str, difficulty: int, max_nonce: int, previous_solutions: list[int]) -> list[dict[str, object]]:
    challenge = make_challenge(seed=seed, difficulty=difficulty, max_nonce=max_nonce)
    rows: list[dict[str, object]] = []

    classical = mine_range(challenge)
    rows.append(_row(seed, "classical", 0, max_nonce, classical))

    quantum_window = suggest_window(max_nonce=max_nonce, seed=seed)
    quantum = mine_range(challenge, quantum_window.start, quantum_window.end)
    rows.append(_row(seed, "grover-inspired", quantum_window.start, quantum_window.end, quantum))

    ml_window = predict_nonce_range(
        PredictionInput(
            previous_solutions=previous_solutions,
            quantum_window=quantum_window,
            max_nonce=max_nonce,
        )
    )
    ml = mine_range(challenge, ml_window.start, ml_window.end)
    rows.append(_row(seed, "ml+grover-inspired", ml_window.start, ml_window.end, ml))

    if classical.nonce is not None:
        previous_solutions.append(classical.nonce)

    return rows


def _row(seed: str, method: str, start: int, end: int, result: object) -> dict[str, object]:
    return {
        "seed": seed,
        "method": method,
        "start": start,
        "end": end,
        "solved": result.solved,
        "nonce": result.nonce,
        "attempts": result.attempts,
        "elapsed_seconds": round(result.elapsed_seconds, 6),
        "hash_rate": round(result.hash_rate, 2),
    }


def run_suite(runs: int, difficulty: int, max_nonce: int) -> list[dict[str, object]]:
    previous_solutions: list[int] = []
    rows: list[dict[str, object]] = []

    for index in range(runs):
        rows.extend(
            run_once(
                seed=f"quantummine-pi-{index}",
                difficulty=difficulty,
                max_nonce=max_nonce,
                previous_solutions=previous_solutions,
            )
        )

    return rows


def summarize(rows: list[dict[str, object]]) -> dict[str, dict[str, float]]:
    methods = sorted({str(row["method"]) for row in rows})
    summary: dict[str, dict[str, float]] = {}

    for method in methods:
        subset = [row for row in rows if row["method"] == method]
        solved = [row for row in subset if row["solved"]]
        summary[method] = {
            "solve_rate": len(solved) / len(subset) if subset else 0.0,
            "avg_attempts": mean(float(row["attempts"]) for row in subset) if subset else 0.0,
            "avg_elapsed_seconds": mean(float(row["elapsed_seconds"]) for row in subset) if subset else 0.0,
        }

    return summary


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=10)
    parser.add_argument("--difficulty", type=int, default=4)
    parser.add_argument("--max-nonce", type=int, default=100_000)
    parser.add_argument("--output", type=Path, default=Path("benchmark_results.csv"))
    args = parser.parse_args()

    rows = run_suite(args.runs, args.difficulty, args.max_nonce)
    write_csv(args.output, rows)
    summary = summarize(rows)
    args.output.with_suffix(".json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
