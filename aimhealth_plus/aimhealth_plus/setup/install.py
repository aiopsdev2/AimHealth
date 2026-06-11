# -*- coding: utf-8 -*-
"""
AimHealth+ Post-Install Setup
===============================
Runs after `bench --site <site> install-app aimhealth_plus`.
Creates custom fields, sets fiscal defaults, and seeds initial data.
"""
import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

from aimhealth_plus.setup.custom_fields import CUSTOM_FIELDS


def after_install():
    """Main post-install entry point called via hooks.py."""
    _create_custom_fields()
    _set_fiscal_defaults()
    _ensure_prerequisites()
    _create_consultation_fee_item()
    frappe.db.commit()
    frappe.msgprint("AimHealth+ setup completed successfully.", alert=True)


def _create_custom_fields():
    """Create Philippine-specific custom fields on Patient and Sales Invoice."""
    create_custom_fields(CUSTOM_FIELDS, update=True)
    frappe.logger().info("AimHealth+: Custom fields created/updated.")


def _ensure_prerequisites():
    """Ensure required Item Groups and UOMs exist."""
    # Ensure UOM "Nos" exists
    if not frappe.db.exists("UOM", "Nos"):
        frappe.get_doc({
            "doctype": "UOM",
            "uom_name": "Nos",
        }).insert(ignore_permissions=True)

    # Ensure Clinical Services item group exists
    groups = ["Medications", "Medical Supplies", "Laboratory Reagents", "Clinical Services"]
    for group_name in groups:
        if not frappe.db.exists("Item Group", group_name):
            frappe.get_doc({
                "doctype": "Item Group",
                "item_group_name": group_name,
                "parent_item_group": "All Item Groups",
                "is_group": 0,
            }).insert(ignore_permissions=True)

    frappe.db.commit()
    frappe.logger().info("AimHealth+: Prerequisites ensured.")


def _set_fiscal_defaults():
    """Configure default fiscal year, currency, and company settings."""
    company_name = frappe.defaults.get_defaults().get("company")
    if not company_name:
        frappe.logger().warning(
            "AimHealth+: No default company set. "
            "Skipping fiscal defaults — configure manually."
        )
        return

    # Ensure PHP is the default currency
    if not frappe.db.exists("Currency", "PHP"):
        frappe.get_doc({
            "doctype": "Currency",
            "currency_name": "PHP",
            "symbol": "₱",
            "fraction": "Centavo",
            "fraction_units": 100,
            "number_format": "#,###.##",
            "enabled": 1,
        }).insert(ignore_permissions=True)

    # Create Fiscal Year 2026 if not exists
    fy_name = "2026"
    if not frappe.db.exists("Fiscal Year", fy_name):
        frappe.get_doc({
            "doctype": "Fiscal Year",
            "year": fy_name,
            "year_start_date": "2026-01-01",
            "year_end_date": "2026-12-31",
            "is_current": 1,
        }).insert(ignore_permissions=True)

    frappe.logger().info("AimHealth+: Fiscal defaults configured.")


def _create_consultation_fee_item():
    """Create a default Consultation Fee service item if not exists."""
    item_code = "SVC-CONSULT-OPD"
    if frappe.db.exists("Item", item_code):
        return

    try:
        frappe.get_doc({
            "doctype": "Item",
            "item_code": item_code,
            "item_name": "OPD Consultation Fee",
            "item_group": "Clinical Services",
            "stock_uom": "Nos",
            "is_stock_item": 0,
            "is_sales_item": 1,
            "standard_rate": 500,
            "description": "Standard outpatient consultation fee.",
        }).insert(ignore_permissions=True)
        frappe.logger().info("AimHealth+: Consultation Fee item created.")
    except Exception as e:
        frappe.logger().warning(
            f"AimHealth+: Could not create consultation fee item: {e}. "
            "Run setup wizard first, then run bench migrate."
        )
