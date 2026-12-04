
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-year]").forEach(el => el.textContent = new Date().getFullYear());
  const map = {general:"Website inquiry", residential:"Residential inquiry", commercial:"Commercial inquiry", probate:"Probate inquiry"};
  document.querySelectorAll("select[data-subject-sync]").forEach(sel => {
    const form = sel.closest("form");
    const input = form ? form.querySelector('input[name="subject"]') : null;
    const sync = () => { if (input) input.value = map[sel.value] || "Website inquiry"; };
    sel.addEventListener("change", sync); sync();
  });
});

/* Reuse the site's existing GA4 property on pages without an inline tag. */
(function () {
  "use strict";
  var id = "G-7R8TY6GBZ8";
  if (!document.querySelector('script[src*="googletagmanager.com/gtag/js?id="]')) {
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", id);
    var script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
    document.head.appendChild(script);
  }
  document.addEventListener("click", function (event) {
    var link = event.target.closest && event.target.closest("a[href]");
    if (!link || typeof window.gtag !== "function") return;
    var href = link.getAttribute("href") || "";
    var method = href.indexOf("tel:") === 0 ? "phone" :
                 href.indexOf("mailto:") === 0 ? "email" :
                 /(^|\/)contact\.html(?:[?#]|$)/.test(href) ? "contact_page" : null;
    if (!method) return;
    window.gtag("event", "contact_intent", { contact_method: method, page_path: window.location.pathname });
  });
})();
