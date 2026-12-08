# CRED BRIDGE ⚡

> *"Turn gig income into trusted financial evidence."*

CredBridge is a production-quality financial verification platform designed for gig economy workers (Uber, Swiggy, Zomato, Urban Company, Blinkit, Zepto, etc.). It converts fragmented digital earnings into standardized, mathematically reconciled **Verified Gig Income Reports**, financial analytics, and verifiable proof for lender underwriting support.

---

## 🚀 Key Features & Capabilities

- **Passwordless DigiLocker Authentication**: Pre-configured Demo Mode featuring 10 realistic synthetic Indian gig worker profiles with verified KYC and transaction histories.
- **Simplified Worker Portal**: Clean, focused interface with strictly 5 navigation destinations:
  `Dashboard`, `Generate Report`, `Reports`, `Profile`, `Settings`, `Logout`.
- **Master "Choose All Banks" Selector**: Dynamic multi-account selection with real-time derived state synchronization.
- **Fixed 12-Month Calendar Analysis**: Analyzes exactly 12 calendar months of cashflow data, separating gig platform payouts from personal UPI transfers and operating expenses.
- **Single Source of Truth & Mathematical Reconciliation**:
  - $\sum \text{Verified Sources} = \text{Total Verified Income}$
  - $\sum 12 \text{ Monthly Breakdowns} = \text{Total Verified Income}$
  - $\text{Average Monthly Income} = \frac{\text{Total Verified Income}}{12}$
  - Enforced server-side through `ReportValidator` prior to persistence and PDF rendering.
- **Standardized Verified Gig Income Report (PDF)**:
  - **Indian Currency Standards**: Formatted in Indian Rupee notation (`₹`, Lakhs, e.g. `₹2,57,100`).
  - **Authoritative IST Timestamps**: Unified timestamping (`DD MMM YYYY • HH:MM AM/PM IST`).
  - **TrueType Font Rendering**: Native typography avoiding standard PostScript glyph limitations.
  - **Verified Income Sources & 12-Month Breakdown Tables**: Itemized tabular evidence with totals.
  - **Report Authenticity**: Verifiable QR code, Report ID (`CBR-2026-XXXXXXXX`), and `Digitally Verifiable` issuer stamp.
  - **NumberedCanvas Running Footer**: Two-pass footer (`CredBridge | Verified Gig Income Report • Report ID: CBR-2026-XXXXXXXX • Page X of Y`).
- **Lender Portal & What-If Cashflow Simulator**: Allows financial institutions to stress-test applicant cashflow under hypothetical income/expense variations deterministically.
- **Admin Audit Trail & Metrics**: Comprehensive system monitoring and immutable security audit logs.

---

## 🛠️ Technology Stack

- **Frontend**: React 18, Vite, TypeScript, Tailwind CSS, Lucide Icons, Recharts, React Router v6, Axios (Port 5173).
- **Backend**: Python 3.11+, FastAPI, Uvicorn (Port 8001), SQLAlchemy 2.0 ORM, Alembic (19 model files / 18 relational tables + enums), Pydantic v2, PostgreSQL / SQLite.
- **PDF Engine**: ReportLab with TrueType font detection, NumberedCanvas, Ed25519 signing (`cryptography`), and dynamic QR generation (`qrcode`).
- **Testing**: Pytest automated test suite (77 / 77 passing tests: 49 backend + 28 intelligence).
- **DevOps**: Docker, Docker Compose, 1-Click Launch Script (`run.bat`).

---

## 📂 Monorepo Structure

