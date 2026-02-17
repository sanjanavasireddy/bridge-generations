# Backend - FastAPI

The backend is a Python FastAPI application that provides the REST API for BridgeGenerations.

## Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI app entry point, lifespan events, route mounting
│   ├── config.py            # App settings loaded from environment variables
│   ├── database.py          # SQLAlchemy engine and session management
│   ├── middleware/
│   │   └── auth.py          # JWT authentication middleware and dependencies
│   ├── models/              # SQLAlchemy ORM models
│   │   ├── user.py          # User model (elderly, child, volunteer, admin roles)
│   │   ├── organization.py  # Organization model (old-age homes, orphanages)
│   │   ├── letter.py        # Letter model with moderation status
│   │   ├── match.py         # Match model pairing organizations
│   │   ├── campaign.py      # Themed campaign model (festivals, events)
│   │   ├── donation.py      # Donation tracking model
│   │   └── audit.py         # Audit log for accountability
│   ├── schemas/             # Pydantic request/response schemas
│   │   ├── auth.py          # Login, token, and registration schemas
│   │   ├── user.py          # User CRUD schemas
│   │   ├── letter.py        # Letter create/read schemas
│   │   └── organization.py  # Organization schemas
│   ├── routers/             # API route handlers
│   │   ├── auth.py          # POST /api/auth/login, /api/auth/register
│   │   ├── users.py         # GET/PUT /api/users/*
│   │   ├── organizations.py # CRUD /api/organizations/*
│   │   ├── letters.py       # CRUD /api/letters/*, inbox, sent
│   │   ├── matches.py       # GET/POST /api/matches/*
│   │   ├── campaigns.py     # CRUD /api/campaigns/*
│   │   └── moderation.py    # GET/POST /api/moderation/* (admin only)
│   ├── services/            # Business logic layer (planned)
│   └── utils/
│       └── security.py      # Password hashing, JWT token creation/verification
├── migrations/              # Database migrations (Alembic, planned)
├── tests/                   # Test suite (planned)
└── requirements.txt         # Python dependencies
```

## Running Locally

```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start dev server with hot reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Documentation

When running locally with `DEBUG=true`, interactive API docs are available at:
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## Key Design Decisions

- **SQLite for development**, PostgreSQL for production (configurable via `DATABASE_URL`)
- **JWT authentication** with access and refresh tokens
- **Content moderation pipeline**: letters go through `draft -> pending_review -> approved/rejected` states
- **Role-based access**: admin, volunteer, elderly, child — enforced at the middleware level
- **Frontend serving**: In production, the backend also serves the React build as static files
