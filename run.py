"""Local development entry point."""
import os
from dotenv import load_dotenv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(override=True)  
from app import app  # noqa: E402
from app.database import create_table  # noqa: E402

if __name__ == "__main__":
    create_table()
    app.run(debug=os.getenv("FLASK_DEBUG", "true").lower() == "true")
