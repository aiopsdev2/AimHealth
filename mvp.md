# AimHealth+ — Minimum Viable Product (MVP) Definition

> **Version:** 1.1  
> **Date:** 2026-06-11  
> **Derived From:** `AimHealth_Plus_Specification.md`, `agent/agent.md`  
> **Status:** In Progress — Sprint 1 Foundation Complete

---

## 1. MVP Objective

Deliver a **self-hosted, fully functional HIS/ERP nucleus** that proves the AimHealth+ architecture can:

1. Register patients and manage clinical encounters end-to-end.
2. Trigger double-entry accounting events from clinical actions (billing linkage).
3. Run on a single commodity server with **zero external API dependencies**.
4. Provide a role-based workspace experience for at least three distinct hospital personas.

> **Success Metric:** A single-site hospital (≤ 100 beds) can operate daily Outpatient and Inpatient workflows — from patient registration through discharge and invoice settlement — entirely on AimHealth+ without falling back to paper or a secondary system.

---

## 2. Architectural Constraints (Non-Negotiable)

These constraints are inherited from the project's absolute directives and apply to every line of MVP code.

| Constraint | Enforcement |
| :--- | :--- |
| **100% Open Source** | No proprietary or closed-source library may be introduced. Every dependency must carry an OSI-approved license. |
| **Local Execution & Data Sovereignty** | The system runs entirely on hospital-owned infrastructure. Zero paid external API calls. No cloud-dependent services. |
| **Performance Isolation** | Analytical/aggregate queries must never lock the MariaDB transactional tables. Even in MVP, heavy reads go through Polars or are deferred. Polars is already declared in `requirements.txt`. |
| **Frappe Ecosystem Purity** | All customizations are built as **custom Frappe apps** extending ERPNext/FrappeHealth — never forking or patching core. |

---

## 3. MVP Scope — What Ships

The MVP maps to **Phase 1** and a lightweight slice of **Phase 2** from the implementation roadmap.

### 3.1. Foundation Layer (Phase 1 — Full)

#### 3.1.1. Platform Deployment

- [x] Dockerized single-node deployment (Docker Compose) of:
  - Frappe Framework v15 (pinned in `apps.json`)
  - ERPNext v15 (pinned in `apps.json`)
  - FrappeHealth v15 (pinned in `apps.json`)
  - MariaDB 10.11
  - Redis 7 Alpine (cache + queue)
- [x] Automated `docker-compose.yml` with environment variable configuration (`.env.example` with 8 services: db, redis-cache, redis-queue, backend, frontend, websocket, queue-short, queue-long, scheduler).
- [x] `build.ps1` PowerShell script to build custom Docker image from `frappe_docker` Containerfile.
- [x] Seed data via Frappe JSON fixtures loaded through `bench migrate`.

#### 3.1.2. Chart of Accounts & Financial Master Data

- [x] Localized Chart of Accounts template for a Philippine hospital context (`fixtures/chart_of_accounts.json`).
- [x] Cost Center tree by department/ward (`fixtures/cost_centers.json`).
- [x] Warehouse tree: Pharmacy Warehouse, Central Supply, Laboratory Store, Blood Bank Store (`fixtures/warehouses.json` — 4 warehouses under root).
- [ ] Default Fiscal Year, currency, tax, and payment term defaults.

#### 3.1.3. Clinical Master Data

- [x] Medical Department configuration — 9 departments: Emergency Medicine, OPD, General Surgery, OB-GYN, Pediatrics, Internal Medicine, Laboratory, Pharmacy, Radiology (`fixtures/departments.json`).
- [x] Healthcare Practitioner profiles — 7 practitioners: 3 physicians (Internal Medicine, Surgery, Pediatrics), 2 nurses (ER Triage, OPD Ward), 1 lab tech, 1 pharmacist (`fixtures/practitioners.json`).
- [x] Service Unit hierarchy — 7 unit types (OPD Room, Emergency Bay, General Ward Bed @ ₱800, Private Room Bed @ ₱3,500, ICU Bed @ ₱8,000, Laboratory Station, Pharmacy Counter) with full bed assignments: OPD Wing (3 rooms), ER (2 bays), General Ward (5 beds), Private Rooms (3 beds), ICU (2 beds), Lab Wing, Pharmacy Window (`fixtures/service_units.json`).
- [x] Clinical item catalog — 5 medications (Paracetamol, Amoxicillin, Metformin, Losartan, Omeprazole), 3 medical supplies (Syringe, Gauze, IV Set), 4 item groups (Medications, Medical Supplies, Laboratory Reagents, Clinical Services) (`fixtures/clinical_items.json`).
- [x] Lab Test Templates (`fixtures/lab_test_templates.json`) and Procedure Templates (`fixtures/procedure_templates.json`).

