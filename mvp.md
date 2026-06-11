# AimHealth+ — Minimum Viable Product (MVP) Definition

> **Version:** 1.0  
> **Date:** 2026-06-11  
> **Derived From:** `AimHealth_Plus_Specification.md`, `agent/agent.md`  
> **Status:** Draft — Awaiting Stakeholder Sign-off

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
| **Performance Isolation** | Analytical/aggregate queries must never lock the MariaDB transactional tables. Even in MVP, heavy reads go through Polars or are deferred. |
| **Frappe Ecosystem Purity** | All customizations are built as **custom Frappe apps** extending ERPNext/FrappeHealth — never forking or patching core. |

---

## 3. MVP Scope — What Ships

The MVP maps to **Phase 1** and a lightweight slice of **Phase 2** from the implementation roadmap.

### 3.1. Foundation Layer (Phase 1 — Full)

#### 3.1.1. Platform Deployment

- [ ] Dockerized single-node deployment (Docker Compose) of:
  - Frappe Framework (latest stable)
  - ERPNext (latest stable)
  - FrappeHealth (latest stable)
  - MariaDB 10.11+
  - Redis 7+
- [ ] Automated `docker-compose.yml` with environment variable configuration.
- [ ] Seed script for initial hospital hierarchy setup (Company, Cost Centers, Warehouses).

#### 3.1.2. Chart of Accounts & Financial Master Data

- [ ] Localized Chart of Accounts template for a Philippine hospital context.
- [ ] Default Fiscal Year, Cost Center tree (by department/ward), and Warehouse tree (Pharmacy, Central Supply, Blood Bank).
- [ ] Currency, tax, and payment term defaults.

#### 3.1.3. Clinical Master Data

- [ ] Medical Department configuration (Emergency, OPD, Surgery, OB-GYN, Pediatrics, Internal Medicine).
- [ ] Healthcare Practitioner profiles linked to HR Employee records.
- [ ] Service Unit hierarchy (OPD rooms → Wards → Beds) mapped to FrappeHealth's ADT model.
- [ ] Clinical item catalog: Medications, Lab Test Templates, Procedure Templates.

#### 3.1.4. User Roles & Workspace Configuration

Three role-based workspaces, each with a customized Frappe Workspace layout:

| Role | Workspace Focus |
| :--- | :--- |
| **Triage / Admissions Nurse** | Patient search, registration, queue management, vital signs entry. |
| **Attending Physician** | Encounter form, diagnosis (ICD-10), prescriptions, lab orders, referral/discharge. |
| **Billing / Finance Officer** | Invoice generation from encounters, payment entry, accounts receivable aging. |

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

| # | Deliverable | Format |
| :--- | :--- | :--- |
| 1 | `aimhealth_plus` custom Frappe app (clinical extensions) | Python/JS Frappe App |
| 2 | `docker-compose.yml` + `.env.example` | Docker Compose |
| 3 | Seed data fixtures (CoA, departments, roles, test patients) | JSON fixtures |
| 4 | Workspace JSON exports (Nurse, Physician, Finance) | Frappe Workspace configs |
| 5 | FHIR API route module | Python (Frappe API) |
| 6 | Setup & deployment guide | Markdown (`INSTALL.md`) |
| 7 | User acceptance test scripts | Markdown checklists |

---

## 6. Sprint Breakdown (Estimated)

> Assumes a solo developer or 2-person team. Adjust velocity accordingly.

### Sprint 1 — Environment & Foundation (Week 1–2)

- [x] Finalize specification and MVP scope (this document).
- [ ] Scaffold Docker Compose stack (Frappe + ERPNext + FrappeHealth).
- [ ] Create `aimhealth_plus` custom Frappe app via `bench new-app`.
- [ ] Configure Chart of Accounts, Fiscal Year, Cost Centers.
- [ ] Set up clinical master data (departments, service units, practitioners).
- [ ] Define custom roles and workspace layouts (Nurse, Physician, Finance).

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
> The entire system boots and operates from a single `docker-compose up -d` command with no outbound API calls required.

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
| OS | Ubuntu 22.04 LTS / Debian 12 | Ubuntu 24.04 LTS |
| Network | Gigabit Ethernet (LAN) | Gigabit + UPS-backed switch |

---

> **Next Step:** Obtain stakeholder sign-off on this MVP scope, then proceed to Sprint 1 — Environment & Foundation.
