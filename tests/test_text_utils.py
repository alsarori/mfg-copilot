from mfg_copilot.text_utils import normalize_part_number


def test_normalize_part_number() -> None:
    assert normalize_part_number(" kv-1234 a ") == "KV-1234A"
