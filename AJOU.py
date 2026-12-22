from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

JS_ALERTES = """(function () {
  const DEFAULT_SEUIL_ABS = 3;
  const DEFAULT_SEUIL_MOY = 10;

  function escapeHtml(val) {
    return String(val ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function computeStudentMoyenne(stu, semKey) {
    const notesRoot = stu && stu.notes ? stu.notes : {};
    const n = notesRoot[semKey] || notesRoot.S1 || notesRoot;
    if (!n || typeof n !== "object") return null;

    const vals = [n.cc1, n.cc2, n.activite, n.cahier, n.cc3, n.cc4]
      .map((v) => (v === "" || v === null || v === undefined ? NaN : Number(v)))
      .filter((v) => !Number.isNaN(v));

    if (!vals.length) return null;
    const sum = vals.reduce((acc, v) => acc + v, 0);
    return Number((sum / vals.length).toFixed(2));
  }

  function countStudentAbsences(store, cls, stu, semKey) {
    const state = store && store.state ? store.state : {};
    const journal = Array.isArray(state.cahier_journal) ? state.cahier_journal : [];
    const targetNum = String(stu.numero ?? stu.num ?? "");
    const targetMat = String(stu.matricule ?? "");
    let total = 0;

    journal.forEach((entry) => {
      if (!entry) return;
      if (cls && entry.classe && entry.classe !== cls) return;
      if (semKey && entry.semestre && String(entry.semestre) !== semKey.replace("S", "")) return;

      const absList = Array.isArray(entry.absents) ? entry.absents : [];
      const hit = absList.some((item) => {
        if (typeof item === "object" && item !== null) {
          return (
            (targetMat && String(item.matricule || "") === targetMat) ||
            (targetNum && String(item.numero || "") === targetNum)
          );
        }
        return targetNum && String(item) === targetNum;
      });
      if (hit) total += 1;
    });

    return total;
  }

  function ensureAlertesNavAndSection() {
    const nav = document.querySelector(".sidebar-nav");
    const main = document.querySelector("main.main-content");
    if (!nav || !main) return;

    if (!nav.querySelector('.nav-btn[data-tab="alertes"]')) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "nav-btn";
      btn.dataset.tab = "alertes";
      btn.innerHTML = `<span class="nav-icon">🚨</span><span>Alertes &amp; Parents</span>`;

      const statsBtn = nav.querySelector('.nav-btn[data-tab="stats"]');
      if (statsBtn) {
        nav.insertBefore(btn, statsBtn.nextSibling);
      } else {
        nav.appendChild(btn);
      }
    }

    if (!document.getElementById("tab-alertes")) {
      const section = document.createElement("section");
      section.id = "tab-alertes";
      section.className = "tab-panel";
      section.innerHTML = `
        <header class="view-header">
          <h2>Alertes Automatiques &amp; Convocations Parents</h2>
          <p class="view-subtitle">Détection des absences répétées et moyennes faibles, convocation parents et fiche surveillance générale.</p>
        </header>

        <div class="card">
          <div class="card-toolbar wrap">
            <div class="control-group">
              <label for="alerte-classe">Classe :</label>
              <select id="alerte-classe" class="ctk-select"></select>

              <label for="alerte-semestre">Semestre :</label>
              <select id="alerte-semestre" class="ctk-select">
                <option value="S1">Semestre 1</option>
                <option value="S2">Semestre 2</option>
              </select>

              <label for="alerte-seuil-abs">Seuil absences :</label>
              <input type="number" id="alerte-seuil-abs" class="ctk-input" min="1" max="30" value="${DEFAULT_SEUIL_ABS}" style="width:74px;" />

              <label for="alerte-seuil-moy">Moyenne &lt; :</label>
              <input type="number" id="alerte-seuil-moy" class="ctk-input" min="0" max="20" step="0.5" value="${DEFAULT_SEUIL_MOY}" style="width:78px;" />
            </div>

            <div class="control-group">
              <button type="button" id="btn-alerte-refresh" class="btn-primary">Analyser</button>
              <button type="button" id="btn-alerte-print-all" class="btn-outline">🖨️ Imprimer la liste</button>
            </div>
          </div>

          <div id="alerte-summary" class="py-selection-help">0 élève signalé</div>

          <div class="table-wrapper">
            <table class="ctk-table" id="alerte-table">
              <thead>
                <tr>
                  <th>N°</th>
                  <th>Code Massar</th>
                  <th>Nom &amp; Prénom</th>
                  <th>Absences</th>
                  <th>Moyenne</th>
                  <th>Motif</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody id="alerte-tbody"></tbody>
            </table>
          </div>
        </div>
      `;
      main.appendChild(section);
    }
  }

  function printConvocation(app, cls, semKey, stu, absCount, moy) {
    const cfg = app?.appConfigService?.getConfig() || {};
    const school = cfg.etablissement || "Lycée Ibn Al-Yassamine";
    const prof = cfg.prof || "MOHAMED ELYAGAGOUBI";
    const year = cfg.annee || "2026/2027";
    const motifs = [];
    if (absCount >= Number(document.getElementById("alerte-seuil-abs")?.value || DEFAULT_SEUIL_ABS)) {
      motifs.push(`absences répétées (${absCount} séance(s))`);
    }
    if (moy !== null && moy < Number(document.getElementById("alerte-seuil-moy")?.value || DEFAULT_SEUIL_MOY)) {
      motifs.push(`moyenne insuffisante (${moy.toFixed(2)}/20)`);
    }

    const win = window.open("", "_blank", "width=820,height=680");
    if (!win) {
      app?.showToast?.("Autorisez les pop-ups pour imprimer la convocation.");
      return;
    }

    win.document.write(`
      <!DOCTYPE html>
      <html lang="fr">
      <head>
        <meta charset="UTF-8" />
        <title>Convocation Parent - ${escapeHtml(stu.nom)}</title>
        <style>
          body { font-family: Arial, sans-serif; padding: 36px; color: #111827; line-height: 1.6; }
          .header { border-bottom: 2px solid #1e3a6e; padding-bottom: 12px; margin-bottom: 24px; }
          .title { text-align: center; font-size: 20px; font-weight: 700; margin: 24px 0; text-decoration: underline; }
          .box { border: 1px solid #cbd5e1; background: #f8fafc; padding: 14px 18px; border-radius: 6px; margin: 16px 0; }
          .sig { display: flex; justify-content: space-between; margin-top: 56px; }
        </style>
      </head>
      <body>
        <div class="header">
          <strong>${escapeHtml(school)}</strong><br />
          Année scolaire : ${escapeHtml(year)} | Matière : Informatique | Enseignant : ${escapeHtml(prof)}
        </div>
        <div class="title">AVERTISSEMENT / CONVOCATION DES PARENTS</div>
        <p>Madame, Monsieur le tuteur légal,</p>
        <p>Nous vous informons que la situation scolaire de votre enfant mérite une attention particulière au titre du <strong>${escapeHtml(semKey)}</strong> :</p>
        <div class="box">
          <strong>Élève :</strong> ${escapeHtml(stu.nom)}<br />
          <strong>Code Massar :</strong> ${escapeHtml(stu.matricule || "-")}<br />
          <strong>Classe :</strong> ${escapeHtml(cls)}<br />
          <strong>Motif(s) :</strong> ${escapeHtml(motifs.join(" et ") || "Suivi pédagogique")}
        </div>
        <p>Nous vous invitons à prendre contact avec l'administration ou l'enseignant afin d'échanger sur les mesures de rattrapage.</p>
        <div class="sig">
          <div>Signature du parent / tuteur</div>
          <div>Signature de l'enseignant / Direction</div>
        </div>
        <script>window.onload = function () { window.print(); };</script>
      </body>
      </html>
    `);
    win.document.close();
  }

  function printSurveillanceReport(app, cls, semKey, stu, absCount, moy, motifComportement) {
    const cfg = app?.appConfigService?.getConfig() || {};
    const school = cfg.etablissement || "Lycée Ibn Al-Yassamine";
    const prof = cfg.prof || "MOHAMED ELYAGAGOUBI";
    const year = cfg.annee || "2026/2027";
    const nowDate = new Date().toLocaleDateString("fr-FR");
    const posteTxt = stu.poste
      ? `${String(stu.poste).toUpperCase()}-${Number(stu.seat) === 2 ? "D" : "G"}`
      : "-";

    const win = window.open("", "_blank", "width=840,height=720");
    if (!win) {
      app?.showToast?.("Autorisez les pop-ups pour imprimer la fiche de surveillance.");
      return;
    }

    win.document.write(`
      <!DOCTYPE html>
      <html lang="fr">
      <head>
        <meta charset="UTF-8" />
        <title>Rapport Surveillance - ${escapeHtml(stu.nom)}</title>
        <style>
          body { font-family: Arial, sans-serif; padding: 32px; color: #000000; line-height: 1.55; }
          .header { display: flex; justify-content: space-between; border-bottom: 2px solid #000; padding-bottom: 10px; margin-bottom: 20px; font-size: 13px; }
          .title { text-align: center; font-size: 18px; font-weight: 800; border: 2px solid #000; padding: 8px; margin: 16px 0 22px; background: #f1f5f9; }
          .grid { width: 100%; border-collapse: collapse; margin-bottom: 18px; }
          .grid td { border: 1px solid #000; padding: 8px 10px; font-size: 13px; }
          .label { font-weight: 700; width: 28%; background: #f8fafc; }
          .zone { border: 1px solid #000; min-height: 110px; padding: 10px 12px; margin: 12px 0 20px; font-size: 13px; }
          .sig { display: flex; justify-content: space-between; margin-top: 48px; font-size: 13px; }
          .sig div { width: 30%; text-align: center; border-top: 1px solid #000; padding-top: 6px; }
        </style>
      </head>
      <body>
        <div class="header">
          <div>
            <strong>${escapeHtml(school)}</strong><br />
            À l'attention de : <strong>La Surveillance Générale (الحراسة العامة)</strong>
          </div>
          <div style="text-align:right;">
            Date : <strong>${escapeHtml(nowDate)}</strong><br />
            Année : ${escapeHtml(year)} (${escapeHtml(semKey)})
          </div>
        </div>

        <div class="title">FICHE DE SIGNALEMENT — COMPORTEMENT &amp; DISCIPLINE</div>

        <table class="grid">
          <tr>
            <td class="label">Nom &amp; Prénom</td>
            <td><strong>${escapeHtml(stu.nom)}</strong></td>
            <td class="label">Code Massar</td>
            <td>${escapeHtml(stu.matricule || "-")}</td>
          </tr>
          <tr>
            <td class="label">Classe</td>
            <td><strong>${escapeHtml(cls)}</strong></td>
            <td class="label">Poste TP</td>
            <td>${escapeHtml(posteTxt)}</td>
          </tr>
          <tr>
            <td class="label">Absences (${escapeHtml(semKey)})</td>
            <td>${absCount} séance(s)</td>
            <td class="label">Moyenne</td>
            <td>${moy === null ? "-" : moy.toFixed(2) + "/20"}</td>
          </tr>
        </table>

        <div><strong>Observations de l'enseignant (${escapeHtml(prof)}) :</strong></div>
        <div class="zone">${escapeHtml(motifComportement || "Comportement perturbateur en séance / non-respect des consignes de la salle informatique.")}</div>

        <div><strong>Suite réservée par la Surveillance Générale :</strong></div>
        <div class="zone"></div>

        <div class="sig">
          <div>Enseignant<br /><em>Informatique</em></div>
          <div>Surveillance Générale<br /><em>الحراسة العامة</em></div>
          <div>Direction</div>
        </div>
        <script>window.onload = function () { window.print(); };</script>
      </body>
      </html>
    `);
    win.document.close();
  }

  function renderAlertes(app) {
    const clsSel = document.getElementById("alerte-classe");
    const semSel = document.getElementById("alerte-semestre");
    const absInput = document.getElementById("alerte-seuil-abs");
    const moyInput = document.getElementById("alerte-seuil-moy");
    const tbody = document.getElementById("alerte-tbody");
    const summary = document.getElementById("alerte-summary");
    if (!clsSel || !tbody || !app?.store) return;

    const classes = app.appConfigService?.getConfig()?.classes || [];
    const prevCls = clsSel.value || document.getElementById("notes-class-select")?.value || classes[0] || "";
    clsSel.innerHTML = classes
      .map((c) => `<option value="${escapeHtml(c)}" ${c === prevCls ? "selected" : ""}>${escapeHtml(c)}</option>`)
      .join("");

    const cls = clsSel.value;
    const semKey = semSel?.value || "S1";
    const seuilAbs = Math.max(1, Number(absInput?.value) || DEFAULT_SEUIL_ABS);
    const seuilMoy = Number(moyInput?.value);
    const validMoySeuil = Number.isNaN(seuilMoy) ? DEFAULT_SEUIL_MOY : seuilMoy;

    const students = app.store.getClassStudents(cls) || [];
    const flagged = [];

    students.forEach((stu, idx) => {
      const absCount = countStudentAbsences(app.store, cls, stu, semKey);
      const moy = computeStudentMoyenne(stu, semKey);
      const reasons = [];
      if (absCount >= seuilAbs) reasons.push(`Absences ≥ ${seuilAbs} (${absCount})`);
      if (moy !== null && moy < validMoySeuil) reasons.push(`Moyenne < ${validMoySeuil} (${moy.toFixed(2)})`);
      if (reasons.length) {
        flagged.push({ stu, idx, absCount, moy, reasons });
      }
    });

    if (summary) {
      summary.textContent = `${flagged.length} élève(s) signalé(s) dans ${cls || "-"} (${semKey})`;
    }

    if (!flagged.length) {
      tbody.innerHTML = `<tr><td colspan="7" class="empty-row">Aucune alerte détectée selon ces seuils.</td></tr>`;
      return;
    }

    tbody.innerHTML = flagged
      .map(
        ({ stu, idx, absCount, moy, reasons }) => `
        <tr>
          <td>${idx + 1}</td>
          <td>${escapeHtml(stu.matricule || "-")}</td>
          <td>${escapeHtml(stu.nom)}</td>
          <td><strong>${absCount}</strong></td>
          <td>${moy === null ? "-" : moy.toFixed(2)}</td>
          <td>${escapeHtml(reasons.join(" | "))}</td>
          <td style="white-space:nowrap;">
            <button type="button" class="btn-outline btn-alerte-print" data-mat="${escapeHtml(stu.matricule)}">📄 Convocation</button>
            <button type="button" class="btn-outline btn-alerte-surv" data-mat="${escapeHtml(stu.matricule)}">🛡️ Surveillance</button>
          </td>
        </tr>
      `
      )
      .join("");

    tbody.querySelectorAll(".btn-alerte-print").forEach((btn) => {
      btn.addEventListener("click", () => {
        const item = flagged.find((f) => String(f.stu.matricule) === String(btn.dataset.mat));
        if (item) printConvocation(app, cls, semKey, item.stu, item.absCount, item.moy);
      });
    });

    tbody.querySelectorAll(".btn-alerte-surv").forEach((btn) => {
      btn.addEventListener("click", () => {
        const item = flagged.find((f) => String(f.stu.matricule) === String(btn.dataset.mat));
        if (!item) return;
        const motif = window.prompt(
          `Motif du rapport pour la Surveillance Générale (${item.stu.nom}) :`,
          "Comportement perturbateur en TP / non-respect des consignes."
        );
        if (motif === null) return;
        printSurveillanceReport(app, cls, semKey, item.stu, item.absCount, item.moy, motif);
      });
    });
  }

  function installIntoApp(app) {
    if (!app || app._alertesInstalled) return;
    app._alertesInstalled = true;

    ensureAlertesNavAndSection();

    const navBtn = document.querySelector('.nav-btn[data-tab="alertes"]');
    if (navBtn) {
      navBtn.addEventListener("click", () => {
        app.switchTab("alertes");
        renderAlertes(app);
      });
    }

    ["alerte-classe", "alerte-semestre", "alerte-seuil-abs", "alerte-seuil-moy"].forEach((id) => {
      const el = document.getElementById(id);
      if (!el) return;
      el.addEventListener("change", () => renderAlertes(app));
    });

    document.getElementById("btn-alerte-refresh")?.addEventListener("click", () => renderAlertes(app));
    document.getElementById("btn-alerte-print-all")?.addEventListener("click", () => {
      app.switchTab("alertes");
      renderAlertes(app);
      window.print();
    });

    const origRefresh = app.refreshAllViews.bind(app);
    app.refreshAllViews = function () {
      origRefresh();
      renderAlertes(app);
    };

    renderAlertes(app);
  }

  document.addEventListener("DOMContentLoaded", () => {
    ensureAlertesNavAndSection();
    let attempts = 0;
    const timer = setInterval(() => {
      attempts += 1;
      if (window.app && typeof window.app.refreshAllViews === "function") {
        clearInterval(timer);
        installIntoApp(window.app);
      } else if (attempts > 40) {
        clearInterval(timer);
      }
    }, 50);
  });
})();
"""


def main() -> None:
    js_path = BASE_DIR / "js" / "alertes-parents.js"
    js_path.parent.mkdir(parents=True, exist_ok=True)
    js_path.write_text(JS_ALERTES.strip() + "\n", encoding="utf-8")
    print(f"[OK] Rapport Surveillance Générale ajouté dans : {js_path}")

    index_path = BASE_DIR / "index.html"
    if index_path.exists():
        html = index_path.read_text(encoding="utf-8")
        tag = '<script src="js/alertes-parents.js"></script>'
        if tag not in html:
            anchor = '<script src="js/maj-postes.js"></script>'
            if anchor in html:
                html = html.replace(anchor, f"{anchor}\n  {tag}", 1)
            else:
                html = html.replace("</body>", f"  {tag}\n</body>", 1)
            index_path.write_text(html, encoding="utf-8")
            print(f"[OK] Script lié dans : {index_path}")


if __name__ == "__main__":
    main()