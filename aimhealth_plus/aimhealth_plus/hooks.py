# -*- coding: utf-8 -*-
"""
AimHealth+ Hooks Configuration
==============================
Central configuration for the aimhealth_plus Frappe app.
Defines app metadata, fixtures, scheduled jobs, doc_events,
and UI asset inclusions.
"""

app_name = "aimhealth_plus"
app_title = "AimHealth Plus"
app_publisher = "HyperNet - Internet & Business Solutions, Inc."
app_description = "Unified HIS/ERP Platform for Philippine Hospitals"
app_email = "dev@hypernet.ph"
app_license = "GNU General Public License v3.0"
required_apps = ["frappe", "erpnext", "healthcare"]

# ──────────────────────────────────────────────────
# App UI Assets
# ──────────────────────────────────────────────────
app_include_css = "/assets/aimhealth_plus/css/aimhealth.css"
app_include_js = "/assets/aimhealth_plus/js/aimhealth.js"

# ──────────────────────────────────────────────────
# Website / Portal
# ──────────────────────────────────────────────────
# website_generators = []
# home_page = "login"

# ──────────────────────────────────────────────────
# Fixtures
# ──────────────────────────────────────────────────
# DocTypes whose records are exported as JSON seed data
# and loaded via `bench --site <site> migrate`
fixtures = [
    {
        "dt": "Role",
        "filters": [["name", "in", [
            "AimHealth Nurse",
            "AimHealth Physician",
            "AimHealth Finance",
        ]]],
    },
    {
        "dt": "Custom Field",
        "filters": [["module", "=", "AimHealth Plus"]],
    },
    {
        "dt": "Property Setter",
        "filters": [["module", "=", "AimHealth Plus"]],
    },
    {
        "dt": "Workspace",
        "filters": [["module", "=", "AimHealth Plus"]],
    },
]

# ──────────────────────────────────────────────────
# DocType Events (Hooks)
# ──────────────────────────────────────────────────
# doc_events = {
#     "Patient Encounter": {
#         "on_submit": "aimhealth_plus.billing.triggers.create_invoice_from_encounter",
#     },
#     "Inpatient Record": {
#         "on_update": "aimhealth_plus.inpatient.events.handle_admission_update",
#     },
# }

# ──────────────────────────────────────────────────
# Scheduled Tasks
# ──────────────────────────────────────────────────
# scheduler_events = {
#     "daily": [
#         "aimhealth_plus.inpatient.tasks.post_daily_room_charges",
#     ],
#     "hourly": [],
#     "weekly": [],
#     "monthly": [],
# }

# ──────────────────────────────────────────────────
# Jinja Filters / Methods
# ──────────────────────────────────────────────────
# jinja = {
#     "methods": [],
#     "filters": [],
# }

# ──────────────────────────────────────────────────
# Override DocType Classes
# ──────────────────────────────────────────────────
# override_doctype_class = {
#     "Patient Encounter": "aimhealth_plus.overrides.patient_encounter.AimHealthEncounter",
# }

# ──────────────────────────────────────────────────
# Override Whitelisted Methods
# ──────────────────────────────────────────────────
# override_whitelisted_methods = {}

# ──────────────────────────────────────────────────
# Boot Session Customization
# ──────────────────────────────────────────────────
# boot_session = "aimhealth_plus.startup.boot.boot_session"

# ──────────────────────────────────────────────────
# Permission Query Conditions
# ──────────────────────────────────────────────────
# permission_query_conditions = {
#     "Patient": "aimhealth_plus.permissions.patient_query",
# }

# ──────────────────────────────────────────────────
# Document Naming Rules
# ──────────────────────────────────────────────────
# autoname = {
#     "Patient Encounter": "naming_series:",
# }

# ──────────────────────────────────────────────────
# User Data Protection
# ──────────────────────────────────────────────────
# user_data_fields = [
#     {"doctype": "Patient", "filter_by": "email_id"},
# ]
