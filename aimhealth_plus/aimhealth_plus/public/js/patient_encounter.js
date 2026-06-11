/**
 * ═══════════════════════════════════════════════════════════════
 *  AimHealth+ — Patient Encounter Client Script
 *  Loaded via hooks.py `doctype_js["Patient Encounter"]`
 * ═══════════════════════════════════════════════════════════════
 *
 *  Enhances the FrappeHealth Patient Encounter form with:
 *  - Auto-populate patient demographics on selection.
 *  - Quick Vitals toolbar button.
 *  - ICD-10 diagnosis code search improvement.
 *  - Visual encounter summary before submission.
 */

frappe.ui.form.on("Patient Encounter", {

  refresh: function (frm) {
    _add_toolbar_buttons(frm);
    _style_encounter_header(frm);
  },

  patient: function (frm) {
    _fetch_patient_details(frm);
  },

  before_submit: function (frm) {
    _show_encounter_summary(frm);
  },

});

// ──────────────────────────────────────────────────
// Toolbar Enhancements
// ──────────────────────────────────────────────────

function _add_toolbar_buttons(frm) {
  if (frm.is_new()) return;

  // Quick Vitals button
  if (!frm.doc.docstatus) {
    frm.add_custom_button(
      __("Record Vitals"),
      function () {
        frappe.route_options = { patient: frm.doc.patient };
        frappe.new_doc("Vital Signs");
      },
      __("Clinical")
    );
  }

  // View Invoice button (if submitted and invoice exists)
  if (frm.doc.docstatus === 1) {
    frappe.call({
      method: "frappe.client.get_list",
      args: {
        doctype: "Sales Invoice",
        filters: { custom_encounter_reference: frm.doc.name },
        fields: ["name"],
        limit_page_length: 1,
      },
      callback: function (r) {
        if (r.message && r.message.length > 0) {
          frm.add_custom_button(
            __("View Invoice"),
            function () {
              frappe.set_route("Form", "Sales Invoice", r.message[0].name);
            },
            __("Billing")
          );
        }
      },
    });
  }
}

// ──────────────────────────────────────────────────
// Patient Details Auto-Fill
// ──────────────────────────────────────────────────

function _fetch_patient_details(frm) {
  if (!frm.doc.patient) return;

  frappe.call({
    method: "frappe.client.get",
    args: {
      doctype: "Patient",
      name: frm.doc.patient,
    },
    callback: function (r) {
      if (!r.message) return;
      var patient = r.message;

      // Show PhilHealth info in a banner if available
      if (patient.custom_philhealth_id) {
        var category = patient.custom_philhealth_category || "Member";
        frm.dashboard.set_headline(
          __("PhilHealth: {0} ({1})", [
            patient.custom_philhealth_id,
            category,
          ])
        );
      }
    },
  });
}

// ──────────────────────────────────────────────────
// Encounter Header Styling
// ──────────────────────────────────────────────────

function _style_encounter_header(frm) {
  if (!frm.doc.patient_name) return;

  // Add patient age/gender to subtitle
  var parts = [];
  if (frm.doc.patient_age) parts.push(frm.doc.patient_age);
  if (frm.doc.patient_sex) parts.push(frm.doc.patient_sex);

  if (parts.length > 0) {
    frm.set_intro(
      __("Patient: {0} — {1}", [frm.doc.patient_name, parts.join(", ")])
    );
  }
}

// ──────────────────────────────────────────────────
// Pre-Submit Summary
// ──────────────────────────────────────────────────

function _show_encounter_summary(frm) {
  var items = [];

  // Count diagnoses
  var dx_count = (frm.doc.diagnosis || []).length;
  if (dx_count > 0) {
    items.push(__("{0} diagnosis(es)", [dx_count]));
  }

  // Count prescriptions
  var rx_count = (frm.doc.drug_prescription || []).length;
  if (rx_count > 0) {
    items.push(__("{0} prescription(s)", [rx_count]));
  }

  // Count lab orders
  var lab_count = (frm.doc.lab_test_prescription || []).length;
  if (lab_count > 0) {
    items.push(__("{0} lab order(s)", [lab_count]));
  }

  // Count procedure orders
  var proc_count = (frm.doc.procedure_prescription || []).length;
  if (proc_count > 0) {
    items.push(__("{0} procedure(s)", [proc_count]));
  }

  if (items.length > 0) {
    frappe.show_alert({
      message: __("Submitting encounter with: {0}. A Sales Invoice will be generated.", [
        items.join(", "),
      ]),
      indicator: "blue",
    }, 7);
  }
}