#### 3.1.4. User Roles & Workspace Configuration

- [x] Three custom roles defined (`fixtures/roles.json`): AimHealth Nurse, AimHealth Physician, AimHealth Finance.
- [x] Role-based permissions matrix (`fixtures/role_permissions.json`).
- [x] Three Frappe Workspace JSON configs (`workspace/` directory):

| Role | Workspace File | Focus |
| :--- | :--- | :--- |
| **Triage / Admissions Nurse** | `nurse_workspace.json` | Patient search, registration, queue management, vital signs entry. |
| **Attending Physician** | `physician_workspace.json` | Encounter form, diagnosis (ICD-10), prescriptions, lab orders, referral/discharge. |
| **Billing / Finance Officer** | `finance_workspace.json` | Invoice generation from encounters, payment entry, accounts receivable aging. |

- [x] Global client-side enhancements (`public/js/aimhealth.js`): keyboard shortcuts (Ctrl+Shift+P/E/V), Philippine Peso formatter, clinical alert utility.
- [x] Custom CSS design system (`public/css/aimhealth.css`).
- [x] App hooks configured (`hooks.py`): fixture auto-loading, CSS/JS inclusion, scaffold for doc_events and scheduled tasks.

---

### 3.2. Core Workflow Slice (Phase 2 — Partial)

#### 3.2.1. Outpatient (OPD) Journey

The complete happy-path workflow:

```
Patient Registration → Queue Assignment → Triage (Vitals) →
Physician Encounter (Diagnosis + Rx + Lab Order) →
Auto-Generate Sales Invoice → Payment Entry → Discharge
```

- [ ] **Patient Registration:** Custom quick-entry form with Philippine ID fields (PhilHealth, SSS).
- [ ] **Encounter Form:** Customized Clinical Encounter DocType with Complaint, Diagnosis (ICD-10 coded), Drug Prescription, Lab Order, and Procedure Order child tables.
- [ ] **Billing Trigger:** On encounter submission, auto-generate a `Sales Invoice` with line items mapped from prescriptions, lab orders, and procedure charges.
- [ ] **Payment Entry:** Standard ERPNext payment flow (Cash, PhilHealth, HMO placeholder).

#### 3.2.2. Inpatient (IPD) Journey — Admission to Discharge

- [ ] **Admission:** From encounter, trigger `Inpatient Record` creation. Assign bed via Service Unit.
- [ ] **Daily Charges:** Scheduled task to auto-post daily room-and-board charges to a running draft invoice.
- [ ] **Discharge:** Physician marks discharge → triggers final invoice consolidation → payment → bed release.

#### 3.2.3. Laboratory Workflow

- [ ] **Order to Result:** Lab orders from encounters appear in a Lab Technician queue. Technician enters results, marks complete.
- [ ] **Result Visibility:** Completed lab results are visible on the patient's Encounter record and in the Physician workspace.

#### 3.2.4. Pharmacy Dispensing (Basic)

- [ ] **Prescription Queue:** Submitted prescriptions appear in a Pharmacy workspace.
- [ ] **Dispensing:** Pharmacist confirms dispensing, which triggers an ERPNext `Stock Entry` (Material Issue) against the Pharmacy warehouse.
- [ ] **Inventory Deduction:** Real-time stock ledger update on dispense.

---

### 3.3. Interoperability Stub

- [ ] **HL7 FHIR Read-Only Endpoints:** Expose `Patient` and `Encounter` resources as FHIR-compliant JSON via custom Frappe API routes (`/api/fhir/Patient/{id}`, `/api/fhir/Encounter/{id}`).
- [ ] No write support in MVP. This is a forward-compatibility stub for future national health registry integration.

