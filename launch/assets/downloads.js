// Static documents can outlive CI artifacts. Keep the run as the no-JS fallback.
// This is a display guard. A maintainer must still verify availability before release.
for (const link of document.querySelectorAll("[data-artifact]")) {
  const run = link.href;
  const update = () => {
    if (Date.now() < Date.parse(link.dataset.expires)) {
      link.href = run + "/artifacts/" + link.dataset.artifact;
      link.textContent = link.dataset.label + " ↓";
    } else {
      link.href = run;
      link.textContent = document.documentElement.lang === "en"
        ? "Preview expired · View run ↗" : "预览包已过期 · 查看记录 ↗";
    }
  };
  update();
  window.addEventListener("pageshow", update);
  link.addEventListener("click", update);
  link.addEventListener("focus", update);
}
