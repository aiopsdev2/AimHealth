/**
 * ═══════════════════════════════════════════════════════════════
 *  AimHealth+ Global Client Scripts
 *  Version: 0.1.0
 * ═══════════════════════════════════════════════════════════════
 *
 *  Loaded globally via hooks.py `app_include_js`.
 *  Contains app-wide UI enhancements, shortcuts, and
 *  client-side utilities.
 */

// Namespace
window.AimHealthPlus = window.AimHealthPlus || {};

/**
 * App initialization — runs when Frappe is ready.
 */
$(document).ready(function () {
  AimHealthPlus.init();
});

AimHealthPlus.init = function () {
  // Add AimHealth+ body class for CSS scoping
  $("body").addClass("aimhealth-plus");

  // Set page title suffix
  AimHealthPlus.setBrandSuffix();

  // Register global keyboard shortcuts
  AimHealthPlus.registerShortcuts();
};

/**
 * Append hospital brand to page title.
 */
AimHealthPlus.setBrandSuffix = function () {
  var currentTitle = document.title;
  if (currentTitle && !currentTitle.includes("AimHealth")) {
    document.title = currentTitle + " | AimHealth+";
  }
};

/**
 * Global keyboard shortcuts for clinical workflows.
 *
 * Ctrl+Shift+P  → Quick Patient Search
 * Ctrl+Shift+E  → New Encounter
 * Ctrl+Shift+V  → New Vital Signs
 */
AimHealthPlus.registerShortcuts = function () {
  frappe.ui.keys.add_shortcut({
    shortcut: "ctrl+shift+p",
    action: function () {
      frappe.set_route("List", "Patient");
    },
    description: "Quick Patient Search",
    page: frappe.pages[""],
  });

  frappe.ui.keys.add_shortcut({
    shortcut: "ctrl+shift+e",
    action: function () {
      frappe.new_doc("Patient Encounter");
    },
    description: "New Patient Encounter",
    page: frappe.pages[""],
  });

  frappe.ui.keys.add_shortcut({
    shortcut: "ctrl+shift+v",
    action: function () {
      frappe.new_doc("Vital Signs");
    },
    description: "Record Vital Signs",
    page: frappe.pages[""],
  });
};

/**
 * Utility: Format Philippine Peso amounts.
 *
 * @param {number} amount - The numeric amount.
 * @returns {string} Formatted string like "₱ 1,500.00"
 */
AimHealthPlus.formatPHP = function (amount) {
  if (typeof amount !== "number") {
    amount = parseFloat(amount) || 0;
  }
  return (
    "₱ " +
    amount.toLocaleString("en-PH", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    })
  );
};

/**
 * Utility: Show a clinical-style alert banner.
 *
 * @param {string} message - Alert message.
 * @param {string} level - One of: "success", "warning", "critical", "info".
 */
AimHealthPlus.clinicalAlert = function (message, level) {
  var colorMap = {
    success: { bg: "#ECFDF5", text: "#10B981", icon: "check-circle" },
    warning: { bg: "#FFFBEB", text: "#F59E0B", icon: "alert-triangle" },
    critical: { bg: "#FEF2F2", text: "#EF4444", icon: "alert-octagon" },
    info: { bg: "#EFF6FF", text: "#3B82F6", icon: "info" },
  };

  var style = colorMap[level] || colorMap.info;

  frappe.show_alert(
    {
      message: message,
      indicator: level === "critical" ? "red" : level === "warning" ? "orange" : level === "success" ? "green" : "blue",
    },
    level === "critical" ? 10 : 5
  );
};
