"""Entry point for running the API.

    cd backend
    python3 wsgi.py

Reads the database settings from .env through zuitr.config.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from zuitr.api.routes import create_app                            # noqa: E402
from zuitr.repository.postgres import PostgresCatalogueRepository  # noqa: E402

app = create_app(PostgresCatalogueRepository())

if __name__ == "__main__":
    app.run(
        port=int(os.getenv("FLASK_PORT", "5001")),
        debug=os.getenv("FLASK_ENV") == "development",
    )
