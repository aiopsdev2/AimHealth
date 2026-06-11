# AimHealth+ Installation Guide

## Prerequisites

| Requirement | Minimum Version | Check Command |
|:---|:---|:---|
| Docker Desktop | 4.x | `docker --version` |
| Docker Compose | v2 | `docker compose version` |
| Git | 2.x | `git --version` |
| PowerShell | 5.1+ | `$PSVersionTable.PSVersion` |
| RAM (Docker allocation) | 6 GB | Docker Desktop → Settings → Resources |
| Free Disk Space | 15 GB | For images, volumes, and build cache |

---

## Step-by-Step Setup

### 1. Configure Environment Variables

```powershell
Copy-Item .env.example .env
```

Edit `.env` and set secure passwords:
```env
DB_ROOT_PASSWORD=<generate-a-strong-password>
ADMIN_PASSWORD=<generate-a-strong-password>
```

> ⚠️ **Security:** Never commit `.env` to version control. It is already listed in `.gitignore`.

### 2. Build the Custom Docker Image

```powershell
.\build.ps1
```

This will:
1. Clone the `frappe_docker` repository (first run only)
2. Encode `apps.json` to base64
3. Build a Docker image with Frappe + ERPNext + FrappeHealth
4. Tag the image as `aimhealth-plus:latest`

**First build takes ~10-15 minutes.** Subsequent builds use cache.

### 3. Start the Docker Stack

```powershell
docker compose up -d
```

Wait for all services to become healthy:
```powershell
docker compose ps
```

All 8 services should show `running` or `healthy`.

### 4. Create the Site

```powershell
docker compose exec backend bench new-site AimhealthPlus.local `
  --mariadb-root-password $env:DB_ROOT_PASSWORD `
  --admin-password $env:ADMIN_PASSWORD
```

### 5. Install Applications

```powershell
# Install ERPNext
docker compose exec backend bench --site AimhealthPlus.local install-app erpnext

# Install FrappeHealth
docker compose exec backend bench --site AimhealthPlus.local install-app healthcare

# Install AimHealth+
docker compose exec backend bench --site AimhealthPlus.local install-app aimhealth_plus
```

### 6. Load Seed Data

```powershell
docker compose exec backend bench --site AimhealthPlus.local migrate
```

This loads all fixtures: Chart of Accounts, departments, service units, roles, and workspace configurations.

### 7. Enable Developer Mode (Optional — for development only)

```powershell
docker compose exec backend bench --site AimhealthPlus.local set-config developer_mode 1
docker compose restart
```

### 8. Access the Application

Open your browser and navigate to:

```
http://localhost:8080
```

Login with:
- **Username:** `Administrator`
- **Password:** The `ADMIN_PASSWORD` you set in `.env`

---

## Hosts File Configuration

Add the following to your Windows hosts file for domain-based access:

```powershell
# Run as Administrator
Add-Content C:\Windows\System32\drivers\etc\hosts "127.0.0.1 AimhealthPlus.local"
```

Then access via: `http://AimhealthPlus.local:8080`

---

## Test Users

After initial setup, create test users via the Frappe Desk:

| User | Role | Purpose |
|:---|:---|:---|
| `nurse@aimhealth.local` | AimHealth Nurse | Triage, registration, vitals |
| `doctor@aimhealth.local` | AimHealth Physician | Encounters, orders, procedures |
| `finance@aimhealth.local` | AimHealth Finance | Billing, payments, reports |

---

## Common Operations

### Stop the stack
```powershell
docker compose down
```

### View logs
```powershell
docker compose logs -f backend
```

### Backup the site
```powershell
docker compose exec backend bench --site AimhealthPlus.local backup --with-files
```

### Restore a backup
```powershell
docker compose exec backend bench --site AimhealthPlus.local restore <backup-file>
```

### Rebuild assets (after CSS/JS changes)
```powershell
docker compose exec backend bench build --app aimhealth_plus
```

---

## Troubleshooting

| Issue | Solution |
|:---|:---|
| `ModuleNotFoundError: No module named 'healthcare'` | Ensure `apps.json` includes the health repo and rebuild the image |
| MariaDB won't start | Check Docker Desktop memory allocation (≥6GB) |
| Site not loading | Verify `SITE_NAME` in `.env` matches the site name used in `bench new-site` |
| Permission errors | Run `docker compose exec backend bench --site AimhealthPlus.local clear-cache` |
| Slow performance | Increase Docker CPU/RAM allocation in Docker Desktop settings |

---

## Minimum Hardware Specification

| Component | Minimum | Recommended |
|:---|:---|:---|
| CPU | 4 cores (x86_64) | 8 cores |
| RAM | 8 GB | 16 GB |
| Storage | 100 GB SSD | 256 GB NVMe |
| OS | Windows 10/11 with Docker Desktop | Ubuntu 22.04 LTS (production) |
