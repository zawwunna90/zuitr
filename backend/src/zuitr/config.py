"""Database settings, read from the environment.

Credentials are never written in source. ``.env`` holds them locally and
is listed in ``.gitignore``; in deployment the same names are set as real
environment variables, so no code changes between the two.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

try:  # python-dotenv is a convenience, not a requirement
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # pragma: no cover
    pass


@dataclass(frozen=True)
class DatabaseConfig:
    host: str = os.getenv("ZUITR_DB_HOST", "localhost")
    port: int = int(os.getenv("ZUITR_DB_PORT", "5432"))
    name: str = os.getenv("ZUITR_DB_NAME", "zuitr")
    user: str = os.getenv("ZUITR_DB_USER", "zuitr_db_user")
    password: str = os.getenv("ZUITR_DB_PASSWORD", "")

    @property
    def conninfo(self) -> str:
        """A libpq connection string for psycopg."""
        return (
            f"host={self.host} port={self.port} dbname={self.name} "
            f"user={self.user} password={self.password}"
        )