---

### 3.4. UI/UX Standards (Enforced from Day 1)

Even in MVP, the interface must meet the specification's design system:

- **Typography:** Inter (UI/data), JetBrains Mono (logs/IDs). Tabular figures enabled for all numeric columns.
- **Color Palette:** Foundational cool blues/slates per spec. Semantic colors (Success, Warning, Critical, Info) applied consistently.
- **Data Density:** Table views optimized for 14px base font, 32px row height, zebra striping on alternating rows.

---

## 4. Explicit Out-of-Scope (Post-MVP)

These items are architecturally planned but **will not ship** in the MVP release:

| Item | Deferred To |
| :--- | :--- |
| Polars Analytics Pipeline (dashboards, census aggregation) | Phase 3 |
| Smart Alerting & SOS SDK (Code Blue, panic buttons) | Phase 4 |
| Random Forest Gatekeeper (alert fatigue ML model) | Phase 4 |
| Kubernetes multi-node deployment | Post-MVP Ops |
| Emergency Department (ED) triage protocol workflow | Phase 2 Expansion |
| Blood Bank module | Phase 2 Expansion |
| Radiology/Imaging orders & PACS integration | Phase 3+ |
| Multi-branch / multi-facility support | Post-MVP |
| Mobile/tablet-optimized responsive layouts | Post-MVP UX |
| Advanced FHIR write operations | Phase 3+ |

---

## 5. Technical Deliverables

| # | Deliverable | Format | Status |
| :--- | :--- | :--- | :--- |
| 1 | `aimhealth_plus` custom Frappe app (clinical extensions) | Python/JS Frappe App | ✅ Scaffolded |
| 2 | `docker-compose.yml` + `.env.example` + `build.ps1` | Docker Compose + PowerShell | ✅ Complete |
| 3 | `apps.json` (ERPNext v15 + FrappeHealth v15 manifest) | JSON | ✅ Complete |
| 4 | Seed data fixtures (11 files: CoA, cost centers, warehouses, departments, roles, permissions, practitioners, service units, clinical items, lab templates, procedure templates) | JSON fixtures | ✅ Complete |
| 5 | Workspace JSON exports (Nurse, Physician, Finance) | Frappe Workspace configs | ✅ Complete |
| 6 | Global UI assets (aimhealth.js, aimhealth.css) | JS/CSS | ✅ Complete |
| 7 | FHIR API route module | Python (Frappe API) | ⬜ Sprint 4 |
| 8 | Setup & deployment guide | Markdown (`INSTALL.md`) | ✅ Complete |
| 9 | User acceptance test scripts | Markdown checklists | ⬜ Sprint 4 |

---

## 6. Sprint Breakdown (Estimated)

> Assumes a solo developer or 2-person team. Adjust velocity accordingly.

### Sprint 1 — Environment & Foundation (Week 1–2)

- [x] Finalize specification and MVP scope (this document).
- [x] Scaffold Docker Compose stack — 8-service `docker-compose.yml` with health checks.
- [x] Create `build.ps1` to build custom Docker image from `frappe_docker` Containerfile.
- [x] Configure `apps.json` with ERPNext v15 + FrappeHealth v15.
- [x] Create `aimhealth_plus` custom Frappe app with `hooks.py`, `modules.txt`, `patches.txt`.
- [x] Configure Chart of Accounts (`fixtures/chart_of_accounts.json`), Cost Centers (`fixtures/cost_centers.json`).
- [x] Set up clinical master data — departments (9), service units (7 types + full bed hierarchy), practitioners (7), clinical items (8 + 4 item groups), lab templates, procedure templates.
- [x] Define custom roles (Nurse, Physician, Finance) with permissions and workspace layouts.
- [x] Implement global UI assets — keyboard shortcuts, PHP formatter, clinical alerts, CSS design system.
- [x] Write `INSTALL.md` deployment guide and `README.md`.
- [ ] Fiscal Year, currency, tax, and payment term defaults (carried to Sprint 2).

### Sprint 2 — OPD Workflow (Week 3–4)

