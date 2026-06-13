"""Classical proof-of-work search for local educational benchmarks."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha1
from time import perf_counter


@dataclass(frozen=True)
class WorkChallenge:
    prefix: str
    difficulty: int = 4
    max_nonce: int = 100_000

    @property
    def target(self) -> str:
        return "0" * self.difficulty


@dataclass(frozen=True)
class MiningResult:
    nonce: int | None
    digest: str | None
    attempts: int
    elapsed_seconds: float

    @property
    def hash_rate(self) -> float:
        if self.elapsed_seconds <= 0:
            return 0.0
        return self.attempts / self.elapsed_seconds

    @property
    def solved(self) -> bool:
        return self.nonce is not None


def hash_nonce(prefix: str, nonce: int) -> str:
    payload = f"{prefix}:{nonce}".encode("utf-8")
    return sha1(payload).hexdigest()


def is_valid_digest(digest: str, difficulty: int) -> bool:
    return digest.startswith("0" * difficulty)


def mine_range(challenge: WorkChallenge, start: int = 0, end: int | None = None) -> MiningResult:
    """Search for a nonce in [start, end) that satisfies the challenge."""

    upper = challenge.max_nonce if end is None else min(end, challenge.max_nonce)
    start_time = perf_counter()
    attempts = 0

    for nonce in range(max(0, start), max(0, upper)):
        attempts += 1
        digest = hash_nonce(challenge.prefix, nonce)
        if is_valid_digest(digest, challenge.difficulty):
            return MiningResult(
                nonce=nonce,
                digest=digest,
                attempts=attempts,
                elapsed_seconds=perf_counter() - start_time,
            )

    return MiningResult(
        nonce=None,
        digest=None,
        attempts=attempts,
        elapsed_seconds=perf_counter() - start_time,
    )


def make_challenge(seed: str = "quantummine-pi", difficulty: int = 4, max_nonce: int = 100_000) -> WorkChallenge:
    """Create a deterministic local challenge for repeatable demos."""

    prefix = sha1(seed.encode("utf-8")).hexdigest()[:16]
    return WorkChallenge(prefix=prefix, difficulty=difficulty, max_nonce=max_nonce)