```text
SSIT / CredBridge (`credbridge/`)
├── backend/                  # FastAPI REST API + SQLAlchemy ORM (Port 8001)
│   ├── alembic/              # Database migrations covering all 18 table models
│   ├── app/
│   │   ├── api/v1/           # REST route handlers (/auth, /reports, /financial/accounts, etc.)
│   │   ├── models/           # 19 model files (18 SQLAlchemy ORM tables + enums)
│   │   ├── providers/        # Simulated DigiLocker & Mock AA providers (Demo Mode)
│   │   ├── services/         # Business logic, PDF rendering, Ed25519 CryptoService & ReportValidator
│   │   └── scripts/          # Mock data seeding & synthetic generator
│   └── tests/                # 49 Pytest tests including PDF snapshot regression
├── intelligence/             # Analytics & scoring engine (28 Pytest tests)
├── frontend/                 # React 18 + Vite + TypeScript SPA (Port 5173)
│   ├── src/
│   │   ├── layouts/          # WorkerLayout, LenderLayout, AdminLayout, MainLayout
│   │   ├── pages/            # Worker, Lender, and Admin application pages
│   │   ├── services/         # Axios API client
│   │   └── routes/           # Protected routing matrix
│   └── package.json
├── docs/                     # System architecture, API, analytics, and demo guides
├── Brain.md                  # System architecture memory & core invariants
└── README.md                 # Package guide
```

---

## ⚡ Quick Start

### 1-Click Launch (Windows)
Double-click `run.bat` at the root of the project to launch:
- **Backend**: FastAPI on `http://localhost:8001`
- **Frontend**: Vite on `http://localhost:5173`

```cmd
run.bat
```

### Manual Launch

#### Terminal 1 — Backend (Port 8001)
```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --port 8001 --reload
```
- API Docs (Swagger): `http://localhost:8001/docs`
- Health Check: `http://localhost:8001/api/v1/health`

#### Terminal 2 — Frontend (Port 5173)
```bash
cd frontend
npm install
npm run dev
```
- Web Application: `http://localhost:5173`

---

## 🧪 Running Automated Tests

```bash
cd credbridge
$env:PYTHONPATH = ".;backend"
.\backend\.venv\Scripts\python.exe -m pytest backend/tests intelligence/tests -v
```
All 77 integration, intelligence, and regression tests pass (49 backend + 28 intelligence), including:
- PDF snapshot validation (`test_report_pdf_matches_snapshot`)
- Mathematical reconciliation assertions
- Authentication and role-based access controls
- Bank account selection and report generation lifecycle

---

## 🔑 Pre-Seeded Demo Mode (`APP_ENV=development` only)

Demo accounts are seeded **only** when `APP_ENV=development` and never in production.

### 1. Gig Workers (Simulated DigiLocker Demo Mode)
Select any of the 10 pre-loaded identities directly from the `/login` screen:
1. **Aarav Sharma** — Bengaluru (Uber, Zomato)
2. **Rohan Patel** — Mumbai (Ola)
3. **Vikram Kumar** — Delhi NCR (Amazon)
4. **Rahul Verma** — Hyderabad (Swiggy, Zomato)
5. **Aditya Mehta** — Pune (Zepto)
6. **Karan Shah** — Ahmedabad (Uber)
7. **Nikhil Joshi** — Bengaluru (Uber, Zomato, Swiggy, Blinkit)
8. **Arjun Yadav** — Kolkata (Ola)
9. **Manish Gupta** — Jaipur (Zomato)
10. **Sahil Desai** — Surat (Uber, Urban Company, Swiggy)

### 2. Institutional Access
Click **"Lender / Institutional Access →"** on the `/login` screen and use **"Use Demo Lender"** or **"Use Demo Admin"** (powered by the development-only `/api/v1/auth/demo-login` endpoint; configure custom dev passwords via `DEMO_USER_PASSWORD` / `DEMO_ADMIN_PASSWORD` env vars if needed).

---

## 📄 Compliance & Regulatory Disclaimer

CredBridge is an independent financial evidence verification infrastructure and is **NOT** a bank, Non-Banking Financial Company (NBFC), or credit rating bureau (e.g., CIBIL, Experian, Equifax). CredBridge does **NOT** issue credit guarantees, underwrite loans, or approve/reject financing applications. All metrics and reports are deterministic analytical evidence tools provided for lender decision support.
