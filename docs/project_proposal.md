# Project Proposal

## Title

Quantum-Inspired Nonce Optimization for Proof-of-Work Search on Constrained Hardware

## Problem

Proof-of-work mining is normally treated as brute-force search. Quantum search
algorithms such as Grover's algorithm theoretically reduce search complexity,
but practical advantages are blocked by hardware limits, simulation overhead,
and small available qubit counts.

## Objective

Build a working educational system that compares classical proof-of-work search
against Grover-inspired and ML-assisted nonce range selection.

## Scope

The first implementation uses synthetic SHA-1 challenges instead of a live
cryptocurrency pool. This keeps the system repeatable, safe, and suitable for
academic benchmarking.

## Deliverables

- Local FastAPI backend
- Browser dashboard
- Raspberry Pi client script
- Benchmark CSV and JSON outputs
- Report and LaTeX paper starter
- GitHub-ready project structure

## Expected Finding

Quantum simulation on classical hardware is expected to be slower than direct
classical search. The project is valuable because it measures that gap honestly
and shows whether range prediction can reduce attempts on repeated challenge
families.
