# Secure Notes API

A Django REST backend providing JWT authentication, encrypted note storage, and role-based access control (RBAC) for secure note sharing.

---

# Features

* JWT authentication (access + refresh tokens)
* Custom user model
* Encrypted note content stored at rest (Fernet encryption)
* Role-based access control (owner / editor / viewer)
* Per-object permission enforcement
* Share and revoke note access
* Clean RESTful API design
* Email-based sharing (no internal ID exposure)

---

# Tech Stack

* Python 3.x
* Django
* Django REST Framework
* djangorestframework-simplejwt
* Cryptography (Fernet)
* SQLite (default) — easily switchable to PostgreSQL

---

# Architecture Overview

## Apps

**users**

* Custom User model
* Authentication endpoints
* Profile endpoint

**notes**

* Note model (encrypted content storage)
* NotePermission model (RBAC mapping)
* Object-level permission enforcement
* Share and revoke logic

---

## Core Models

### User

Custom user model extending Django’s AbstractUser.

### Note

* `title`
* `encrypted_content`
* `created_at`
* `updated_at`

Content is encrypted before saving and decrypted only when returned via API.

### NotePermission

Defines access control per note:

* `owner`
* `editor`
* `viewer`

Implements many-to-many relationship between Users and Notes.

---

## Encryption Strategy

* Symmetric encryption using Fernet
* Content encrypted before database storage
* Only decrypted in serializer layer for authorized users
* Encryption key stored securely via environment variable

---

# Authentication Flow

1. Register user
2. Login to receive:

   * Access token
   * Refresh token
3. Include access token in headers:

```
Authorization: Bearer <access_token>
```

4. Access protected note endpoints

All note endpoints require authentication.

---

# API Endpoints

## Authentication

* `POST /api/users/register/`
* `POST /api/users/login/`
* `GET /api/users/profile/`

---

## Notes

* `POST /api/notes/` — Create note
* `GET /api/notes/` — List accessible notes
* `GET /api/notes/<id>/` — Retrieve note
* `PUT /api/notes/<id>/update/` — Update note
* `DELETE /api/notes/<id>/delete/` — Delete note
* `POST /api/notes/<id>/share/` — Share note (owner only)
* `DELETE /api/notes/<id>/revoke/` — Revoke access (owner only)
* `GET /api/notes/<id>/permissions/` — View note permissions (owner only)

---

# Access Control Rules

| Role   | View | Edit | Delete | Share |
| ------ | ---- | ---- | ------ | ----- |
| Owner  | ✓    | ✓    | ✓      | ✓     |
| Editor | ✓    | ✓    | ✗      | ✗     |
| Viewer | ✓    | ✗    | ✗      | ✗     |

Object-level checks ensure users can only access notes they have permission for.

---

# Database Design

* Users and Notes linked via `NotePermission`
* Many-to-many relationship implemented explicitly
* Encrypted content stored as ciphertext
* No internal user IDs exposed in public API for sharing

---

# Setup Instructions

## 1. Clone Repository

```bash
git clone https://github.com/arunimasingh26/secure-notes.git
cd secure-notes
```

## 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate   # Mac/Linux
venv\Scripts\activate      # Windows
```

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## 4. Set Environment Variables

Create a `.env` file:

```
SECRET_KEY=your_django_secret_key
ENCRYPTION_KEY=your_fernet_key
```

Generate Fernet key:

```python
from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())
```

---

## 5. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

---

## 6. Start Development Server

```bash
python manage.py runserver
```

---

# Security Considerations

* Encrypted storage of note content at rest
* JWT-based stateless authentication
* Object-level permission enforcement
* Owner-restricted sharing and revocation
* No exposure of internal database identifiers in sharing endpoints
* Role-based access separation

---

# Future Improvements

* Pagination and search
* API documentation (Swagger / OpenAPI)
* Audit logging for permission changes
* Rate limiting
* Dockerization
* Deployment configuration (Gunicorn + Nginx)
* CI/CD integration