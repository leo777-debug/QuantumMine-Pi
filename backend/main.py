"""FastAPI app for the QuantumMine Pi demo."""

from __future__ import annotations

from pydantic import BaseModel, Field

from .classical_miner import make_challenge, mine_range
from .live_duco_miner import mine_one_share
from .ml_predictor import PredictionInput, predict_nonce_range
from .quantum_optimizer import suggest_window

try:
    from fastapi import FastAPI, HTTPException
    from fastapi.middleware.cors import CORSMiddleware
except Exception as exc:  # pragma: no cover - only used for missing dependency errors
    raise RuntimeError("Install backend requirements before running the API") from exc


class OptimizeRequest(BaseModel):
    seed: str = "quantummine-pi"
    difficulty: int = Field(default=4, ge=1, le=6)
    max_nonce: int = Field(default=100_000, ge=256, le=5_000_000)
    previous_solutions: list[int] = Field(default_factory=list)


class MineRequest(OptimizeRequest):
    start: int | None = None
    end: int | None = None


class LiveDucoMineRequest(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    start_diff: str = "LOW"
    mining_key: str | None = None
    identifier: str = "QuantumMine-Pi"


app = FastAPI(
    title="QuantumMine Pi API",
    version="0.1.0",
    description="Educational quantum-inspired proof-of-work benchmark API.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/optimize")
def optimize(request: OptimizeRequest) -> dict[str, int | float | str]:
    quantum_window = suggest_window(
        max_nonce=request.max_nonce,
        num_qubits=8,
        seed=request.seed,
    )
    prediction = predict_nonce_range(
        PredictionInput(
            previous_solutions=request.previous_solutions,
            quantum_window=quantum_window,
            max_nonce=request.max_nonce,
        )
    )

    return {
        "start": prediction.start,
        "end": prediction.end,
        "confidence": round(prediction.confidence, 4),
        "method": prediction.method,
    }


@app.post("/mine")
def mine(request: MineRequest) -> dict[str, int | float | str | bool | None]:
    challenge = make_challenge(
        seed=request.seed,
        difficulty=request.difficulty,
        max_nonce=request.max_nonce,
    )

    if request.start is None or request.end is None:
        window = optimize(request)
        start = int(window["start"])
        end = int(window["end"])
        method = str(window["method"])
    else:
        start = request.start
        end = request.end
        method = "manual-range"

    result = mine_range(challenge, start=start, end=end)
    return {
        "seed": request.seed,
        "prefix": challenge.prefix,
        "difficulty": challenge.difficulty,
        "target": challenge.target,
        "method": method,
        "start": start,
        "end": end,
        "solved": result.solved,
        "nonce": result.nonce,
        "digest": result.digest,
        "attempts": result.attempts,
        "elapsed_seconds": round(result.elapsed_seconds, 6),
        "hash_rate": round(result.hash_rate, 2),
    }


@app.post("/duco/mine-once")
def duco_mine_once(request: LiveDucoMineRequest) -> dict[str, int | float | str | bool]:
    try:
        result = mine_one_share(
            username=request.username,
            start_diff=request.start_diff,
            mining_key=request.mining_key,
            identifier=request.identifier,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except OSError as exc:
        raise HTTPException(status_code=502, detail=f"DUCO network error: {exc}") from exc

    return {
        "accepted": result.accepted,
        "feedback": result.feedback,
        "nonce": result.nonce,
        "hash_rate": round(result.hash_rate, 2),
        "elapsed_seconds": round(result.elapsed_seconds, 6),
        "pool": result.pool.name,
        "pool_ip": result.pool.ip,
        "pool_port": result.pool.port,
        "difficulty": result.job.difficulty,
    }
