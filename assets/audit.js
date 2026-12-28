"use strict";
(() => {
  const selectors = Array.from(document.querySelectorAll("select[data-audit]"));
  const states = ["yes", "partial", "no", "unknown", "na"];
  function refresh() {
    const counts = Object.fromEntries(states.map(s => [s, 0]));
    selectors.forEach(s => { if (states.includes(s.value)) counts[s.value]++; });
    states.forEach(s => { const el = document.querySelector('[data-count="' + s + '"]'); if (el) el.textContent = String(counts[s]); });
  }
  selectors.forEach(s => s.addEventListener("change", refresh));
  const reset = document.getElementById("reset-audit");
  if (reset) reset.addEventListener("click", () => { selectors.forEach(s => { s.value = "unknown"; }); refresh(); });
  const button = document.getElementById("export-audit");
  if (button) button.addEventListener("click", () => {
    const rows = ["item_id,status", ...selectors.map(s => s.dataset.audit + "," + (states.includes(s.value) ? s.value : "unknown"))];
    const blob = new Blob([rows.join("\r\n") + "\r\n"], {type:"text/csv;charset=utf-8"});
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url; link.download = "ancora-audit.csv"; document.body.append(link); link.click(); link.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
  document.querySelectorAll("[data-print]").forEach(b => b.addEventListener("click", () => {
    const section = b.dataset.print;
    if (!["plan", "review", "audit"].includes(section)) return;
    document.body.classList.remove("print-plan", "print-review", "print-audit");
    document.body.classList.add("print-" + section);
    window.print();
  }));
  window.addEventListener("afterprint", () => document.body.classList.remove("print-plan", "print-review", "print-audit"));
  refresh();
  document.querySelectorAll(".requires-js").forEach(el => { el.hidden = false; });
})();
