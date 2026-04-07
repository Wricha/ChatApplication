# ChatApplication

A real-time chat backend built with **FastAPI**, **PostgreSQL**, **WebSockets**, and **JWT-based Role-Based Access Control (RBAC)**. Includes an admin dashboard powered by SQLAdmin and analytics endpoints with CSV export.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [API Endpoints](#api-endpoints)
- [WebSocket Chat](#websocket-chat)
- [Admin Dashboard](#admin-dashboard)
- [Database Models](#database-models)

---

## Features

- **JWT Authentication** — Signup/login with HS256-signed tokens
- **Role-Based Access Control** — `admin` and `user` roles with route-level enforcement
- **Real-time WebSocket Chat** — Per-room broadcast with JWT-secured connections
- **PostgreSQL Persistence** — All messages stored via SQLAlchemy ORM
- **Admin Analytics** — Messages per room, user activity, optional date filters
- **CSV Export** — Download analytics data as CSV files
- **SQLAdmin Dashboard** — Web-based model management at `/admin`
- **Bcrypt Password Hashing** — Secure credential storage via passlib

---

## Tech Stack

| Layer | Technology |
|---|---|
| Web Framework | FastAPI |
| ASGI Server | Uvicorn |
| Database | PostgreSQL |
| ORM | SQLAlchemy 2.0 |
| Auth | python-jose (JWT) + passlib (bcrypt) |
| WebSockets | websockets 16.0 |
| Admin UI | SQLAdmin 0.24 |
| Validation | Pydantic v2 |

---

## 📁 Project Structure

```
ChatApplication/
├── main.py                  
├── requirements.txt         
├── .env.example             
│
├── core/
│   ├── database.py          
│   └── dependencies.py      
│
├── models/
│   ├── user.py              
│   └── room.py              
│   └── message.py              

├── endpoints/             
│   ├── analytics/
│       ├── analytics.py
│   ├── auth/
│       ├── auth.py
│   ├── chat/
│       ├── chat.py

├── schemas/                 
│   └── message.py
│   ├── user.py             
│   └── room.py                      
│
├── routers/
│   ├── auth.py             
│   ├── chat.py              
│   └── analytics.py        
│
├── services/                # Business logic services
│   └── admin_auth.py
│   ├── analytics.py              
│   └── auth.py              
│   └── websocket_manager.py 
│
└── admin/
    └── __init__.py          # SQLAdmin setup with AdminAuth backend
```

---

## Getting Started

### Prerequisites

- Python 
- A Neon account 

### 1. Clone the repository

```bash
git clone https://github.com/Wricha/ChatApplication.git
cd ChatApplication
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` with your values (see [Environment Variables](#environment-variables) below).

### 5. Set up your Neon database

1. Go to [neon.tech](https://neon.tech) and create a free account
2. Create a new **Project** (e.g. `chat-app`)
3. Neon automatically creates a default database — navigate to your project dashboard
4. Click **Connection Details** and copy the connection string. It looks like:
 
```
postgresql://username:password@ep-xxx-xxx.us-east-2.aws.neon.tech/neondb?sslmode=require
```
5. Paste it as your `DATABASE_URL` in `.env`
 

### 6. Run the server

```bash
uvicorn main:app --reload
```

The API is now live at **http://localhost:8000**

- Interactive docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Admin dashboard: http://localhost:8000/admin

---

## 🔧 Environment Variables

Copy `.env.example` to `.env` and fill in the values:

```env
SECRET_KEY=your_super_secret_key_minimum_32_characters
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
DATABASE_URL=postgresql://postgres:password@localhost:5432/chatdb
```

| Variable | Description |
|---|---|
| `SECRET_KEY` | Secret used to sign JWT tokens |
| `ALGORITHM` | JWT signing algorithm (use `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token lifetime in minutes |
| `DATABASE_URL` | PostgreSQL connection string |

---

## 📡 API Endpoints

### Authentication — `/auth`

| Method | Endpoint | Auth Required | Description |
|---|---|---|---|
| `POST` | `/auth/signup` | No | Register a new user |
| `POST` | `/auth/login` | No | Login and receive a JWT token |

**Signup request body:**
```json
{
  "username": "alice",
  "password": "secret123",
  "role": "user"
}
```

**Login request body:**
```json
{
  "username": "alice",
  "password": "secret123"
}
```

**Login response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "role": "user"
}
```

---

### Rooms — `/rooms`

| Method | Endpoint | Auth Required | Description |
|---|---|---|---|
| `POST` | `/rooms` | Admin only | Create a new chat room |
| `GET` | `/rooms` | Any user | List all rooms |
| `GET` | `/rooms/{room_id}` | Any user | Get room details |
| `DELETE` | `/rooms/{room_id}` | Admin only | Delete a room |

**Create room request body:**
```json
{
  "name": "general",
  "description": "General discussion room"
}
```

---

### Messages — `/rooms/{room_id}/messages`

| Method | Endpoint | Auth Required | Description |
|---|---|---|---|
| `GET` | `/rooms/{room_id}/messages` | Any user | Fetch paginated message history |

**Query parameters:**

| Param | Type | Description |
|---|---|---|
| `cursor` | integer | Last seen message ID — returns messages older than this |
| `limit` | integer | Number of messages to return (1–100, default 20) |

**Example:** `GET /rooms/1/messages?cursor=50&limit=20`

---

### Admin Analytics — `/admin/analytics`

All analytics endpoints require **admin role**.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/admin/analytics/messages-per-room` | Message count per room |
| `GET` | `/admin/analytics/user-activity` | Messages sent and rooms joined per user |
| `GET` | `/admin/analytics/users` | List all registered users |
| `GET` | `/admin/analytics/export/messages-per-room.csv` | CSV export of room message counts |
| `GET` | `/admin/analytics/export/user-activity.csv` | CSV export of user activity |

**Optional date filter query params (on all analytics endpoints):**

| Param | Example | Description |
|---|---|---|
| `date_from` | `2025-01-01T00:00:00` | Filter activity from this datetime |
| `date_to` | `2025-12-31T23:59:59` | Filter activity up to this datetime |

---

## WebSocket Chat

### Endpoint

```
ws://localhost:8000/ws/{room_id}?token=<JWT>
```

The JWT token is passed as a query parameter because browser WebSocket APIs do not support custom headers.

### Connection lifecycle

1. **Connect** — Token is decoded and verified. Invalid tokens receive close code `4001`.
2. **History** — The last 20 messages are sent immediately as a `history_batch` event.
3. **System notice** — All room members are notified that a new user joined.
4. **Messaging** — Send JSON `{"content": "Hello!"}`. Messages are persisted to PostgreSQL and broadcast to all connected clients in the room.
5. **Disconnect** — Room members are notified and the connection is removed from the registry.

### Message types

| Type | Direction | Description |
|---|---|---|
| `history_batch` | Server → Client | Initial load of recent messages |
| `message` | Server → Client | A new chat message broadcast to the room |
| `system` | Server → Client | Join/leave notifications |

### Sending a message (client → server)

```json
{ "content": "Hello everyone!" }
```

### Receiving a message (server → client)

```json
{
  "type": "message",
  "id": 42,
  "content": "Hello everyone!",
  "room_id": 1,
  "sender_id": 3,
  "sender_username": "alice",
  "created_at": "2025-04-07T10:30:00+00:00"
}
```

---

## Admin Dashboard

The SQLAdmin dashboard is available at **http://localhost:8000/admin**.

To log in, paste your **admin JWT token** into the token field on the login screen.

From the dashboard you can view, search, sort, and delete records for:
- **Users** — view all accounts, roles, and creation dates
- **Rooms** — manage chat rooms
- **Messages** — inspect all messages across all rooms

> Only users with `role: admin` can access the dashboard.

---

## Using Swagger UI

All REST endpoints can be tested interactively at http://localhost:8000/docs.

1. Click **Authorize** (top right)
2. Paste your JWT token (without the `Bearer ` prefix)
3. Execute any endpoint directly from the browser

---


## Database Models

### User

| Column | Type | Notes |
|---|---|---|
| `id` | Integer PK | Auto-increment |
| `username` | String(50) | Unique, indexed |
| `email` | String(120) | Unique, indexed |
| `hashed_password` | String(255) | bcrypt hash |
| `role` | Enum | `admin` or `user` |
| `created_at` | DateTime(tz) | UTC timestamp |

### Room

| Column | Type | Notes |
|---|---|---|
| `id` | Integer PK | Auto-increment |
| `name` | String(100) | Unique |
| `description` | String(255) | Optional |
| `created_at` | DateTime(tz) | UTC timestamp |

### Message

| Column | Type | Notes |
|---|---|---|
| `id` | Integer PK | Auto-increment |
| `content` | Text | Message body |
| `room_id` | FK → Room | Cascade delete |
| `sender_id` | FK → User | SET NULL on user delete |
| `created_at` | DateTime(tz) | UTC, indexed |

Composite index on `(room_id, id)` enables efficient cursor-based pagination.


