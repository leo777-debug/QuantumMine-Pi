from backend.ml_predictor import PredictionInput, predict_nonce_range
from backend.quantum_optimizer import NonceWindow, grover_iteration_count, suggest_window


def test_grover_iterations_are_positive():
    assert grover_iteration_count(8) > 0


def test_suggested_window_stays_in_bounds():
    window = suggest_window(max_nonce=10_000, seed="bounds-test")
    assert 0 <= window.start < window.end <= 10_000


def test_ml_prediction_stays_in_bounds():
    window = predict_nonce_range(
        PredictionInput(
            previous_solutions=[100, 200, 300],
            quantum_window=NonceWindow(start=1_000, end=2_000, confidence=0.1, method="test"),
            max_nonce=5_000,
        )
    )
    assert 0 <= window.start < window.end <= 5_000
