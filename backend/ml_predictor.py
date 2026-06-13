"""Small ML-style nonce window predictor with a no-dependency fallback."""

from __future__ import annotations

from dataclasses import dataclass
from statistics import median

from .quantum_optimizer import NonceWindow


@dataclass(frozen=True)
class PredictionInput:
    previous_solutions: list[int]
    quantum_window: NonceWindow
    max_nonce: int


def predict_nonce_range(payload: PredictionInput) -> NonceWindow:
    """Blend historical solution locations with the quantum-inspired window."""

    if not payload.previous_solutions:
        return payload.quantum_window

    history_center = int(median(payload.previous_solutions))
    quantum_center = (payload.quantum_window.start + payload.quantum_window.end) // 2
    blended_center = int((history_center * 0.6) + (quantum_center * 0.4))
    radius = max(128, (payload.quantum_window.end - payload.quantum_window.start) // 2)

    return NonceWindow(
        start=max(0, blended_center - radius),
        end=min(payload.max_nonce, blended_center + radius),
        confidence=min(0.95, payload.quantum_window.confidence + 0.15),
        method="ml+grover-inspired",
    )
