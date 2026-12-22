import re
from pathlib import Path

MARKER_START = "<!-- ALERTE_CONVOCATION_PATCH_START -->"
MARKER_END = "<!-- ALERTE_CONVOCATION_PATCH_END -->"

PATCH_BLOCK = f"""{MARKER_START}
<div id="modal-alerte-convoc" class="modal-backdrop hidden" role="dialog" aria-modal="true" style="z-index:100000;">
  <div class="modal-box" style="max-width:500px;">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
      <h3 style="margin:0;">Signalement Comportement / Alerte</h3>
      <button type="button" id="btn-close-alerte-convoc" style="border:none; background:#ef4444; color:#fff; padding:4px 10px; border-radius:5px; cursor:pointer;">X</button>
    </div>
    <p id="alerte-convoc-target" style="font-size:0.9rem; font-weight:600; color:#1e3a8a; background:#eff6ff; padding:8px 10px; border-radius:6px; margin-bottom:12px;"></p>

    <form id="form-alerte-convoc" class="ctk-form">
      <div class="form-row">
        <label for="alerte-convoc-type">Type de comportement :</label>
        <select id="alerte-convoc-type" class="ctk-select" required>
          <option value="Bavardage excessif / Perturbation du cours">Bavardage excessif / Perturbation du cours</option>
          <option value="Dispute / Altercation en classe">Dispute / Altercation en classe</option>
          <option value="Refus de travailler / Non-respect des consignes">Refus de travailler / Non-respect des consignes</option>
          <option value="Utilisation non autorisee du materiel / telephone">Utilisation non autorisee du materiel / telephone</option>
          <option value="Degradation du materiel informatique">Degradation du materiel informatique</option>
          <option value="Retards repetes / Absence non justifiee">Retards repetes / Absence non justifiee</option>
          <option value="Autre comportement a signaler">Autre comportement a signaler</option>
        </select>
      </div>

      <div class="form-row">
        <label for="alerte-convoc-decision">Suite a donner :</label>
        <select id="alerte-convoc-decision" class="ctk-select">
          <option value="Avertissement verbal">Avertissement verbal</option>
          <option value="Convocation des parents">Convocation des parents</option>
          <option value="Rapport au Conseil de classe">Rapport au Conseil de classe</option>
        </select>
      </div>

      <div class="form-row">
        <label for="alerte-convoc-note">Observation :</label>
        <textarea id="alerte-convoc-note" class="ctk-input" rows="3" placeholder="Details de l'incident..."></textarea>
      </div>

      <div id="alerte-convoc-history" style="max-height:120px; overflow-y:auto; font-size:0.82rem; background:#f8fafc; border:1px solid #e2e8f0; border-radius:6px; padding:8px; margin-bottom:10px;"></div>

      <div class="modal-actions" style="flex-wrap:wrap; gap:8px;">
        <button type="button" id="btn-print-alerte-convoc" class="btn-outline" style="background:#0f766e; color:#fff; border-color:#0f766e;">Imprimer (Administration)</button>
        <button type="button" id="btn-cancel-alerte-convoc" class="btn-outline">Fermer</button>
        <button type="submit" class="btn-primary" style="background:#dc2626; border-color:#dc2626;">Enregistrer l'alerte</button>
      </div>
    </form>
  </div>
</div>

<script>
(function () {{
  const STORAGE_KEY = "gn_alertes_convocation_v1";
  let currentKey = "";
  let currentLabel = "";
  let lastSavedRecord = null;
  let running = false;
  let timer = null;

  function loadStore() {{
    try {{ return JSON.parse(localStorage.getItem(STORAGE_KEY) || "{{}}"); }}
    catch (e) {{ return {{}}; }}
  }}

  function saveStore(data) {{
    localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
  }}

  function escapeHtml(str) {{
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }}

  function getMetaHeader() {{
    const school = (document.getElementById("sidebar-school") || {{}}).textContent || "Lycée Ibn Al-Yassamine";
    const year = (document.getElementById("sidebar-meta-year") || {{}}).textContent || "Année : 2026/2027 | Informatique";
    const prof = (document.getElementById("sidebar-meta-prof") || {{}}).textContent || "Prof : ELYAAG";
    return {{ school: school.trim(), year: year.trim(), prof: prof.trim() }};
  }}

  function extractContext(btn) {{
    const row = btn.closest("tr, .alerte-row, .alert-card, li, .card, div");
    const txt = row ? (row.innerText || "").replace(/\\s+/g, " ").trim() : "";
    const massarMatch = txt.match(/\\b[A-Z]?\\d{{7,}}\\b/);
    const key = (massarMatch && massarMatch[0]) || txt.slice(0, 60) || "eleve";
    const label = txt.slice(0, 90) || "Eleve selectionne";
    return {{ key, label }};
  }}

  function renderHistory(key) {{
    const box = document.getElementById("alerte-convoc-history");
    if (!box) return;
    const list = loadStore()[key] || [];
    if (!list.length) {{
      box.innerHTML = "<span style='color:#64748b;'>Aucun signalement enregistre.</span>";
      return;
    }}
    box.innerHTML = list.map((item, i) =>
      `<div style="padding:4px 0; border-bottom:1px dashed #cbd5e1;">
        <strong>${{i + 1}}. [${{escapeHtml(item.date)}}]</strong> ${{escapeHtml(item.type)}} - <em>${{escapeHtml(item.decision)}}</em>
        ${{item.note ? `<br/><span style="color:#475569;">${{escapeHtml(item.note)}}</span>` : ""}}
      </div>`
    ).join("");
  }}

  function printAlerteFiche() {{
    const meta = getMetaHeader();
    const list = loadStore()[currentKey] || [];
    const typeVal = (document.getElementById("alerte-convoc-type") || {{}}).value || "";
    const decisionVal = (document.getElementById("alerte-convoc-decision") || {{}}).value || "";
    const noteVal = ((document.getElementById("alerte-convoc-note") || {{}}).value || "").trim();
    const active = lastSavedRecord || {{
      date: new Date().toLocaleDateString("fr-FR"),
      type: typeVal,
      decision: decisionVal,
      note: noteVal
    }};

    const historyRows = list.map((item, idx) =>
      `<tr>
        <td>${{idx + 1}}</td>
        <td>${{escapeHtml(item.date)}}</td>
        <td>${{escapeHtml(item.type)}}</td>
        <td>${{escapeHtml(item.decision)}}</td>
        <td>${{escapeHtml(item.note || "-")}}</td>
      </tr>`
    ).join("");

    const win = window.open("", "_blank", "width=820,height=700");
    if (!win) {{
      alert("Autorisez les popups pour imprimer la fiche administrative.");
      return;
    }}

    win.document.write(`<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8" />
  <title>Fiche Comportement - Administration</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 28px; color: #111827; }}
    .header {{ border-bottom: 2px solid #1e3a8a; padding-bottom: 10px; margin-bottom: 18px; }}
    .title {{ text-align: center; font-size: 1.3rem; font-weight: 700; margin: 16px 0; text-transform: uppercase; }}
    .box {{ border: 1px solid #cbd5e1; border-radius: 6px; padding: 14px; background: #f8fafc; margin-bottom: 18px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.9rem; }}
    th, td {{ border: 1px solid #cbd5e1; padding: 8px; text-align: left; }}
    th {{ background: #eff6ff; }}
    .sign {{ display: flex; justify-content: space-between; margin-top: 42px; font-weight: 700; }}
  </style>
</head>
<body>
  <div class="header">
    <div><strong>${{escapeHtml(meta.school)}}</strong></div>
    <div>${{escapeHtml(meta.year)}} — ${{escapeHtml(meta.prof)}}</div>
  </div>
  <div class="title">Fiche de Signalement de Comportement (Administration)</div>
  <div class="box">
    <p><strong>Eleve :</strong> ${{escapeHtml(currentLabel || currentKey)}}</p>
    <p><strong>Date :</strong> ${{escapeHtml(active.date)}}</p>
    <p><strong>Type de comportement :</strong> ${{escapeHtml(active.type)}}</p>
    <p><strong>Suite a donner :</strong> ${{escapeHtml(active.decision)}}</p>
    <p><strong>Observation :</strong> ${{escapeHtml(active.note || "-")}}</p>
  </div>
  <h3>Historique des signalements (${{list.length}})</h3>
  <table>
    <thead>
      <tr><th>#</th><th>Date</th><th>Comportement</th><th>Decision</th><th>Observation</th></tr>
    </thead>
    <tbody>${{historyRows || "<tr><td colspan='5'>Aucun historique</td></tr>"}}</tbody>
  </table>
  <div class="sign">
    <div>Signature de l'enseignant</div>
    <div>Visa de l'Administration</div>
  </div>
  <script>window.onload = function() {{ window.print(); }};<\/script>
</body>
</html>`);
    win.document.close();
  }}

  function openModal(ctx) {{
    currentKey = ctx.key;
    currentLabel = ctx.label;
    lastSavedRecord = null;
    const modal = document.getElementById("modal-alerte-convoc");
    const target = document.getElementById("alerte-convoc-target");
    const note = document.getElementById("alerte-convoc-note");
    if (target) target.textContent = "Eleve : " + ctx.label;
    if (note) note.value = "";
    renderHistory(ctx.key);
    if (modal) {{ modal.classList.remove("hidden"); modal.style.display = "flex"; }}
  }}

  function closeModal() {{
    const modal = document.getElementById("modal-alerte-convoc");
    if (modal) {{ modal.classList.add("hidden"); modal.style.display = "none"; }}
  }}

  function attachNextToConvocation() {{
    if (running) return;
    running = true;
    try {{
      const store = loadStore();
      const candidates = Array.from(document.querySelectorAll("button, a, [role='button']"));
      candidates.forEach((el) => {{
        if (el.dataset.gnAlerteBtn === "1") return;
        const text = (el.textContent || el.title || el.getAttribute("aria-label") || "").trim();
        if (!/convocation/i.test(text)) return;

        const next = el.nextElementSibling;
        if (next && next.dataset && next.dataset.gnAlerteBtn === "1") return;

        const ctx = extractContext(el);
        const count = (store[ctx.key] || []).length;

        const btn = document.createElement("button");
        btn.type = "button";
        btn.dataset.gnAlerteBtn = "1";
        btn.dataset.alerteKey = ctx.key;
        btn.textContent = count > 0 ? `Alerte (${{count}})` : "Alerte";
        btn.style.cssText =
          "margin-left:6px;padding:4px 9px;background:#f59e0b;color:#111827;border:none;border-radius:5px;cursor:pointer;font-size:0.78rem;font-weight:700;display:inline-flex;align-items:center;gap:4px;";
        btn.addEventListener("click", (e) => {{
          e.preventDefault();
          e.stopPropagation();
          openModal(extractContext(el));
        }});

        el.insertAdjacentElement("afterend", btn);
      }});

      const updated = loadStore();
      document.querySelectorAll("button[data-gn-alerte-btn='1']").forEach((btn) => {{
        const k = btn.dataset.alerteKey;
        const c = (updated[k] || []).length;
        const label = c > 0 ? `Alerte (${{c}})` : "Alerte";
        if (btn.textContent !== label) btn.textContent = label;
      }});
    }} finally {{
      running = false;
    }}
  }}

  function scheduleAttach() {{
    if (running) return;
    clearTimeout(timer);
    timer = setTimeout(attachNextToConvocation, 150);
  }}

  document.addEventListener("DOMContentLoaded", () => {{
    const closeBtn = document.getElementById("btn-close-alerte-convoc");
    const cancelBtn = document.getElementById("btn-cancel-alerte-convoc");
    const printBtn = document.getElementById("btn-print-alerte-convoc");
    const form = document.getElementById("form-alerte-convoc");

    if (closeBtn) closeBtn.addEventListener("click", closeModal);
    if (cancelBtn) cancelBtn.addEventListener("click", closeModal);
    if (printBtn) printBtn.addEventListener("click", printAlerteFiche);

    if (form) {{
      form.addEventListener("submit", (e) => {{
        e.preventDefault();
        if (!currentKey) return;
        const type = document.getElementById("alerte-convoc-type").value;
        const decision = document.getElementById("alerte-convoc-decision").value;
        const note = document.getElementById("alerte-convoc-note").value.trim();

        const record = {{
          date: new Date().toLocaleDateString("fr-FR"),
          type,
          decision,
          note
        }};

        const store = loadStore();
        if (!store[currentKey]) store[currentKey] = [];
        store[currentKey].push(record);
        saveStore(store);
        lastSavedRecord = record;
        renderHistory(currentKey);
        scheduleAttach();
        document.getElementById("alerte-convoc-note").value = "";
      }});
    }}

    attachNextToConvocation();
    setTimeout(attachNextToConvocation, 600);
    setTimeout(attachNextToConvocation, 1500);

    const observer = new MutationObserver(() => {{
      if (!running) scheduleAttach();
    }});
    observer.observe(document.body, {{ childList: true, subtree: true }});
  }});
}})();
</script>
{MARKER_END}"""


def apply_patch(file_path: str = "index.html") -> None:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {path.resolve()}")

    html = path.read_text(encoding="utf-8")
    pattern = re.escape(MARKER_START) + r".*?" + re.escape(MARKER_END)

    if re.search(pattern, html, flags=re.DOTALL):
        html = re.sub(pattern, lambda m: PATCH_BLOCK, html, count=1, flags=re.DOTALL)
    else:
        if not re.search(r"</body>", html, flags=re.IGNORECASE):
            raise RuntimeError("Balise </body> introuvable dans index.html")
        html = re.sub(
            r"</body>",
            lambda m: "\n" + PATCH_BLOCK + "\n</body>",
            html,
            count=1,
            flags=re.IGNORECASE,
        )

    path.write_text(html, encoding="utf-8")
    print(f"Patch impression applique avec succes sur {path}.")


if __name__ == "__main__":
    apply_patch("index.html")