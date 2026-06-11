# AimHealth+

**Unified Hospital Information System & Enterprise Resource Planning Platform**

> A next-generation, 100% open-source HIS/ERP built on Frappe Framework, ERPNext, and FrappeHealth — designed for Philippine hospitals with absolute data sovereignty.

---

## Quick Start

```powershell
# 1. Clone the repository
git clone <local-path>
cd AimHealth

# 2. Copy environment configuration
Copy-Item .env.example .env
# Edit .env with your database and admin passwords

# 3. Build the custom Docker image
.\build.ps1

# 4. Start the stack
docker compose up -d

# 5. Create the site
docker compose exec backend bench new-site AimhealthPlus.local `
  --mariadb-root-password <your-db-password> `
  --admin-password <your-admin-password>

# 6. Install apps
docker compose exec backend bench --site AimhealthPlus.local install-app erpnext
docker compose exec backend bench --site AimhealthPlus.local install-app healthcare
docker compose exec backend bench --site AimhealthPlus.local install-app aimhealth_plus

# 7. Run migrations to load fixtures
docker compose exec backend bench --site AimhealthPlus.local migrate

# 8. Access the application
# Open http://localhost:8080 in your browser
```

See [INSTALL.md](INSTALL.md) for detailed setup instructions.

---

## Architecture

| Layer | Technology | Purpose |
|:------|:-----------|:--------|
| Framework | Frappe | Python/Node.js application framework |
| ERP Backend | ERPNext | HR, Payroll, Inventory, Accounting |
| Clinical Core | FrappeHealth | Patient management, encounters, ADT, lab |
| Custom App | `aimhealth_plus` | Hospital-specific workflows, design system |
| Database | MariaDB 10.11 | Primary transactional store |
| Cache/Queue | Redis 7 | Caching and background job queue |
| Analytics | Python + Polars | High-speed telemetry (Phase 3) |
| ML | Scikit-Learn | Smart alerting feedback loop (Phase 4) |

## Project Structure

```
AimHealth/
├── docker-compose.yml          # Docker stack definition
├── apps.json                   # App manifest for image build
├── build.ps1                   # Docker image build script
├── .env.example                # Environment template
├── aimhealth_plus/             # Custom Frappe App
│   ├── setup.py
│   ├── requirements.txt
│   └── aimhealth_plus/
│       ├── hooks.py            # App configuration
│       ├── modules.txt
│       ├── fixtures/           # Seed data (CoA, departments, roles)
│       ├── workspace/          # Frappe Workspace configs
│       ├── public/
│       │   ├── css/aimhealth.css
│       │   └── js/aimhealth.js
│       └── aimhealth_plus/     # Module directory
├── agent/                      # AI agent guidelines
├── skills/                     # Coding standards
├── mvp.md                      # MVP scope definition
└── AimHealth_Plus_Specification.md
```

## Core Principles

- **100% Open Source** — No proprietary dependencies
- **Local Execution** — Zero external API calls; full data sovereignty
- **Performance First** — Analytics isolated from transactional DB
- **Frappe Ecosystem Purity** — Custom apps extend, never fork

## License

GNU General Public License v3.0
