# College Management System

Flask application reorganized into separate route and database modules.

## Folder structure

```text
college_management_restructured/
├── run.py
├── requirements.txt
├── .env.example
├── .env                 # create locally; never commit
├── .gitignore
├── college.db           # created automatically on first run
└── app/
    ├── __init__.py
    ├── database/
    │   ├── __init__.py
    │   └── connection.py
    ├── routes/
    │   ├── __init__.py
    │   ├── auth.py
    │   ├── dashboard.py
    │   ├── students.py
    │   ├── faculty.py
    │   ├── events.py
    │   ├── reports.py
    │   └── contact.py
    ├── services/
    ├── templates/
    │   └── index.html
    └── static/
        └── style.css
```

## Windows PowerShell setup

1. Open this folder in VS Code.
2. Create and activate a virtual environment:

   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Create your local environment file:

   ```powershell
   Copy-Item .env.example .env
   ```

5. Edit `.env` and set a unique `FLASK_SECRET_KEY`, a strong `COLLEGE_PASSWORD`,
   and your Gmail credentials if you use the contact email feature.

6. Start the application:

   ```powershell
   python run.py
   ```

The existing SQLite database is created at the project root as `college.db`.
Back up any existing `college.db` before replacing your old project.

## Important notes

- Existing route handlers and their page logic have been separated into route
  modules by feature.
- Existing inline HTML in route handlers is intentionally preserved to reduce
  the risk of changing page behavior during the structural refactor. It can be
  migrated into individual Jinja templates in a separate, testable pass.
- Gmail connection testing is no longer run automatically at application
  startup. Email sending code in the contact route is preserved.
- Never share or commit your real `.env` file or Gmail app password.
- Debug mode is for local development only. Disable it before deployment.


## Event audience selection

Freshers, Farewell, and the other event cards open a themed page with Junior,
Senior, and Faculty cards. Junior opens the junior registration form; Senior
opens a senior page with a senior registration link; Faculty opens the existing
faculty management page. Event registrations store their participant group.
Existing SQLite databases receive an automatic schema migration.


## Event registration setup

1. Install dependencies from the project folder:
   `pip install -r requirements.txt`
2. Copy `.env.example` to `.env`.
3. Set `GMAIL_USER` to the Gmail account used to send notifications.
4. Set `GMAIL_APP_PASSWORD` to that account's Google App Password (not the normal Gmail password).
5. Event registration emails are sent to `anavenisailaxmiprasanna@gmail.com`.
6. Start the project with `python run.py`.

The Events page lets a visitor select Junior, Senior, or Faculty. After submission,
the app saves the registration, creates a unique registration code and QR image,
and emails the details plus the QR image attachment. If Gmail sending fails,
the registration and QR are still saved/shown; check the terminal for the SMTP error.

Existing `college.db` files are migrated when the app starts. Keep a backup of your
database before the first run of this updated version.
