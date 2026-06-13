# Architecture

```mermaid
flowchart TD
  A["Browser dashboard"] -->|POST /optimize and /mine| B["FastAPI backend"]
  C["Raspberry Pi client"] -->|POST /optimize and /mine| B
  B --> D["Classical SHA-1 challenge miner"]
  B --> E["Grover-inspired candidate simulator"]
  B --> F["ML-assisted range predictor"]
  D --> G["Benchmark CSV and summary JSON"]
  E --> G
  F --> G
  G --> H["Paper figures and analysis"]
```

## Components

- `frontend/`: static dashboard for live demos.
- `backend/main.py`: REST API used by the dashboard and Pi client.
- `backend/classical_miner.py`: deterministic local proof-of-work search.
- `backend/quantum_optimizer.py`: small Cirq-capable Grover-inspired simulator.
- `backend/ml_predictor.py`: historical nonce range blending.
- `backend/benchmarks.py`: repeatable benchmark runner.
- `raspberry-pi/`: scripts for constrained-device demonstrations.

## Benchmark Metrics

- solved or unsolved
- nonce range searched
- attempts
- elapsed seconds
- hashes per second
- solve rate by method
