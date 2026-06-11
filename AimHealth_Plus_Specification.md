# AimHealth+ System Specification

## 1. Executive Summary
**AimHealth+** is a next-generation, unified Hospital Information System (HIS) and Enterprise Resource Planning (ERP) platform. Conceived as a modern, high-performance evolution of the Bahmni architecture, AimHealth+ consolidates clinical workflows and financial accounting into a single, cohesive ecosystem. Built on top of the Frappe Framework, ERPNext, and FrappeHealth, the platform mandates a 100% open-source, local-execution environment with absolute data sovereignty and zero reliance on paid external APIs.

## 2. Core Framework & Modules
The foundation of AimHealth+ leverages the modularity of the Frappe ecosystem to ensure seamless data flow between patient encounters and the general ledger.

*   **Application Framework:** Frappe (Python/Node.js)
*   **Database:** MariaDB (Primary Transactional), Redis (Caching & Task Queues)
*   **ERP & Accounting Backend:** ERPNext (Managing HR, Payroll, Inventory, Asset Lifecycle, and Double-Entry Accounting)
*   **Clinical Core:** FrappeHealth (Managing Patient Registration, Encounters, Inpatient ADT, Lab Orders, and Prescriptions)

## 3. Modernization & High-Performance Subsystems (The "+" in AimHealth+)
To surpass legacy monolithic constraints, AimHealth+ introduces advanced analytics and machine learning feedback loops directly into the HIS.

### 3.1. High-Speed Telemetry & Analytics Engine
Traditional hospital systems struggle with heavy analytical queries locking up transactional databases. 
*   **Stack:** Python with **Polars**
*   **Function:** All time-series data, hospital census aggregations, and logistics telemetry (e.g., medical supply consumption rates) will be piped into a Polars-driven backend. This allows for lightning-fast, multi-threaded data processing to populate the executive and CMO dashboards without impacting the MariaDB transactional performance.

### 3.2. Smart Alerting & SOS SDK
The hospital's emergency response and panic button infrastructure (Code Blue, security duress) requires a highly precise event-driven architecture.
*   **Event Distinction Logic:** The internal communications SDK must strictly differentiate between an active trigger and a resolution. Historically, systems fail when they treat an SOS alert trigger and a dismiss/clear alert as the same event code. The AimHealth+ SDK enforces discrete, immutable event IDs for "Triggered," "Acknowledged," and "Dismissed" to ensure accurate audit trails and response time calculations.
*   **Gatekeeper Feedback Loop:** To combat alert fatigue among clinical staff, automated alerts are passed through a **Random Forest** machine learning model. This model analyzes historical event signatures (e.g., artifact vs. true vital sign alarms) to filter out false positives before triggering the dashboard.

## 4. System Architecture & Interoperability
*   **API & Interoperability:** Frappe REST API extending native HL7 FHIR (Fast Healthcare Interoperability Resources) compatibility for potential future integrations with national health registries or external diagnostic equipment.
*   **Frontend UX:** Frappe's native web interface, heavily customized with modern Workspace layouts for specific roles (e.g., Triage Nurse, Attending Physician, CFO). 
*   **Deployment:** Dockerized environment orchestrated via Docker Compose (for standalone clinics) or Kubernetes (for multi-wing hospital campuses), ensuring horizontal scalability. 

## 5. UI/UX Design System

### 5.1. Typography: Precision and Legibility
Healthcare and financial applications require high data density. Your typography must support "tabular figures" (where all numbers occupy the exact same horizontal width) so that accounting columns and patient vitals align perfectly in data tables.

**1. Primary UI & Data Font: Inter**
*   **Why it works:** Inter was purpose-built for computer screens. It features a tall x-height, making it highly readable at the small sizes (12px - 14px) necessary for dense ERP dashboards. It also natively supports excellent tabular numerals for your accounting ledgers.
*   **Weights:** Use Regular (400) for body text and table cells, Medium (500) for table headers and secondary buttons, and Semi-Bold (600) for page titles and primary actions.

**2. Monospace Font: JetBrains Mono**
*   **Why it works:** For displaying raw system logs, API payloads, database UUIDs, or precise laboratory machine outputs, JetBrains Mono is exceptionally clear. It prevents confusion between characters like `0` (zero) and `O` (capital o), or `l` (lowercase L) and `1` (one) — a critical safety feature in healthcare.

### 5.2. Color Palette: Trust and Clarity
A clinical ERP should feel sterile, professional, and calm. We achieve this by anchoring the system in cool blues and slate grays, reserving highly saturated colors strictly for semantic alerts.

**Foundational Colors**
| Role | Hex Code | Usage |
| :--- | :--- | :--- |
| **Primary Brand** | `#0F4C81` (Classic Blue) | Main navigation bar, primary buttons, active states. Conveys stability and trust. |
| **Surface Background** | `#F8FAFC` (Slate 50) | The main app background. Slightly cooler than pure white to reduce eye strain over long shifts. |
| **Card / Container** | `#FFFFFF` (Pure White) | Foreground panels, data tables, and input fields to pop against the surface background. |
| **Primary Text** | `#0F172A` (Slate 900) | Main body copy, table data. Never use pure black (`#000000`) as it creates too much contrast on white and causes visual fatigue. |
| **Secondary Text** | `#64748B` (Slate 500) | Table headers, placeholder text, timestamps, and breadcrumbs. |
| **Borders & Dividers** | `#E2E8F0` (Slate 200) | Separating table rows, input borders, and sidebar dividers. |

**Semantic & Alert Colors (Critical)**
In a hospital and accounting setting, colors dictate immediate action. These must be used sparingly so they do not lose their impact.

| State | Hex Code | Clinical Usage | Accounting Usage |
| :--- | :--- | :--- | :--- |
| **Success** (Green) | `#10B981` (Emerald) | Patient discharged, vitals normal. | Invoice paid, budget surplus. |
| **Warning** (Amber) | `#F59E0B` (Amber) | Abnormal lab result, triage holding. | Low inventory, pending payment. |
| **Critical** (Red) | `#EF4444` (Red) | Code Blue, critical vitals, allergies. | Past due invoice, budget deficit. |
| **Info** (Light Blue)| `#3B82F6` (Blue) | Scheduled appointment, routine check. | System update, new feature. |

## 6. Implementation Roadmap
1.  **Phase 1 - Foundation:** Deploy Frappe + ERPNext + FrappeHealth. Configure Chart of Accounts, hospital hierarchy, and core clinical master data.
2.  **Phase 2 - Workflows:** Customize patient journeys (Outpatient, Inpatient, Emergency) and map billing triggers to clinical events.
3.  **Phase 3 - Analytics:** Implement the Polars data-processing pipeline for dashboard aggregation.
4.  **Phase 4 - AI Integration:** Initialize the Smart Alerting SDK with Random Forest false-positive mitigation.
