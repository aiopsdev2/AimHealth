# -*- coding: utf-8 -*-
"""
AimHealth+ Invoice Creator
============================
Auto-generates a Sales Invoice from a submitted Patient Encounter.

Maps encounter child tables → invoice line items:
  - Drug Prescriptions  → medication items
  - Lab Test Orders      → lab service items
  - Procedure Orders     → procedure service items
  - Consultation Fee     → fixed OPD fee

Called from `overrides/patient_encounter.py` on_submit event.
"""
import frappe
from frappe import _
from frappe.utils import today, add_days

from aimhealth_plus.billing.constants import (
    CONSULTATION_FEE_ITEM,
    DEFAULT_COST_CENTER_SUFFIX,
    DEPARTMENT_COST_CENTER_MAP,
    INVOICE_DUE_DAYS,
    INVOICE_NAMING_SERIES,
)


def create_invoice_from_encounter(encounter_name):
    """Create a Sales Invoice from a Patient Encounter.

    Args:
        encounter_name: Name of the submitted Patient Encounter.

    Returns:
        str: Name of the created Sales Invoice, or None if skipped.
    """
    encounter = frappe.get_doc("Patient Encounter", encounter_name)

    # Guard: only generate for submitted encounters
    if encounter.docstatus != 1:
        return None

    # Guard: check for existing invoice
    existing = frappe.db.get_value(
        "Sales Invoice",
        {"custom_encounter_reference": encounter_name, "docstatus": ["!=", 2]},
        "name",
    )
    if existing:
        frappe.logger().info(
            f"AimHealth+: Invoice {existing} already exists for {encounter_name}"
        )
        return existing

    # Build invoice
    customer = _get_customer(encounter)
    if not customer:
        frappe.throw(
            _("Cannot generate invoice: Patient {0} has no linked Customer.").format(
                encounter.patient
            )
        )

    company = frappe.defaults.get_defaults().get("company")
    cost_center = _resolve_cost_center(encounter, company)
    income_account = _get_income_account(company)

    items = []
    items.extend(_map_consultation_fee(income_account, cost_center))
    items.extend(_map_drug_prescriptions(encounter, income_account, cost_center))
    items.extend(_map_lab_orders(encounter, income_account, cost_center))
    items.extend(_map_procedure_orders(encounter, income_account, cost_center))

    if not items:
        frappe.logger().info(
            f"AimHealth+: No billable items for encounter {encounter_name}"
        )
        return None

    invoice = frappe.get_doc({
        "doctype": "Sales Invoice",
        "naming_series": INVOICE_NAMING_SERIES,
        "patient": encounter.patient,
        "customer": customer,
        "company": company,
        "posting_date": today(),
        "due_date": add_days(today(), INVOICE_DUE_DAYS),
        "currency": "PHP",
        "custom_encounter_reference": encounter_name,
        "items": items,
        "cost_center": cost_center,
    })

    invoice.flags.ignore_permissions = True
    invoice.flags.ignore_mandatory = True
    invoice.insert()

    frappe.logger().info(
        f"AimHealth+: Created Sales Invoice {invoice.name} "
        f"from encounter {encounter_name} with {len(items)} items"
    )

    return invoice.name


# ──────────────────────────────────────────────────
# Item Mapping Functions
# ──────────────────────────────────────────────────

def _map_consultation_fee(income_account, cost_center):
    """Add the standard OPD consultation fee line item."""
    if not frappe.db.exists("Item", CONSULTATION_FEE_ITEM):
        frappe.logger().warning(
            f"AimHealth+: Consultation fee item '{CONSULTATION_FEE_ITEM}' not found"
        )
        return []

    rate = frappe.db.get_value("Item", CONSULTATION_FEE_ITEM, "standard_rate") or 500

    return [{
        "item_code": CONSULTATION_FEE_ITEM,
        "item_name": "OPD Consultation Fee",
        "description": "Physician consultation fee",
        "qty": 1,
        "rate": rate,
        "income_account": income_account,
        "cost_center": cost_center,
    }]


def _map_drug_prescriptions(encounter, income_account, cost_center):
    """Map Drug Prescription child table rows to invoice items."""
    items = []
    prescriptions = encounter.get("drug_prescription") or []

    for rx in prescriptions:
        item_code = _resolve_drug_item(rx)
        if not item_code:
            continue

        rate = frappe.db.get_value("Item", item_code, "standard_rate") or 0
        qty = _parse_quantity(rx)

        items.append({
            "item_code": item_code,
            "item_name": rx.get("drug_name") or item_code,
            "description": _build_rx_description(rx),
            "qty": qty,
            "rate": rate,
            "income_account": income_account,
            "cost_center": cost_center,
        })

    return items


