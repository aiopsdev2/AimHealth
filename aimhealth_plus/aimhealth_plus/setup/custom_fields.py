# -*- coding: utf-8 -*-
"""
Custom Fields for AimHealth+
=============================
Defines Philippine-specific fields added to FrappeHealth DocTypes.
All fields use the `custom_` prefix and are managed via Frappe's
Custom Field API — zero core modification.

Usage:
    from aimhealth_plus.setup.custom_fields import CUSTOM_FIELDS
    from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
    create_custom_fields(CUSTOM_FIELDS)
"""

# ──────────────────────────────────────────────────
# Patient DocType — Philippine ID & Demographics
# ──────────────────────────────────────────────────
PATIENT_FIELDS = [
    # Section Break: Philippine Government IDs
    {
        "fieldname": "custom_philippine_ids_section",
        "label": "Philippine Government IDs",
        "fieldtype": "Section Break",
        "insert_after": "patient_name",
        "collapsible": 1,
    },
    {
        "fieldname": "custom_philhealth_id",
        "label": "PhilHealth Member ID",
        "fieldtype": "Data",
        "insert_after": "custom_philippine_ids_section",
        "description": "Philippine Health Insurance Corporation member number",
        "unique": 0,
        "in_standard_filter": 1,
    },
    {
        "fieldname": "custom_philhealth_category",
        "label": "PhilHealth Category",
        "fieldtype": "Select",
        "options": "\nMember\nDependent\nIndigent\nSenior Citizen\nSponsored",
        "insert_after": "custom_philhealth_id",
    },
    {
        "fieldname": "custom_philhealth_col_break",
        "fieldtype": "Column Break",
        "insert_after": "custom_philhealth_category",
    },
    {
        "fieldname": "custom_sss_number",
        "label": "SSS Number",
        "fieldtype": "Data",
        "insert_after": "custom_philhealth_col_break",
        "description": "Social Security System number",
    },
    {
        "fieldname": "custom_pagibig_number",
        "label": "Pag-IBIG Number",
        "fieldtype": "Data",
        "insert_after": "custom_sss_number",
        "description": "Home Development Mutual Fund member ID",
    },
    {
        "fieldname": "custom_tin_number",
        "label": "TIN",
        "fieldtype": "Data",
        "insert_after": "custom_pagibig_number",
        "description": "Tax Identification Number",
    },
    # Section Break: Additional Demographics
    {
        "fieldname": "custom_demographics_section",
        "label": "Additional Demographics",
        "fieldtype": "Section Break",
        "insert_after": "custom_tin_number",
        "collapsible": 1,
    },
    {
        "fieldname": "custom_nationality",
        "label": "Nationality",
        "fieldtype": "Data",
        "insert_after": "custom_demographics_section",
        "default": "Filipino",
    },
    {
        "fieldname": "custom_religion",
        "label": "Religion",
        "fieldtype": "Data",
        "insert_after": "custom_nationality",
    },
    {
        "fieldname": "custom_demographics_col_break",
        "fieldtype": "Column Break",
        "insert_after": "custom_religion",
    },
    {
        "fieldname": "custom_civil_status",
        "label": "Civil Status",
        "fieldtype": "Select",
        "options": "\nSingle\nMarried\nWidowed\nSeparated\nDivorced",
        "insert_after": "custom_demographics_col_break",
    },
    {
        "fieldname": "custom_occupation",
        "label": "Occupation",
        "fieldtype": "Data",
        "insert_after": "custom_civil_status",
    },
]

# ──────────────────────────────────────────────────
# Sales Invoice — Encounter Reference Link
# ──────────────────────────────────────────────────
SALES_INVOICE_FIELDS = [
    {
        "fieldname": "custom_encounter_reference",
        "label": "Patient Encounter",
        "fieldtype": "Link",
        "options": "Patient Encounter",
        "insert_after": "patient",
        "read_only": 1,
        "in_standard_filter": 1,
        "description": "Auto-generated from clinical encounter submission",
    },
    {
        "fieldname": "custom_patient_name_display",
        "label": "Patient Name",
        "fieldtype": "Data",
        "insert_after": "custom_encounter_reference",
        "read_only": 1,
        "fetch_from": "custom_encounter_reference.patient_name",
    },
]

# ──────────────────────────────────────────────────
# Combined mapping for create_custom_fields()
# ──────────────────────────────────────────────────
CUSTOM_FIELDS = {
    "Patient": PATIENT_FIELDS,
    "Sales Invoice": SALES_INVOICE_FIELDS,
}
