"""Live Duino-Coin mining client.

This module talks to the public Duino-Coin pool protocol and mines one share at
a time. It is deliberately explicit and bounded so mining only happens when the
user asks for it.
"""

from __future__ import annotations

from base64 import b64encode
from dataclasses import dataclass
from hashlib import sha1
import json
import socket
from time import perf_counter
from urllib.request import Request, urlopen


SEPARATOR = ","
CLIENT_NAME = "QuantumMine Pi 0.1"
POOL_API = "https://server.duinocoin.com/getPool"


@dataclass(frozen=True)
class PoolInfo:
    name: str
    ip: str
    port: int


@dataclass(frozen=True)
class DucoJob:
    last_hash: str
    expected_hash: str
    difficulty: int


@dataclass(frozen=True)
class DucoShareResult:
    accepted: bool
    feedback: str
    nonce: int
    hash_rate: float
    elapsed_seconds: float
    pool: PoolInfo
    job: DucoJob


def fetch_pool(timeout: float = 10.0) -> PoolInfo:
    request = Request(
        POOL_API,
        headers={
            "Accept": "application/json",
            "User-Agent": f"{CLIENT_NAME} (+https://github.com/duino-coin/duino-coin)",
        },
    )
    with urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))

    if not payload.get("success"):
        message = payload.get("message", "Duino-Coin pool lookup failed")
        raise RuntimeError(message)

    return PoolInfo(
        name=str(payload.get("name", "unknown")),
        ip=str(payload["ip"]),
        port=int(payload["port"]),
    )


def solve_ducos1(last_hash: str, expected_hash: str, difficulty: int) -> tuple[int, float, float]:
    """Solve a DUCO-S1 share using the official SHA-1 nonce check."""

    start_time = perf_counter()
    base_hash = sha1(last_hash.encode("ascii"))
    max_nonce = 100 * difficulty + 1

    for nonce in range(max_nonce):
        candidate = base_hash.copy()
        candidate.update(str(nonce).encode("ascii"))
        if candidate.hexdigest() == expected_hash:
            elapsed = perf_counter() - start_time
            hash_rate = (nonce + 1) / elapsed if elapsed > 0 else 0.0
            return nonce, hash_rate, elapsed

    elapsed = perf_counter() - start_time
    return 0, 0.0, elapsed


def _encode_mining_key(mining_key: str | None) -> str:
    if not mining_key:
        return "None"
    return b64encode(mining_key.encode("utf-8")).decode("ascii")


def mine_one_share(
    username: str,
    start_diff: str = "LOW",
    mining_key: str | None = None,
    identifier: str = "QuantumMine-Pi",
    timeout: float = 10.0,
) -> DucoShareResult:
    """Mine and submit one live Duino-Coin share."""

    username = username.strip()
    if not username:
        raise ValueError("username is required for live DUCO mining")

    start_diff = start_diff.upper()
    if start_diff not in {"LOW", "MEDIUM", "NET"}:
        raise ValueError("start_diff must be LOW, MEDIUM, or NET")

    pool = fetch_pool(timeout=timeout)

    with socket.create_connection((pool.ip, pool.port), timeout=timeout) as sock:
        sock.settimeout(timeout)
        pool_version = sock.recv(32).decode("utf-8", errors="replace").strip()
        if not pool_version:
            raise RuntimeError("pool did not send a version greeting")

        key = _encode_mining_key(mining_key)
        job_request = SEPARATOR.join(["JOB", username, start_diff, key, ""])
        sock.sendall(job_request.encode("utf-8"))
        job_parts = sock.recv(256).decode("utf-8", errors="replace").strip().split(SEPARATOR)

        if len(job_parts) != 3:
            raise RuntimeError(f"unexpected DUCO job response: {job_parts}")

        job = DucoJob(
            last_hash=job_parts[0],
            expected_hash=job_parts[1],
            difficulty=int(job_parts[2]),
        )
        nonce, hash_rate, elapsed = solve_ducos1(job.last_hash, job.expected_hash, job.difficulty)

        submission = SEPARATOR.join(
            [
                str(nonce),
                f"{hash_rate:.2f}",
                CLIENT_NAME,
                identifier,
                "",
                "qm-live-0",
            ]
        )
        sock.sendall(submission.encode("utf-8"))
        feedback = sock.recv(256).decode("utf-8", errors="replace").strip()

    accepted = feedback.split(SEPARATOR)[0] == "GOOD"
    return DucoShareResult(
        accepted=accepted,
        feedback=feedback,
        nonce=nonce,
        hash_rate=hash_rate,
        elapsed_seconds=elapsed,
        pool=pool,
        job=job,
    )
