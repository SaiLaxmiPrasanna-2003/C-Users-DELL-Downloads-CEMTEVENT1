# Import route modules to register their endpoints on the Flask app.
from app.routes import auth, dashboard, students, faculty, events, reports, contact

__all__ = ['auth', 'dashboard', 'students', 'faculty', 'events', 'reports', 'contact']