- [ ] Customize Patient Registration DocType (PhilHealth, SSS fields).
- [ ] Build enhanced Encounter form (ICD-10 diagnosis, Rx, Lab Order tables).
- [ ] Implement billing trigger: Encounter submission → auto Sales Invoice.
- [ ] Wire Payment Entry flow (Cash + insurance placeholder).
- [ ] End-to-end OPD smoke test.

### Sprint 3 — IPD + Lab + Pharmacy (Week 5–6)

- [ ] Inpatient admission flow (Encounter → Inpatient Record → Bed assignment).
- [ ] Daily room charge scheduler (background job).
- [ ] Discharge → invoice consolidation → payment → bed release.
- [ ] Lab order queue → result entry → result visibility on Encounter.
- [ ] Pharmacy dispensing queue → Stock Entry on dispense.

### Sprint 4 — Polish, FHIR Stub & UAT (Week 7–8)

- [ ] Implement FHIR read-only endpoints (Patient, Encounter).
- [ ] Apply UI/UX design system (Inter font, color palette, semantic colors).
- [ ] Write User Acceptance Test (UAT) checklists for all three personas.
- [ ] Bug-fix pass and performance baseline.
- [ ] Draft `INSTALL.md` deployment guide.
- [ ] **MVP Release Candidate.**

---

## 7. Acceptance Criteria

The MVP is considered **complete** when the following scenarios pass without manual workaround:

### AC-1: Outpatient Happy Path
> A Triage Nurse registers a new patient → A Physician creates an encounter with diagnosis, prescription, and lab order → A Sales Invoice is auto-generated → A Finance Officer records payment → Patient is discharged.

### AC-2: Inpatient Admission to Discharge
> A Physician admits a patient from an encounter → Patient is assigned a bed → Daily room charges accrue automatically → On discharge, a consolidated invoice is generated and settled.

### AC-3: Lab Order Lifecycle
> A Lab Order created during an encounter appears in the Lab queue → A technician enters results → Results are visible on the patient's clinical record.

### AC-4: Pharmacy Dispense with Inventory
> A Prescription from an encounter appears in the Pharmacy queue → Pharmacist dispenses → Pharmacy warehouse stock is decremented in real-time.

### AC-5: Role Isolation
> Each workspace (Nurse, Physician, Finance) shows only the modules and actions relevant to that role. No user can access functions outside their permission set.

### AC-6: Zero External Dependencies
> The entire system boots and operates from `build.ps1` + `docker compose up -d` with no outbound API calls required post-build.

### AC-7: FHIR Stub
> `GET /api/fhir/Patient/{id}` and `GET /api/fhir/Encounter/{id}` return valid FHIR R4 JSON bundles.

---

## 8. Risk Register

| Risk | Likelihood | Impact | Mitigation |
| :--- | :--- | :--- | :--- |
| FrappeHealth DocType API changes on upgrade | Medium | High | Pin exact FrappeHealth version in `requirements.txt`. Maintain integration tests. |
| MariaDB performance under concurrent OPD load | Low | High | Enforce read-replica pattern early. Index critical patient lookup columns. |
| PhilHealth/HMO billing rules complexity | High | Medium | MVP uses placeholder insurance type. Full rules engine deferred to Phase 2 expansion. |
| Single-developer bottleneck | High | Medium | Maintain strict sprint scope. No scope creep from Phase 3/4 items. |
| Docker resource constraints on low-spec hospital hardware | Medium | Medium | Document minimum hardware spec (8GB RAM, 4-core CPU, SSD). Profile memory under load. |

---

## 9. Minimum Hardware Specification

| Component | Minimum | Recommended |
| :--- | :--- | :--- |
| CPU | 4 cores (x86_64) | 8 cores |
| RAM | 8 GB | 16 GB |
| Storage | 100 GB SSD | 256 GB NVMe |
| OS | Windows 10/11 with Docker Desktop | Ubuntu 22.04 LTS (production) |
| Network | Gigabit Ethernet (LAN) | Gigabit + UPS-backed switch |

---

> **Sprint 1 Complete.** Proceed to Sprint 2 — OPD Workflow (Patient Registration customization, Encounter form, billing trigger, payment flow).
