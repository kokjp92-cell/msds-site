
/* ghs-label-entry-20261215 */
(() => {
  if (!/^\/products\/[^/]+\.html$/.test(location.pathname) || document.querySelector("[data-ghs-label-entry]")) return;
  const link = Array.from(document.querySelectorAll("main a.action[target='_blank'][href]")).find(a => {
    const label = a.textContent.trim();
    return a.protocol === "https:" && /(?:MSDS|SDS).*\bPDF\b/i.test(label) && !/(?:영문|English)/i.test(label) && a.parentElement?.tagName === "P";
  });
  if (!link) return;
  const row = document.createElement("p");
  row.dataset.ghsLabelEntry = "20261215";
  row.className = "small-note";
  const action = document.createElement("a");
  action.href = "/ghs-label.html";
  action.textContent = "다운로드한 국문 PDF로 경고표지 만들기";
  row.append(action);
  link.parentElement.after(row);
})();
