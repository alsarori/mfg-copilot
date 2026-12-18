def normalize_part_number(raw: str) -> str:
    """Turn ' kv-1234 a ' into 'KV-1234A'."""
    return raw.strip().upper().replace(" ", "")
