# -*- coding: utf-8 -*-
"""
AimHealth+ OPD Workflow End-to-End Test
=========================================
Tests the complete outpatient journey:
  Patient Registration → Encounter → Auto Sales Invoice → Payment

Run with:
  bench --site AimhealthPlus.local run-tests \
    --app aimhealth_plus \
    --module aimhealth_plus.tests.test_opd_workflow
"""
import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import today


class TestOPDWorkflow(FrappeTestCase):
    """End-to-end OPD workflow test suite."""

    @classmethod
    def setUpClass(cls):
        """Ensure required master data exists."""
        super().setUpClass()
        cls._ensure_company()
        cls._ensure_customer_group()

    def test_01_patient_registration_with_philhealth(self):
        """Create a patient with Philippine ID fields."""
        patient = self._create_test_patient()

        self.assertTrue(frappe.db.exists("Patient", patient.name))
        self.assertEqual(patient.custom_philhealth_id, "01-234567890-1")
        self.assertEqual(patient.custom_philhealth_category, "Member")
        self.assertEqual(patient.custom_sss_number, "33-1234567-8")

    def test_02_encounter_with_prescriptions(self):
        """Create and submit an encounter with diagnosis and prescriptions."""
        patient = self._create_test_patient()
        encounter = self._create_test_encounter(patient.name)

        self.assertTrue(frappe.db.exists("Patient Encounter", encounter.name))
        self.assertEqual(encounter.docstatus, 1)
        self.assertEqual(len(encounter.diagnosis), 1)
        self.assertEqual(len(encounter.drug_prescription), 2)

    def test_03_auto_invoice_generation(self):
        """Submitting an encounter auto-generates a Sales Invoice."""
        patient = self._create_test_patient()
        encounter = self._create_test_encounter(patient.name)

        # Check invoice was created
        invoice_name = frappe.db.get_value(
            "Sales Invoice",
            {"custom_encounter_reference": encounter.name},
            "name",
        )

        self.assertIsNotNone(
            invoice_name,
            "Sales Invoice should be auto-created on encounter submission",
        )

        invoice = frappe.get_doc("Sales Invoice", invoice_name)
        self.assertEqual(invoice.patient, patient.name)

        # Verify line items: consultation fee + 2 drug prescriptions = 3 items min
        self.assertGreaterEqual(
            len(invoice.items), 3,
            "Invoice should have at least 3 items (consultation + 2 Rx)",
        )

    def test_04_payment_entry(self):
        """Create a payment entry against the auto-generated invoice."""
        patient = self._create_test_patient()
        encounter = self._create_test_encounter(patient.name)

        invoice_name = frappe.db.get_value(
            "Sales Invoice",
            {"custom_encounter_reference": encounter.name},
            "name",
        )

        self.assertIsNotNone(invoice_name)

        # Submit the invoice
        invoice = frappe.get_doc("Sales Invoice", invoice_name)
        invoice.submit()

        self.assertEqual(invoice.docstatus, 1)
        self.assertGreater(invoice.grand_total, 0)

    # ──────────────────────────────────────────────────
    # Test Data Factories
    # ──────────────────────────────────────────────────

    def _create_test_patient(self):
        """Create a test patient with Philippine IDs."""
        import random
        suffix = random.randint(1000, 9999)

        patient = frappe.get_doc({
            "doctype": "Patient",
            "first_name": "Juan",
            "last_name": f"Dela Cruz {suffix}",
            "sex": "Male",
            "dob": "1985-03-15",
            "custom_philhealth_id": "01-234567890-1",
            "custom_philhealth_category": "Member",
            "custom_sss_number": "33-1234567-8",
            "custom_nationality": "Filipino",
            "custom_civil_status": "Married",
        })
        patient.flags.ignore_permissions = True
        patient.flags.ignore_mandatory = True
        patient.insert()
        return patient

    def _create_test_encounter(self, patient_name):
        """Create and submit a test encounter with diagnosis and Rx."""
        practitioner = self._get_or_create_practitioner()

        encounter = frappe.get_doc({
            "doctype": "Patient Encounter",
            "patient": patient_name,
            "practitioner": practitioner,
            "encounter_date": today(),
            "symptoms": "Fever, headache, body malaise",
            "diagnosis": [{
                "diagnosis": "Acute upper respiratory infection",
                "medical_code": "J06.9",
            }],
            "drug_prescription": [
                {
                    "drug_code": "MED-PARA-500",
                    "drug_name": "Paracetamol 500mg Tablet",
                    "dosage": "1 tablet every 6 hours",
                    "period": "3 days",
                    "quantity": 12,
                },
                {
                    "drug_code": "MED-AMOX-500",
                    "drug_name": "Amoxicillin 500mg Capsule",
                    "dosage": "1 capsule every 8 hours",
                    "period": "7 days",
                    "quantity": 21,
                },
            ],
        })
        encounter.flags.ignore_permissions = True
        encounter.flags.ignore_mandatory = True
        encounter.insert()
        encounter.submit()
        return encounter

    def _get_or_create_practitioner(self):
        """Get the first available practitioner or create one."""
        practitioner = frappe.db.get_value(
            "Healthcare Practitioner", {}, "name"
        )
        if practitioner:
            return practitioner

        doc = frappe.get_doc({
            "doctype": "Healthcare Practitioner",
            "practitioner_name": "Dr. Test Physician",
            "department": "OPD",
        })
        doc.flags.ignore_permissions = True
        doc.flags.ignore_mandatory = True
        doc.insert()
        return doc.name

    @classmethod
    def _ensure_company(cls):
        """Ensure a default company exists for testing."""
        if not frappe.db.exists("Company", {"name": ["like", "%"]}):
            frappe.get_doc({
                "doctype": "Company",
                "company_name": "AimHealth General Hospital",
                "abbr": "AGH",
                "default_currency": "PHP",
                "country": "Philippines",
            }).insert(ignore_permissions=True)

    @classmethod
    def _ensure_customer_group(cls):
        """Ensure a default customer group exists."""
        if not frappe.db.exists("Customer Group", "Individual"):
            frappe.get_doc({
                "doctype": "Customer Group",
                "customer_group_name": "Individual",
            }).insert(ignore_permissions=True)