def _map_lab_orders(encounter, income_account, cost_center):
    """Map Lab Test Prescription child table rows to invoice items."""
    items = []
    lab_orders = encounter.get("lab_test_prescription") or []

    for lab in lab_orders:
        template = lab.get("lab_test_code")
        if not template:
            continue

        # Get rate from Lab Test Template
        rate = frappe.db.get_value(
            "Lab Test Template", template, "lab_test_rate"
        ) or 0

        # Use the template name as item description
        lab_name = frappe.db.get_value(
            "Lab Test Template", template, "lab_test_name"
        ) or template

        items.append({
            "item_code": _get_or_create_service_item(template, lab_name, rate),
            "item_name": lab_name,
            "description": f"Laboratory Test: {lab_name}",
            "qty": 1,
            "rate": rate,
            "income_account": income_account,
            "cost_center": cost_center,
        })

    return items


def _map_procedure_orders(encounter, income_account, cost_center):
    """Map Procedure Prescription child table rows to invoice items."""
    items = []
    procedures = encounter.get("procedure_prescription") or []

    for proc in procedures:
        template = proc.get("procedure")
        if not template:
            continue

        rate = frappe.db.get_value(
            "Clinical Procedure Template", template, "rate"
        ) or 0

        proc_name = frappe.db.get_value(
            "Clinical Procedure Template", template, "template"
        ) or template

        items.append({
            "item_code": _get_or_create_service_item(template, proc_name, rate),
            "item_name": proc_name,
            "description": f"Clinical Procedure: {proc_name}",
            "qty": 1,
            "rate": rate,
            "income_account": income_account,
            "cost_center": cost_center,
        })

    return items


# ──────────────────────────────────────────────────
# Private Helpers
# ──────────────────────────────────────────────────

def _get_customer(encounter):
    """Resolve the Customer linked to the encounter's patient."""
    if not encounter.patient:
        return None
    return frappe.db.get_value("Patient", encounter.patient, "customer")


def _resolve_cost_center(encounter, company):
    """Resolve cost center from the encounter's department."""
    department = encounter.get("medical_department") or ""
    mapped = DEPARTMENT_COST_CENTER_MAP.get(department)

    if mapped and frappe.db.exists("Cost Center", mapped):
        return mapped

    # Fallback to default
    default = f"{DEFAULT_COST_CENTER_SUFFIX}"
    if frappe.db.exists("Cost Center", default):
        return default

    # Last resort: first cost center in company
    return frappe.db.get_value(
        "Cost Center", {"company": company, "is_group": 0}, "name"
    )


def _get_income_account(company):
    """Get the default income account for the company."""
    account = frappe.db.get_value(
        "Company", company, "default_income_account"
    )
    if account:
        return account

    # Fallback: search for a Sales account
    return frappe.db.get_value(
        "Account",
        {"company": company, "account_type": "Income Account", "is_group": 0},
        "name",
    )


def _resolve_drug_item(rx):
    """Resolve an Item code from a Drug Prescription row.

    FrappeHealth stores drug_code or drug_name. We try to match
    against our clinical items catalog.
    """
    drug_code = rx.get("drug_code")
    if drug_code and frappe.db.exists("Item", drug_code):
        return drug_code

    drug_name = rx.get("drug_name")
    if drug_name:
        item = frappe.db.get_value(
            "Item",
            {"item_name": ["like", f"%{drug_name}%"], "item_group": "Medications"},
            "name",
        )
        if item:
            return item

    return None


def _parse_quantity(rx):
    """Parse quantity from prescription dosage fields."""
    qty = rx.get("quantity") or rx.get("get_qty") or 1
    try:
        return max(1, int(float(qty)))
    except (ValueError, TypeError):
        return 1


def _build_rx_description(rx):
    """Build a human-readable description from prescription details."""
    parts = []
    if rx.get("drug_name"):
        parts.append(rx.drug_name)
    if rx.get("dosage"):
        parts.append(rx.dosage)
    if rx.get("period"):
        parts.append(f"for {rx.period}")
    return " — ".join(parts) if parts else "Medication"


def _get_or_create_service_item(code, name, rate):
    """Get existing service item or create one for lab/procedure charges."""
    # Sanitize code for Item naming
    item_code = f"SVC-{code}".replace(" ", "-").upper()[:140]

    if frappe.db.exists("Item", item_code):
        return item_code

    frappe.get_doc({
        "doctype": "Item",
        "item_code": item_code,
        "item_name": name,
        "item_group": "Clinical Services",
        "stock_uom": "Nos",
        "is_stock_item": 0,
        "is_sales_item": 1,
        "standard_rate": rate,
        "description": f"Clinical service: {name}",
    }).insert(ignore_permissions=True)

    return item_code
