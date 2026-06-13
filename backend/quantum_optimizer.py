"""Grover-inspired nonce candidate optimizer.

The Cirq-backed circuit is intentionally small. It is a teaching and benchmarking
aid, not a claim of real quantum mining advantage on classical hardware.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from math import sqrt
from random import Random


@dataclass(frozen=True)
class NonceWindow:
    start: int
    end: int
    confidence: float
    method: str


def grover_iteration_count(num_qubits: int, marked_states: int = 1) -> int:
    search_space = 2**num_qubits
    return max(1, int(sqrt(search_space / max(1, marked_states))))


def _fallback_candidates(num_qubits: int, seed: str, repetitions: int) -> list[int]:
    """Return deterministic candidates when Cirq is unavailable."""

    search_space = 2**num_qubits
    rng = Random(f"{seed}:{num_qubits}:{repetitions}")
    center = rng.randrange(search_space)
    spread = max(2, int(sqrt(search_space)))
    candidates: list[int] = []

    for _ in range(repetitions):
        offset = int(rng.triangular(-spread, spread, 0))
        candidates.append((center + offset) % search_space)

    return candidates


def simulate_candidates(num_qubits: int = 8, seed: str = "quantummine-pi", repetitions: int = 128) -> list[int]:
    """Run a tiny Cirq demo if installed; otherwise use a deterministic fallback."""

    if num_qubits < 2 or num_qubits > 16:
        raise ValueError("num_qubits must be between 2 and 16 for this demo")

    try:
        import cirq  # type: ignore
    except Exception:
        return _fallback_candidates(num_qubits, seed, repetitions)

    qubits = cirq.LineQubit.range(num_qubits)
    circuit = cirq.Circuit(cirq.H.on_each(*qubits))

    # A compact demonstration circuit: phase flip on the all-ones state followed
    # by a diffusion-like block. It gives students a real circuit to inspect
    # while keeping simulation costs low.
    for _ in range(min(3, grover_iteration_count(num_qubits))):
        circuit.append(cirq.Z(qubits[-1]).controlled_by(*qubits[:-1]))
        circuit.append(cirq.H.on_each(*qubits))
        circuit.append(cirq.X.on_each(*qubits))
        circuit.append(cirq.Z(qubits[-1]).controlled_by(*qubits[:-1]))
        circuit.append(cirq.X.on_each(*qubits))
        circuit.append(cirq.H.on_each(*qubits))

    circuit.append(cirq.measure(*qubits, key="nonce_bits"))
    result = cirq.Simulator(seed=abs(hash(seed)) % (2**32)).run(circuit, repetitions=repetitions)
    measurements = result.measurements["nonce_bits"]
    return [int("".join(str(bit) for bit in row), 2) for row in measurements]


def suggest_window(max_nonce: int, num_qubits: int = 8, seed: str = "quantummine-pi") -> NonceWindow:
    candidates = simulate_candidates(num_qubits=num_qubits, seed=seed)
    if not candidates:
        return NonceWindow(start=0, end=max_nonce, confidence=0.0, method="quantum-fallback")

    counts = Counter(candidates)
    top_nonce, top_count = counts.most_common(1)[0]
    scale = max(1, max_nonce // (2**num_qubits))
    center = min(max_nonce - 1, top_nonce * scale)
    radius = max(64, scale * 8)
    start = max(0, center - radius)
    end = min(max_nonce, center + radius)
    confidence = top_count / len(candidates)
    return NonceWindow(start=start, end=end, confidence=confidence, method="grover-inspired")
