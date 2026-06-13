from backend.classical_miner import hash_nonce, is_valid_digest, make_challenge, mine_range


def test_hash_nonce_is_deterministic():
    assert hash_nonce("abc", 10) == hash_nonce("abc", 10)


def test_mine_range_solves_easy_challenge():
    challenge = make_challenge(seed="test", difficulty=1, max_nonce=1_000)
    result = mine_range(challenge)
    assert result.solved
    assert result.nonce is not None
    assert is_valid_digest(result.digest or "", challenge.difficulty)
