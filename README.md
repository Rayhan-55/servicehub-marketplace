# ServiceHub — Multi-Vendor Service Marketplace

A multi-tenant service marketplace (inspired by Sheba.xyz) with **role-based access
control** for Admin, Vendor and End-User, a searchable service catalogue, vendor and
user dashboards, and a complete checkout flow through a **mock sandbox payment gateway**.

* **Backend:** FastAPI + SQLAlchemy + PostgreSQL (JWT auth, RBAC)
* **Frontend:** React (Vite) + React Router (Context-based auth, role-protected routes)
* **Separate `backend/` and `frontend/` apps** in one repository.

---

## Quick start

### Option A — Docker (everything, including Postgres)
```bash
docker compose up --build
```
This starts Postgres, the API (auto-seeded on boot) and the React dev server.

* Frontend → http://localhost:5173
* API docs → http://localhost:8000/docs

### Option B — Run locally

**Backend** (uses SQLite by default — zero database setup):
```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python seed.py            # creates demo users, categories and services
uvicorn app.main:app --reload --port 8000
```
To use Postgres instead, copy `.env.example` to `.env` and set `DATABASE_URL`.

**Frontend:**
```bash
cd frontend
npm install
cp .env.example .env      # VITE_API_URL=http://localhost:8000
npm run dev
```

### Demo accounts (created by `seed.py`)
| Role    | Email                | Password   |
|---------|----------------------|------------|
| Admin   | admin@market.com     | admin123   |
| Vendor  | vendor1@market.com   | vendor123  |
| Vendor  | vendor2@market.com   | vendor123  |
| User    | user@market.com      | user123    |

> **Mock payment:** a card number ending in an **even** digit succeeds
> (e.g. `4242 4242 4242 4242`); an **odd** last digit fails (e.g. `…4241`).

---

## Features mapped to requirements

* **Auth & RBAC** — JWT login; three roles enforced both on the API (dependency guards)
  and in the UI (`ProtectedRoute`). Vendors/users/admins each see only what they may.
* **Profiles** — End-users browse services and view their **order history**; vendors get
  a **dashboard** to list services, edit pricing, delete, and see **received jobs**.
* **Service discovery** — searchable catalogue with **text search**, **category filter**
  and price filters.
* **Checkout** — end-user books a service → **sandbox payment** → order + transaction
  records created; success/failure reflected across user and vendor views.

---

## Entity-Relationship Diagram

```mermaid
erDiagram
    USER ||--o| VENDOR_PROFILE : "has (if vendor)"
    USER ||--o{ ORDER : places
    VENDOR_PROFILE ||--o{ SERVICE : offers
    CATEGORY ||--o{ SERVICE : groups
    SERVICE ||--o{ ORDER : "booked in"
    VENDOR_PROFILE ||--o{ ORDER : "fulfils"
    ORDER ||--o| TRANSACTION : "paid by"

    USER {
        int id PK
        string name
        string email UK
        string hashed_password
        enum role "admin|vendor|user"
    }
    VENDOR_PROFILE {
        int id PK
        int user_id FK,UK
        string business_name
    }
    CATEGORY {
        int id PK
        string name UK
        string slug UK
    }
    SERVICE {
        int id PK
        int vendor_id FK
        int category_id FK
        string title
        float price
        bool is_active
    }
    ORDER {
        int id PK
        int user_id FK
        int service_id FK
        int vendor_id FK
        float amount
        enum status "pending|paid|completed|cancelled"
    }
    TRANSACTION {
        int id PK
        int order_id FK,UK
        string reference
        string status "success|failed"
        float amount
    }
```

The `vendor_id` is denormalised onto `ORDER` so a vendor's "received jobs" query is a
single indexed lookup, and a paid `ORDER` always has exactly one `TRANSACTION`.

---

## Must Explain

### 1. "Vibe coding" engineering workflow
The build was driven with AI coding tools using a **layer-by-layer, contract-first**
prompting strategy rather than asking for the whole app at once:

1. **Data model first.** I prompted for the SQLAlchemy models and the ERD, then reviewed
   the relationships by hand before any endpoints existed — the schema is the contract
   everything else depends on.
2. **Vertical slices.** Each feature (auth → catalogue → checkout → dashboards) was
   generated and **smoke-tested** before moving on, so errors stayed local.
3. **Tight prompts with the contract attached.** When generating a router I pasted the
   relevant Pydantic schema so the AI couldn't drift on field names.

**Where the AI helped:** boilerplate (CRUD routers, Pydantic schemas, the React forms
and table components) and the CSS came out fast and mostly correct.

**Where it failed / needed manual intervention:**
- It initially suggested **`passlib` + `bcrypt 4.x`**, which throws a version-detection
  error; I pinned `bcrypt==4.0.1`.
- Generated demo emails used the `.test` TLD, which `email-validator` **rejects** as a
  reserved name — switched to real-looking domains.
- It tended to **shuffle ownership checks** (e.g. letting any vendor edit any service);
  I added explicit `vendor_id` ownership guards on update/delete.
- Frontend auth was first written with the token in component state (lost on refresh);
  I moved it into a **Context + localStorage** session so reloads persist.

### 2. Database schema linking Users, Vendors, Services & Transactions
See the ERD above. Key decisions: a vendor is a `User` with `role=vendor` **plus** a
1-to-1 `VendorProfile` (keeps auth uniform while separating business data); `Service`
belongs to a `VendorProfile` and a `Category`; an `Order` references the user, the
service **and** the vendor; each `Order` has at most one `Transaction` (`order_id` is
unique). Foreign keys enforce referential integrity end-to-end.

### 3. State management & route protection
**Backend:** every protected endpoint depends on `get_current_user` (decodes the JWT)
and, where needed, `require_roles(...)` — a dependency factory that returns 403 unless
the caller's role is allowed. Ownership is additionally checked on vendor mutations.

**Frontend:** global auth lives in a React **Context** (`auth.jsx`); the token is
persisted in `localStorage` and the session is restored on load via `/auth/me`. The
`<ProtectedRoute roles={[...]}>` wrapper redirects unauthenticated users to `/login`
and wrong-role users away from the page — mirroring the server-side RBAC so the UI and
API agree. (The frontend guard is for UX; the API remains the source of truth.)

---

## Repo layout
```
service-marketplace/
├── backend/                 # FastAPI + SQLAlchemy + Postgres
│   ├── app/
│   │   ├── main.py          # app + CORS + routers
│   │   ├── models.py        # ERD (SQLAlchemy)
│   │   ├── schemas.py       # Pydantic contracts
│   │   ├── security.py      # bcrypt + JWT
│   │   ├── deps.py          # get_current_user + require_roles (RBAC)
│   │   └── routers/         # auth, services, orders, vendor, admin
│   ├── seed.py              # demo data + credentials
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                # React (Vite)
│   ├── src/
│   │   ├── auth.jsx         # AuthContext (global state)
│   │   ├── api.js           # fetch wrapper w/ token
│   │   ├── components/      # Navbar, ProtectedRoute, ServiceCard
│   │   └── pages/           # Marketplace, Login, Register, Checkout, dashboards
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml       # db + backend + frontend
└── README.md
```

## Demo video checklist
1. Register/login as each role; show the navbar changing per role.
2. As a vendor: add a service, edit its price; show it appear in the marketplace.
3. As a user: search + filter the catalogue, open a service, checkout (success),
   then show it in **My Orders**; try an odd card to show a **failed** payment.
4. Back as the vendor: show the booking under **Received jobs**.
5. As admin: show stats, users and all orders.
6. Show a **403** when a user hits a vendor/admin route (route protection working).
