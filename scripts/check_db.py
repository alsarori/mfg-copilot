import psycopg

DSN = "postgresql://copilot:copilot_dev_pw@localhost:5432/copilot"

with psycopg.connect(DSN) as conn:
    version = conn.execute("SELECT version()").fetchone()
    vector = conn.execute("SELECT extversion FROM pg_extension WHERE extname = 'vector'").fetchone()
    print("Connected:", version[0] if version else "?")
    print("pgvector:", vector[0] if vector else "NOT INSTALLED")
