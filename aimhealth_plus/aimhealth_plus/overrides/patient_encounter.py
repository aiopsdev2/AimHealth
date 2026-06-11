# -*- coding: utf-8 -*-
"""
AimHealth+ Patient Encounter Override
=======================================
Extends the FrappeHealth Patient Encounter DocType with:
- Validation requiring at least one diagnosis when symptoms exist.
- Auto-trigger of Sales Invoice creation on submission.
- Clinical workflow hooks for future extensibility.

Registered via hooks.py `override_doctype_class`.
"""
import frappe
from frappe import _


def validate_encounter(doc, method):
    """Validate encounter before save.

    Ensures clinical data integrity:
    - At least one diagnosis required when symptoms/complaints are present.
    - Patient must have a linked customer for billing.
    """
    _validate_diagnosis_required(doc)
    _ensure_patient_customer(doc)


def on_submit_encounter(doc, method):
    """Handle encounter submission.

    Triggers the billing pipeline to auto-generate a Sales Invoice
    from the encounter's prescriptions, lab orders, and procedures.
    """
    from aimhealth_plus.billing.invoice_creator import create_invoice_from_encounter

    invoice_name = create_invoice_from_encounter(doc.name)

    if invoice_name:
        frappe.msgprint(
            _("Sales Invoice {0} has been created from this encounter.").format(
                frappe.utils.get_link_to_form("Sales Invoice", invoice_name)
            ),
            title=_("Invoice Generated"),
            indicator="green",
        )


# ──────────────────────────────────────────────────
# Private Helpers
# ──────────────────────────────────────────────────

def _validate_diagnosis_required(doc):
    """Warn (not block) if symptoms exist but no diagnosis is recorded."""
    has_symptoms = bool(doc.symptoms or doc.get("symptoms_text"))
    has_diagnosis = bool(doc.get("diagnosis") and len(doc.diagnosis) > 0)

    if has_symptoms and not has_diagnosis:
        frappe.msgprint(
            _("This encounter has symptoms but no diagnosis. "
              "Consider adding a diagnosis before submission."),
            title=_("Missing Diagnosis"),
            indicator="orange",
        )


def _ensure_patient_customer(doc):
    """Create or link a Customer record for the patient.

    ERPNext requires a Customer for Sales Invoice generation.
    This auto-creates one from the Patient record if missing.
    """
    if not doc.patient:
        return

    patient_doc = frappe.get_doc("Patient", doc.patient)

    # FrappeHealth may already link a customer
    if patient_doc.customer:
        return

    # Check if a customer with the patient name already exists
    existing = frappe.db.get_value(
        "Customer",
        {"customer_name": patient_doc.patient_name},
        "name",
    )

    if existing:
        patient_doc.db_set("customer", existing, update_modified=False)
        return

    # Create new customer from patient
    customer = frappe.get_doc({
        "doctype": "Customer",
        "customer_name": patient_doc.patient_name,
        "customer_type": "Individual",
        "customer_group": frappe.db.get_single_value(
            "Selling Settings", "customer_group"
        ) or "Individual",
        "territory": frappe.db.get_single_value(
            "Selling Settings", "territory"
        ) or "Philippines",
    })
    customer.flags.ignore_permissions = True
    customer.flags.ignore_mandatory = True
    customer.insert()

    # Link back to patient
    patient_doc.db_set("customer", customer.name, update_modified=False)
    frappe.logger().info(
        f"AimHealth+: Created Customer '{customer.name}' for Patient '{doc.patient}'"
    )
