# SGS360 — Operations & Governance Platform

> *Transforming Tomorrow with Systemic Innovation*

<div align="center">
  <br>
  <img src="docs/screenshots/image.png" alt="Syn360 Login Page" width="100%" style="border-radius: 10px; box-shadow: 0 10px 30px rgba(0,0,0,0.15);">
  <br>
  <br>
</div>

[![CI](https://github.com/syntegral/sgs360/actions/workflows/ci.yml/badge.svg)](https://github.com/syntegral/sgs360/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## About Syntegral Global Solutions

**Syntegral Global Solutions (SGS)** is a $2 billion social enterprise pioneering sustainable development across the Philippines and beyond. We're not just building technology—we're transforming lives.

### Our Mission Starts in Mindanao

In the coconut groves of Mindanao, thousands of Filipino farmers work tirelessly to harvest one of the world's most versatile crops. For generations, these farming communities have faced systemic challenges: volatile commodity prices, limited market access, and fragmented supply chains that leave them vulnerable.

**Syntegral is changing that.**

We've partnered directly with **coconut farmer beneficiaries** across Mindanao, creating an integrated ecosystem that connects smallholder farmers to global markets. Through our **Coconut Synovation** and **Abaca Synovation** programs, we're building sustainable value chains that benefit everyone—from the farmer in the field to the end consumer.

### What We Do

- 🥥 **Coconut Synovation** — End-to-end coconut processing and fair trade partnerships
- 🌿 **Abaca Synovation** — Premium fiber production for global textile markets
- 🌳 **Agroforestry Programs** — Sustainable land management and reforestation
- 🌊 **Blue Economy Initiatives** — Coastal community development and marine protection

Our work spans agriculture, technology, and social impact—all unified by a single belief: *when communities thrive, everyone benefits.*

---

## What is SGS360?

**SGS360** (formerly SynOPS360) is the operational backbone of Syntegral Global Solutions. It's a cloud-native platform built to manage the complexity of running a multi-billion dollar social enterprise with operations spanning farming cooperatives, processing facilities, logistics networks, and global partnerships.

This isn't enterprise software for the sake of enterprise software. Every feature exists because we needed it to serve our farmers, partners, and stakeholders better.

### Core Capabilities

| Module | What It Does |
|--------|--------------|
| **Operations Dashboard** | Real-time visibility into system health, KPIs, and operational metrics across all SGS business units |
| **ITSM Lite** | Incident and change management—because when a processing plant goes down, farmers don't get paid |
| **Governance & Compliance** | Controls registry, evidence management, and DR/BCP testing for enterprise-grade reliability |
| **Identity Directory** | Unified staff and partner directory with role-based access control |
| **Audit Trail** | Complete activity logging for transparency and accountability |

---

## Quick Start

Get SGS360 running locally in under 5 minutes.

### What You'll Need

- **Docker Desktop** (recommended) or Docker CLI + Compose
- **Node.js 18+** for frontend development
- **Python 3.11+** for backend development

### Option 1: Docker (Recommended)

```bash
# Clone and navigate
git clone https://github.com/syntegral/sgs360.git
cd sgs360

# Configure environment
cp .env.example .env

# Launch everything
docker compose up --build

# That's it. Open your browser:
# → http://localhost:3000 (Dashboard)
# → http://localhost:8000/docs (API Explorer)
```

### Option 2: Manual Setup

**Start the API:**
```bash
cd services/api
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -e ".[dev]"
uvicorn sgs360_api.main:app --reload --port 8000
```

**Start the Frontend:**
```bash
cd apps/web
npm install
npm run dev
```

---

## Demo Accounts

We've pre-configured accounts representing common roles in the SGS organization:

| Role | Email | Password |
|:-----|:------|:---------|
| **Super Admin** | superadmin@syntegral.demo | Syn360!Demo1 |
| **Ops Manager** | ops.manager@syntegral.demo | Syn360!Demo1 |
| **Compliance Lead** | compliance.lead@syntegral.demo | Syn360!Demo1 |
| **Viewer** | viewer@syntegral.demo | Syn360!Demo1 |

Each role sees a different view of the platform based on their responsibilities. The Super Admin can do everything; Viewers can observe but not modify.

---

## Platform Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         SGS360 Platform                             │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│   ┌──────────────┐    ┌──────────────┐    ┌──────────────┐         │
│   │   Next.js    │    │   FastAPI    │    │  PostgreSQL  │         │
│   │   Frontend   │◄──►│   Backend    │◄──►│   Database   │         │
│   │   :3000      │    │   :8000      │    │   :5432      │         │
│   └──────────────┘    └──────────────┘    └──────────────┘         │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│  Operations │ ITSM │ Governance │ Directory │ Audit │ [Future...]  │
└─────────────────────────────────────────────────────────────────────┘
```

**Tech Stack:**
- **Frontend:** Next.js 14, TypeScript, TailwindCSS, TanStack Query, shadcn/ui
- **Backend:** FastAPI, SQLAlchemy 2.0, Pydantic v2, Argon2 password hashing
- **Database:** PostgreSQL 16
- **Auth:** JWT with refresh token rotation

---

## Project Structure

```
sgs360/
├── apps/
│   └── web/                 # Next.js dashboard application
├── services/
│   ├── api/                 # FastAPI REST backend
│   └── seed/                # Database seeding & demo data
├── docs/                    # Architecture & runbooks
├── docker-compose.yml       # One-command deployment
└── Makefile                 # Developer shortcuts
```

---

## Role-Based Access Control

Not everyone should see everything. Here's what each role can do:

| Capability | Super Admin | Ops Manager | Compliance Lead | Viewer |
|:-----------|:-----------:|:-----------:|:---------------:|:------:|
| View Dashboard | ✅ | ✅ | ✅ | ✅ |
| Manage Incidents | ✅ | ✅ | — | — |
| Manage Changes | ✅ | ✅ | — | — |
| Manage Controls | ✅ | — | ✅ | — |
| Manage Evidence | ✅ | — | ✅ | — |
| Schedule DR Tests | ✅ | — | ✅ | — |
| View Audit Log | ✅ | ✅ | ✅ | — |
| Manage Users | ✅ | — | — | — |

---

## Security First

We take security seriously. SGS360 includes:

- **JWT Authentication** with automatic refresh token rotation
- **Argon2 Password Hashing** — the winner of the Password Hashing Competition
- **Role-Based Access Control** — enforced at both API and UI layers
- **Organization Isolation** — tenants can never see each other's data
- **Rate Limiting** — protection against brute-force attacks
- **Complete Audit Logging** — every sensitive action is recorded
- **CORS Protection** — configured for production environments

---

## What's Coming Next

SGS360 is actively evolving. Here's what's on the roadmap:

- 💳 **Payments Module** — Payment processing, reconciliation, and farmer disbursements
- 🌾 **Farmer Operations** — Field-to-factory tracking for coconut and abaca supply chains
- 🆔 **synID Integration** — Unified identity management across all SGS platforms
- 📱 **Mobile Companion App** — Field data collection for cooperative managers

---

## Development

### Using Make (Recommended)

```bash
make install      # Set up everything
make dev          # Start development servers
make test         # Run test suites
make lint         # Code quality checks
make build        # Production build
make seed         # Load demo data
make clean        # Reset environment
```

### API Documentation

Once running, explore the API interactively:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

## Contributing

We welcome contributions! Please read our [Contributing Guide](CONTRIBUTING.md) before submitting PRs.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

## Learn More

- 🌐 **Website:** [syntegralsgs.com](https://syntegralsgs.com)
- 📧 **Contact:** info@syntegralsgs.com
- 🤝 **Partners:** [Our Partner Network](https://syntegralsgs.com/#businesspartners)

---

<p align="center">
  <em>Built with ❤️ by Syntegral Global Solutions</em><br>
  <em>Pioneering Sustainable Solutions for Global Progress</em>
</p>
