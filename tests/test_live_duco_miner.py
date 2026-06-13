from hashlib import sha1

from backend.live_duco_miner import solve_ducos1


def test_solve_ducos1_finds_expected_nonce():
    last_hash = "abc123"
    expected = sha1(last_hash.encode("ascii"))
    expected.update(b"42")

    nonce, hash_rate, elapsed = solve_ducos1(last_hash, expected.hexdigest(), difficulty=1)

    assert nonce == 42
    assert hash_rate > 0
    assert elapsed >= 0
