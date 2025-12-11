# Organization Management Service

A multi-tenant backend service built with **FastAPI** and **MongoDB** that supports creating and managing organizations with dynamic collection creation.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![MongoDB](https://img.shields.io/badge/MongoDB-6.0+-brightgreen.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 📋 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Project Structure](#-project-structure)
- [Setup Instructions](#-setup-instructions)
- [API Documentation](#-api-documentation)
- [Design Choices](#-design-choices)
- [Trade-offs Analysis](#-trade-offs-analysis)

---

## ✨ Features

- **Organization Management** - Full CRUD operations for organizations
- **Dynamic Collection Creation** - Automatic MongoDB collection per organization
- **JWT Authentication** - Secure admin authentication with bcrypt password hashing
- **Master Database Pattern** - Centralized metadata storage
- **Class-based Design** - Clean, modular, and maintainable code structure
- **Auto-generated API Docs** - Swagger UI and ReDoc available

---

## 🏗 Architecture

### High-Level System Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              API Consumers                                  │
│                    (Web Apps, Mobile Apps, Services)                        │
└─────────────────────────────────┬───────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         FastAPI Application                                 │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                      Authentication Layer                            │   │
│  │                  (JWT Validation, Password Hashing)                  │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                  │                                          │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                         Routes Layer                                 │   │
│  │    /org/create  │  /org/get  │  /org/update  │  /org/delete         │   │
│  │                        /admin/login                                  │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                  │                                          │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                       Services Layer                                 │   │
│  │     OrganizationService  │  AdminService  │  AuthService            │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                  │                                          │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                       Database Layer                                 │   │
│  │              DatabaseManager (Connection & Collections)              │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────┬───────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                            MongoDB Database                                 │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                    Master Database (org_management)                   │  │
│  │   ┌────────────────────┐    ┌────────────────────┐                   │  │
│  │   │   organizations    │    │      admins        │                   │  │
│  │   │  - name            │    │  - email           │                   │  │
│  │   │  - collection_name │    │  - password_hash   │                   │  │
│  │   │  - admin_id        │    │  - organization_id │                   │  │
│  │   │  - timestamps      │    │  - timestamps      │                   │  │
│  │   └────────────────────┘    └────────────────────┘                   │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                    Dynamic Organization Collections                   │  │
│  │   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                  │  │
│  │   │ org_acme    │  │ org_globex  │  │ org_...     │                  │  │
│  │   │  (tenant A) │  │  (tenant B) │  │  (tenant N) │                  │  │
│  │   └─────────────┘  └─────────────┘  └─────────────┘                  │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Authentication Flow

```
┌──────────┐          ┌──────────────┐          ┌───────────┐
│  Client  │          │   FastAPI    │          │  MongoDB  │
└────┬─────┘          └──────┬───────┘          └─────┬─────┘
     │                       │                        │
     │  POST /admin/login    │                        │
     │  {email, password}    │                        │
     │──────────────────────>│                        │
     │                       │   Find admin by email  │
     │                       │───────────────────────>│
     │                       │   Admin document       │
     │                       │<───────────────────────│
     │                       │                        │
     │                       │  Verify password       │
     │                       │  (bcrypt)              │
     │                       │                        │
     │   200 {access_token,  │                        │
     │   admin_id, org_id}   │                        │
     │<──────────────────────│                        │
     │                       │                        │
     │  DELETE /org/delete   │                        │
     │  Authorization: Bearer│                        │
     │──────────────────────>│                        │
     │                       │  Decode & validate JWT │
     │                       │  Verify admin owns org │
     │                       │───────────────────────>│
     │                       │                        │
     │   200 Success         │                        │
     │<──────────────────────│                        │
     │                       │                        │
```

---

## 📁 Project Structure

```
.
├── app/
│   ├── __init__.py              # App package init
│   ├── main.py                  # FastAPI application entry point
│   ├── config.py                # Environment configuration
│   ├── database.py              # MongoDB connection & utilities
│   ├── dependencies.py          # FastAPI dependency injection
│   │
│   ├── models/                  # Database document models
│   │   ├── __init__.py
│   │   ├── organization.py      # Organization model
│   │   └── admin.py             # Admin user model
│   │
│   ├── schemas/                 # Pydantic request/response schemas
│   │   ├── __init__.py
│   │   ├── organization.py      # Organization schemas
│   │   ├── admin.py             # Admin schemas
│   │   └── auth.py              # Authentication schemas
│   │
│   ├── services/                # Business logic layer
│   │   ├── __init__.py
│   │   ├── organization.py      # Organization service
│   │   ├── admin.py             # Admin service
│   │   └── auth.py              # Auth service (JWT, passwords)
│   │
│   └── routes/                  # API endpoint definitions
│       ├── __init__.py
│       ├── organization.py      # /org/* endpoints
│       └── admin.py             # /admin/* endpoints
│
├── docker-compose.yml           # MongoDB container setup
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment template
├── .env                         # Environment variables (local)
├── .gitignore                   # Git ignore rules
└── README.md                    # This file
```

---

## 🚀 Setup Instructions

### Prerequisites

- Python 3.9 or higher
- Docker & Docker Compose (for MongoDB)
- Git

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd <repository-folder>
```

### Step 2: Start MongoDB

```bash
docker-compose up -d
```

This starts MongoDB on `localhost:27017` with:
- Username: `root`
- Password: `password`

### Step 3: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure Environment

The `.env` file is pre-configured for the Docker MongoDB setup. For custom configuration:

```bash
cp .env.example .env
# Edit .env with your settings
```

### Step 6: Run the Application

```bash
uvicorn app.main:app --reload
```

The API will be available at:
- **API**: http://localhost:8000
- **Swagger Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 📖 API Documentation

### Endpoints Overview

| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| POST | `/org/create` | No | Create new organization |
| GET | `/org/get` | No | Get organization by name |
| PUT | `/org/update` | No | Update organization |
| DELETE | `/org/delete` | **Yes** | Delete organization |
| POST | `/admin/login` | No | Admin login, get JWT |

---

### 1. Create Organization

**POST** `/org/create`

Creates a new organization with an admin user and dynamic MongoDB collection.

**Request Body:**
```json
{
  "organization_name": "Acme Corp",
  "email": "admin@acme.com",
  "password": "securepassword123"
}
```

**Response (201 Created):**
```json
{
  "message": "Organization 'Acme Corp' created successfully",
  "success": true,
  "data": {
    "organization_id": "674f1234abcd5678ef901234",
    "organization_name": "Acme Corp",
    "collection_name": "org_acme_corp",
    "admin_id": "674f5678abcd1234ef905678",
    "admin_email": "admin@acme.com",
    "created_at": "2024-12-11T07:00:00"
  }
}
```

---

### 2. Get Organization

**GET** `/org/get?organization_name=Acme Corp`

Fetches organization details by name.

**Response (200 OK):**
```json
{
  "id": "674f1234abcd5678ef901234",
  "name": "Acme Corp",
  "collection_name": "org_acme_corp",
  "admin_email": "admin@acme.com",
  "created_at": "2024-12-11T07:00:00",
  "updated_at": "2024-12-11T07:00:00"
}
```

---

### 3. Update Organization

**PUT** `/org/update`

Updates organization. If name changes, creates new collection and syncs data.

**Request Body:**
```json
{
  "organization_name": "Acme Corp",
  "new_organization_name": "Acme Industries",
  "email": "newadmin@acme.com",
  "password": "newpassword123"
}
```

**Response (200 OK):**
```json
{
  "message": "Organization 'Acme Industries' updated successfully",
  "success": true,
  "data": {
    "organization_id": "674f1234abcd5678ef901234",
    "organization_name": "Acme Industries",
    "collection_name": "org_acme_industries",
    "documents_synced": 1,
    "updated_at": "2024-12-11T08:00:00"
  }
}
```

---

### 4. Admin Login

**POST** `/admin/login`

Authenticates admin and returns JWT token.

**Request Body:**
```json
{
  "email": "admin@acme.com",
  "password": "securepassword123"
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "admin_id": "674f5678abcd1234ef905678",
  "organization_id": "674f1234abcd5678ef901234",
  "organization_name": "Acme Corp"
}
```

---

### 5. Delete Organization

**DELETE** `/org/delete`

Deletes organization. **Requires JWT authentication** from the organization's admin.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "organization_name": "Acme Corp"
}
```

**Response (200 OK):**
```json
{
  "message": "Organization 'Acme Corp' deleted successfully",
  "success": true,
  "data": {
    "deleted_organization": "Acme Corp",
    "deleted_by": "admin@acme.com"
  }
}
```

---

## 🎨 Design Choices

### 1. Class-Based Service Architecture

The application follows a layered architecture pattern:

- **Routes Layer**: Handles HTTP requests/responses, validation
- **Services Layer**: Contains business logic, isolated from HTTP concerns
- **Models Layer**: Database document representations
- **Schemas Layer**: API request/response validation with Pydantic

**Benefits:**
- Clear separation of concerns
- Easy to test each layer independently
- Simple to extend or modify functionality

### 2. Async MongoDB with Motor

Using `motor` (async MongoDB driver) instead of `pymongo`:

- Matches FastAPI's async nature
- Non-blocking I/O for better performance under load
- Efficient connection pooling

### 3. Dynamic Collection Creation

Each organization gets its own MongoDB collection (`org_<name>`):

- **Data Isolation**: Tenant data is physically separated
- **Performance**: Indexes are per-collection
- **Operations**: Easy to backup, restore, or migrate per tenant
- **Scalability**: Can shard individual collections if needed

### 4. Master Database Pattern

Centralized `organizations` and `admins` collections store metadata:

- Single source of truth for tenant lookup
- Efficient organization discovery
- Simplified admin management

### 5. JWT Authentication

Using JSON Web Tokens for stateless authentication:

- No server-side session storage needed
- Token contains admin and organization context
- Easy to scale horizontally

---

## ⚖️ Trade-offs Analysis

### Is This a Good Architecture?

**For Small to Medium Scale (< 10,000 organizations): YES ✅**

This architecture works well because:
- Simple to implement and maintain
- MongoDB handles collection-per-tenant efficiently
- Sufficient isolation for most use cases

**For Large Scale (> 10,000 organizations): CONSIDER ALTERNATIVES ⚠️**

### Trade-offs with Current Design

| Aspect | Advantage | Trade-off |
|--------|-----------|-----------|
| **Collection per Org** | Good isolation, easy operations | Many collections in one DB, shared resources |
| **Single Database** | Simple queries, single connection | Resource contention at scale |
| **Master DB Pattern** | Easy tenant lookup | Additional query for tenant resolution |
| **JWT Auth** | Stateless, scalable | Token size, can't revoke easily |

### Alternative Designs (Better for Scale)

#### Option 1: Database-per-Tenant
```
MongoDB Cluster
├── org_acme_db/        (Separate database per org)
│   ├── users
│   ├── data
│   └── settings
├── org_globex_db/
│   └── ...
└── master_db/
    ├── organizations
    └── admins
```
**Pros:** Complete isolation, dedicated resources
**Cons:** More operational overhead, connection management

#### Option 2: Row-Level Multi-tenancy
```
Single Database
├── users           (all orgs, filtered by org_id)
├── data            (all orgs, filtered by org_id)
└── settings        (all orgs, filtered by org_id)
```
**Pros:** Simpler management, fewer resources
**Cons:** Less isolation, complex queries, index overhead

#### Option 3: Hybrid Approach
- Small tenants: Share collections with row-level filtering
- Large tenants: Get dedicated databases
- Auto-promote based on usage thresholds

### Recommendations for Production

1. **Add Rate Limiting**: Prevent abuse per organization
2. **Implement Caching**: Redis for frequently accessed metadata
3. **Add Monitoring**: Track per-tenant resource usage
4. **Consider Sharding**: For collections that grow large
5. **Implement Soft Delete**: For recovery and audit trails
6. **Add Refresh Tokens**: For better JWT security

---

## 📜 License

MIT License - feel free to use this project as you see fit.

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
