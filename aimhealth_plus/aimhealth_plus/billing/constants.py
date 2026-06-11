# -*- coding: utf-8 -*-
"""
AimHealth+ Billing Constants
==============================
Centralized configuration for billing and invoice generation.
Keeps magic strings and default values in one place.
"""

# ──────────────────────────────────────────────────
# Default Items
# ──────────────────────────────────────────────────
CONSULTATION_FEE_ITEM = "SVC-CONSULT-OPD"
CONSULTATION_FEE_DESCRIPTION = "OPD Consultation Fee"

# ──────────────────────────────────────────────────
# Account Defaults (fallbacks if company settings missing)
# ──────────────────────────────────────────────────
DEFAULT_INCOME_ACCOUNT_SUFFIX = "Sales - AGH"
DEFAULT_RECEIVABLE_ACCOUNT_SUFFIX = "Debtors - AGH"

# ──────────────────────────────────────────────────
# Cost Center Mapping (Department → Cost Center)
# ──────────────────────────────────────────────────
DEPARTMENT_COST_CENTER_MAP = {
    "Emergency Medicine": "Emergency Department - AGH",
    "OPD": "Outpatient Department - AGH",
    "General Surgery": "Surgery Department - AGH",
    "OB-GYN": "OB-GYN Department - AGH",
    "Pediatrics": "Pediatrics Department - AGH",
    "Internal Medicine": "Internal Medicine Department - AGH",
    "Laboratory": "Laboratory Department - AGH",
    "Pharmacy": "Pharmacy Department - AGH",
    "Radiology": "Radiology Department - AGH",
}

DEFAULT_COST_CENTER_SUFFIX = "Main - AGH"

# ──────────────────────────────────────────────────
# Invoice Settings
# ──────────────────────────────────────────────────
INVOICE_NAMING_SERIES = "ACC-SINV-.YYYY.-"
INVOICE_DUE_DAYS = 0  # Due on receipt for OPD
