"""Flask application package."""
import os
from flask import Flask


app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static",
)

app.secret_key = os.getenv(
    "FLASK_SECRET_KEY",
    "CHANGE-ME-generate-a-long-random-secret-before-deployment",
)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)

COLLEGE_PASSWORD = os.getenv("COLLEGE_PASSWORD", "College@123")

# Importing the routes package registers the URL rules.
from app import routes  # noqa: E402,F401
from app.database import create_table

create_table()
