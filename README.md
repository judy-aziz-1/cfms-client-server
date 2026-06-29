# 📁 CFMS — Central File Management System

> A full-stack Client-Server file management system built with FastAPI and vanilla JavaScript.

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Python](https://img.shields.io/badge/Python-3.11-green)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-teal)
![SQLite](https://img.shields.io/badge/Database-SQLite-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [API Endpoints](#api-endpoints)
- [Security](#security)
- [Team](#team)
- [Milestones](#milestones)

---

## 🧭 Overview

CFMS is a centralized file management system based on a **Client-Server architecture**.
It allows users to upload, download, share, and manage files securely through a web
interface. The system supports role-based access control with separate views for
regular users and administrators.

**Key Features:**
- 🔐 Secure authentication with JWT tokens + bcrypt password hashing
- 📂 File upload, download, delete, rename, and folder organization
- 🔗 File sharing via secure random tokens with configurable expiry
- 👥 User management with role-based access (admin / user)
- ✏️ User profile editing (name and password)
- 📊 Real-time storage usage tracking per user
- 🕐 Full activity logging (upload, download, share, delete, login)
- ⚙️ Admin panel with system-wide stats, user ban/unban, file oversight
- 🛡️ File size validation (50MB limit) and filename sanitization
- 🚦 Login rate limiting (5 attempts/minute per IP)
- 📄 Pagination on all list endpoints

---

## 🛠 Tech Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Backend** | Python 3.11 + FastAPI 0.115 | REST API server |
| **Frontend** | HTML5 + CSS3 + JavaScript | User interface |
| **Database** | SQLite + SQLAlchemy 2.0 | Data storage |
| **Auth** | JWT Tokens + bcrypt (passlib) | Security |
| **Rate Limiting** | slowapi | Brute-force protection |
| **Docs** | Swagger UI (auto-generated) | API documentation |
| **Server** | Uvicorn (ASGI) | Async server |

---

## 📁 Project Structure

```
cfms-client-server/
│
├── server/
│   ├── app/
│   │   ├── main.py              # App entry point, CORS, router registration
│   │   ├── config.py            # Central config — paths, env vars
│   │   ├── database.py          # SQLite connection & SQLAlchemy session
│   │   ├── routers/
│   │   │   ├── auth.py          # Register, Login, JWT, rate limiting
│   │   │   ├── files.py         # Upload, Download, Delete, Rename, Share, Folders
│   │   │   └── users.py         # Profile edit, Admin: list, ban, stats
│   │   ├── models/
│   │   │   ├── user.py          # User table
│   │   │   └── file.py          # File + ActivityLog tables
│   │   ├── schemas/
│   │   │   └── __init__.py      # Pydantic schemas + validation
│   │   └── utils/
│   │       ├── security.py      # bcrypt + JWT
│   │       └── limiter.py       # slowapi rate limiter
│   ├── storage/                 # Uploaded files (gitignored)
│   ├── .env                     # Secret config (gitignored)
│   ├── .env.example             # Template for env setup
│   └── requirements.txt
│
├── client/
│   ├── pages/
│   │   ├── login.html           # Login & register
│   │   ├── dashboard.html       # File explorer
│   │   └── admin.html           # Admin panel
│   ├── css/
│   │   ├── style.css
│   │   ├── login.css
│   │   ├── dashboard.css
│   │   └── admin.css
│   ├── js/
│   │   ├── auth.js              # Auth guard, login, register, session
│   │   ├── dashboard.js         # File management UI
│   │   ├── admin.js             # Admin panel UI
│   │   ├── api.js               # Central fetch wrapper
│   │   └── files.js             # Shared file utilities
│   └── assets/
│
└── docs/
    └── CFMS_Project_Description.docx
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.11
- A modern web browser (Chrome, Firefox, Edge)
- VS Code with Live Server extension

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd cfms-client-server
```

### 2. Set up environment variables

```bash
cd server
cp .env.example .env
```

Open `server/.env` and fill in your values:

```
JWT_SECRET=your-long-random-secret-here
BASE_URL=http://localhost:8000
FRONTEND_ORIGIN=http://localhost:5500
```

Generate a secure JWT secret with:

```bash
py -3.11 -c "import secrets; print(secrets.token_urlsafe(64))"
```

### 3. Install dependencies

```bash
cd server
py -3.11 -m pip install -r requirements.txt
```

### 4. Start the backend

```bash
cd server
py -3.11 -m uvicorn app.main:app --reload
```

API running at: `http://localhost:8000`  
Swagger docs at: `http://localhost:8000/docs`

### 5. Start the frontend

1. Open the `client/` folder in VS Code
2. Right-click `client/pages/login.html`
3. Select **"Open with Live Server"**

Frontend at: `http://127.0.0.1:5500/pages/login.html`

### 6. First-time setup

The **first user to register becomes admin automatically**. Use:

```
Name:     Admin User
Email:    admin@cfms.com
Password: (your choice, min 8 chars)
```

---

## 🔑 Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `JWT_SECRET` | ✅ Yes | — | Secret key for signing JWT tokens. Must be long and random. |
| `BASE_URL` | ❌ No | `http://localhost:8000` | Base URL of the backend server. Used in share links. |
| `FRONTEND_ORIGIN` | ❌ No | `http://localhost:5500` | Frontend origin for CORS. |

> ⚠️ Never commit your `.env` file. It is gitignored by default.

---

## 🔌 API Endpoints

### Auth
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `POST` | `/api/auth/register` | Register a new user | ❌ |
| `POST` | `/api/auth/login` | Login — rate limited 5/min | ❌ |
| `GET`  | `/api/auth/me` | Get current user | ✅ |

### Files
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `GET`    | `/api/files/` | List files (paginated) | ✅ |
| `POST`   | `/api/files/upload` | Upload files (max 50MB each) | ✅ |
| `POST`   | `/api/files/folder` | Create a folder | ✅ |
| `GET`    | `/api/files/{id}/download` | Download a file | ✅ |
| `PATCH`  | `/api/files/{id}` | Rename a file | ✅ |
| `DELETE` | `/api/files/{id}` | Delete a file | ✅ |
| `POST`   | `/api/files/{id}/share` | Generate share link (with expiry) | ✅ |
| `PATCH`  | `/api/files/{id}/unshare` | Revoke share link | ✅ |
| `GET`    | `/api/files/shared/{token}` | Access shared file | ❌ |

### Users & Admin
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `GET`    | `/api/users/me` | Get profile | ✅ |
| `PATCH`  | `/api/users/me` | Edit name or password | ✅ |
| `GET`    | `/api/users/admin/users` | List all users (paginated) | ✅ Admin |
| `PATCH`  | `/api/users/admin/users/{id}` | Update user role/status | ✅ Admin |
| `POST`   | `/api/users/admin/users/{id}/ban` | Toggle ban/unban | ✅ Admin |
| `GET`    | `/api/users/admin/files` | List all files | ✅ Admin |
| `DELETE` | `/api/users/admin/files/{id}` | Delete any file | ✅ Admin |
| `GET`    | `/api/users/admin/activity` | Activity log | ✅ Admin |
| `GET`    | `/api/users/admin/stats` | System stats | ✅ Admin |

---

## 🔒 Security

- Passwords hashed with **bcrypt** — never stored as plain text
- JWT tokens signed with a secret loaded from environment variables
- Login **rate limited** to 5 attempts per minute per IP
- File downloads use `fetch + Blob` — token never exposed in URL
- Filenames sanitized with `os.path.basename()` — path traversal prevented
- Share links use **cryptographically secure random tokens** (`secrets.token_urlsafe`)
- Share links have **configurable expiry** (default 7 days) enforced server-side
- CORS restricted to configured frontend origin only
- Banned users blocked at the server level on every request

---

## 👥 Team

| Member | Role | Responsibilities |
|--------|------|-----------------|
| **Judy Aziz + Hussein Fateh** | Backend Developer | FastAPI server, REST API, Database design |
| **Judy Aziz** | Frontend Developer | HTML/CSS/JS, UI/UX, Dashboard, Admin panel |
| **Judy Aziz + Batoul Hamdan** | Auth & Security | JWT, bcrypt, rate limiting, security hardening |

---

## 📅 Milestones

| Date | Milestone | Status |
|------|-----------|--------|
| April 30, 2026 | Project description + GitHub repo setup | ✅ Done |
| May 7, 2026 | Full frontend + backend + API integration | ✅ Done |
| May 10, 2026 | Final documentation + code upload | ✅ Done |
| May 25, 2026 | 75% complete | ✅ Done ahead of schedule |
| June 5, 2026 | 100% complete — initial delivery | ✅ Done |
| June 20, 2026 | Security hardening + feature improvements | ✅ Done |

### ✅ Feature Progress

- [x] JWT authentication + bcrypt password hashing
- [x] File upload, download, delete, rename
- [x] Folder creation and organization
- [x] File sharing with expiry and revocation
- [x] Role-based access control (admin / user)
- [x] User profile editing
- [x] Activity logging
- [x] Admin panel (stats, user management, file oversight)
- [x] Login rate limiting
- [x] Pagination on all list endpoints
- [x] Environment variable configuration
- [x] Full API documentation (Swagger UI)

---

*Network Programming Applications — ITE Program — 2026*