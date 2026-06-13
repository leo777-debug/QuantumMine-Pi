# QuantumMine Pi

QuantumMine Pi is an educational proof-of-work research project that compares
three nonce-search strategies on constrained hardware:

- classical SHA-1 proof-of-work search
- Grover-inspired candidate ranking
- ML-assisted nonce-range prediction

The project is safe by default: it mines against local synthetic challenges
instead of connecting to a live cryptocurrency pool. That makes it useful for a
college demo, YouTube walkthrough, GitHub portfolio, and research paper without
running an unattended real miner.

## Project Layout

```text
backend/        FastAPI API, miner, optimizer, benchmark code
frontend/       Browser dashboard for demos
raspberry-pi/   Wokwi/Raspberry Pi client scripts
notebooks/      Colab notebook placeholders and experiment notes
paper/          LaTeX paper starter
docs/           Proposal, architecture, and methodology notes
tests/          Lightweight regression tests
```

## Quick Start

Create a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
```

Run the API:

```powershell
uvicorn backend.main:app --reload --port 8000
```

Open the dashboard:

```powershell
python -m http.server 5173 -d frontend
```

Then visit `http://localhost:5173`.

## Useful Commands

Run a benchmark:

```powershell
python -m backend.benchmarks --runs 25 --difficulty 4 --output benchmark_results.csv
```

Mine one live Duino-Coin share:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/duco/mine-once `
  -ContentType 'application/json' `
  -Body '{"username":"YOUR_DUCO_USERNAME","start_diff":"LOW","identifier":"QuantumMine-Pi"}'
```

Run tests:

```powershell
python -m pytest
```

## Research Honesty

This project does not claim that simulated quantum mining beats classical
mining. On normal classical hardware, quantum simulation is expected to be
slower. The research value is in measuring that gap, showing how Grover-style
search behaves on small synthetic spaces, and testing whether an ML layer can
reduce search effort on repeated challenge distributions.

Live Duino-Coin mining is available only through explicit user action. The
dashboard/API mines one share per click/request so it is visible, bounded, and
easy to stop.

## Deployment

- Frontend: Vercel static site from `frontend/`
- Backend: Render Python service using `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
- Pi demo: run `raspberry-pi/pi_client.py` on Raspberry Pi OS or a Wokwi/QEMU-style environment

## Next Build Steps

1. Run the local API and dashboard.
2. Capture baseline benchmark CSV files.
3. Add real Cirq notebooks in `notebooks/`.
4. Generate figures into `paper/figures/`.
5. Finish the report and paper using the templates in `docs/` and `paper/`.
