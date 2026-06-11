/**
 * ═══════════════════════════════════════════════════════════════
 *  AimHealth+ — Sales Invoice Client Script
 *  Loaded via hooks.py `doctype_js["Sales Invoice"]`
 * ═══════════════════════════════════════════════════════════════
 *
 *  Enhances the ERPNext Sales Invoice form with:
 *  - "View Encounter" button linking to the source clinical encounter.
 *  - Quick payment mode buttons for OPD cashier workflow.
 *  - Patient info display in the invoice header.
 */

frappe.ui.form.on("Sales Invoice", {

  refresh: function (frm) {
    _add_encounter_button(frm);
    _add_payment_shortcuts(frm);
    _show_patient_info(frm);
  },

});

// ──────────────────────────────────────────────────
// Encounter Link Button
// ──────────────────────────────────────────────────

function _add_encounter_button(frm) {
  if (!frm.doc.custom_encounter_reference) return;

  frm.add_custom_button(
    __("View Encounter"),
    function () {
      frappe.set_route(
        "Form",
        "Patient Encounter",
        frm.doc.custom_encounter_reference
      );
    },
    __("Clinical")
  );
}

// ──────────────────────────────────────────────────
// Quick Payment Buttons
// ──────────────────────────────────────────────────

function _add_payment_shortcuts(frm) {
  // Only show for submitted, unpaid invoices
  if (frm.doc.docstatus !== 1) return;
  if (frm.doc.outstanding_amount <= 0) return;

  var modes = ["Cash", "PhilHealth", "HMO"];

  modes.forEach(function (mode) {
    frm.add_custom_button(
      __("Pay via {0}", [mode]),
      function () {
        _create_payment(frm, mode);
      },
      __("Payment")
    );
  });
}

function _create_payment(frm, mode_of_payment) {
  frappe.call({
    method: "erpnext.accounts.doctype.payment_entry.payment_entry.get_payment_entry",
    args: {
      dt: "Sales Invoice",
      dn: frm.doc.name,
    },
    callback: function (r) {
      if (!r.message) return;

      var payment = r.message;
      payment.mode_of_payment = mode_of_payment;

      // Open the Payment Entry form pre-filled
      var doc = frappe.model.sync(payment);
      frappe.set_route("Form", doc[0].doctype, doc[0].name);

      frappe.show_alert({
        message: __("Payment Entry created for {0}. Review and submit.", [
          AimHealthPlus.formatPHP(frm.doc.outstanding_amount),
        ]),
        indicator: "blue",
      }, 5);
    },
  });
}

// ──────────────────────────────────────────────────
// Patient Info Display
// ──────────────────────────────────────────────────

function _show_patient_info(frm) {
  if (!frm.doc.patient) return;

  frappe.call({
    method: "frappe.client.get_value",
    args: {
      doctype: "Patient",
      filters: { name: frm.doc.patient },
      fieldname: ["patient_name", "custom_philhealth_id", "custom_philhealth_category"],
    },
    callback: function (r) {
      if (!r.message) return;

      var parts = [r.message.patient_name];
      if (r.message.custom_philhealth_id) {
        parts.push(
          "PhilHealth: " +
          r.message.custom_philhealth_id +
          " (" + (r.message.custom_philhealth_category || "Member") + ")"
        );
      }

      frm.dashboard.set_headline(parts.join(" | "));
    },
  });
}
