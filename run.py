
"""Application entry point for local and Render deployment."""

import os
from dotenv import load_dotenv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent

load_dotenv(override=True)

from app import app
from app.database import create_table

if __name__ == "__main__":

    create_table()
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=os.getenv("FLASK_DEBUG", "false").lower() == "true"
    )
 