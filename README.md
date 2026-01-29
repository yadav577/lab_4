# lab_

This workspace contains small database demo scripts.

Files:
- `mongodb_lab.py` — MongoDB demo (requires `mongod` running locally)
- `sqlalchemy_lab.py` — SQLite + SQLAlchemy demo (`data.db` created in workspace)

Quick start (PowerShell):
1. `. .\.venv\Scripts\Activate.ps1`
2. `python sqlalchemy_lab.py` or `python mongodb_lab.py`

Troubleshooting:
- If the terminal shows encoding issues, run: `setx PYTHONIOENCODING utf-8` and restart the shell.
- Ensure MongoDB is running locally before using `mongodb_lab.py`.
