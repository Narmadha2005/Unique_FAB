# Unique Fabricators — Smart Company Portal

A full-stack corporate web application built with **Python 3.12**, **Flask**, and **SQLite** for **Unique Fabricators** ([uniquefabricators.in](https://uniquefabricators.in/)).

## Features

- **Corporate Branding**: Designed around Unique Fabricators' official color palette (`#087BC1`, `#172D5C`, `#00A9E8`, `#FFFFFF`, `#F4F7FA`).
- **Secure Authentication**: Registration, login, Remember Me session persistence, password visibility toggles, CSRF protection (`Flask-WTF`), and `Werkzeug` password hashing.
- **Protected Routes**: `/home`, `/dashboard`, and `/profile` require an active authenticated session.
- **SQLite Persistence**: Stores user accounts in `uniquefabricators.db` with case-insensitive unique email enforcement and parameterized queries.
- **Company Portal Dashboard**: Presents company overview, the 6 official services, representative industrial fabrication gallery, expertise pillars, and authenticated user account details.
- **Account Management**: Update display name and change password with current-password verification on `/profile`.

## Project Structure

```text
unique_fabricators/
├── app.py
├── config.py
├── database.py
├── requirements.txt
├── uniquefabricators.db
├── .env.example
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── forgot_password.html
│   ├── home.html
│   └── profile.html
├── static/
│   ├── css/style.css
│   ├── js/script.js
│   └── images/
│       ├── company_logo.png
│       ├── factory.jpg
│       ├── gallery_structure.jpg
│       ├── gallery_welding.jpg
│       └── gallery_warehouse.jpg
└── README.md
```

## Setup & Run (Windows PowerShell)

```powershell
cd "c:\Users\ADMN\Desktop\Unique Fabrications\unique_fabricators"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python database.py
python app.py
```

Open your browser at: `http://127.0.0.1:5000`

### Environment Variables

Copy `.env.example` to `.env` for custom configuration:

- `SECRET_KEY`: Random secret used for Flask sessions and CSRF tokens (if omitted locally, a random key is auto-generated into `instance/.secret_key`).
- `SESSION_COOKIE_SECURE`: Set to `true` when serving over HTTPS in production.
- `SESSION_LIFETIME_DAYS`: Duration for Remember Me sessions (default: `7`).
- `DATABASE_PATH`: Optional custom path for the SQLite database.

## Routes

| Route | Auth Required | Purpose |
| --- | --- | --- |
| `/` | No | Redirects to `/dashboard` (if signed in) or `/login` |
| `/login` | No | Corporate login page with validation and Remember Me |
| `/register` | No | New account registration stored in SQLite |
| `/forgot-password` | No | Support contact details for account recovery |
| `/home` | Yes | Company portal dashboard |
| `/dashboard` | Yes | Company portal dashboard |
| `/profile` | Yes | View account metadata, update name, change password |
| `/logout` | No | Clears active session and redirects to `/login` |
