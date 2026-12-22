from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

JS_MAJ_POSTES = """(function () {
  const MAX_POSTES_DEFAUT = 22;

  function ensureMajPostesNavAndSection() {
    const nav = document.querySelector(".sidebar-nav");
    const main = document.querySelector("main.main-content");
    if (!nav || !main) return;

    if (!nav.querySelector('.nav-btn[data-tab="maj-postes"]')) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "nav-btn";
      btn.dataset.tab = "maj-postes";
      btn.innerHTML = `<span class="nav-icon">🧩</span><span>Mise à jour postes</span>`;

      const tpBtn = nav.querySelector('.nav-btn[data-tab="tp"]');
      if (tpBtn) {
        nav.insertBefore(btn, tpBtn);
      } else {
        const scanBtn = document.getElementById("btn-open-scan-modal");
        if (scanBtn) nav.insertBefore(btn, scanBtn);
        else nav.appendChild(btn);
      }
    }

    if (!document.getElementById("tab-maj-postes")) {
      const section = document.createElement("section");
      section.id = "tab-maj-postes";
      section.className = "tab-panel";
      section.innerHTML = `
        <header class="view-header">
          <h2>Mise à jour postes — Grille matricielle P1 à P22 (G / D)</h2>
          <p class="view-subtitle">Cochez G ou D : si le poste est déjà pris par un autre élève, l'échange se fait automatiquement.</p>
        </header>

        <div class="card">
          <div class="card-toolbar wrap">
            <div class="control-group">
              <label for="maj-postes-classe">Classe :</label>
              <select id="maj-postes-classe" class="ctk-select"></select>

              <label for="maj-postes-groupe">Groupe :</label>
              <select id="maj-postes-groupe" class="ctk-select">
                <option value="ALL">Tous</option>
                <option value="G1">G1 (Impairs)</option>
                <option value="G2">G2 (Pairs)</option>
              </select>
            </div>

            <div class="control-group">
              <button type="button" id="btn-maj-postes-auto" class="btn-outline">Auto-attribuer (P1..P22)</button>
              <button type="button" id="btn-maj-postes-print-one" class="btn-outline">🖨️ Imprimer cette classe</button>
              <button type="button" id="btn-maj-postes-print-all" class="btn-outline">🖨️ Toutes les classes (1 page)</button>
              <button type="button" id="btn-maj-postes-save" class="btn-primary">💾 Enregistrer &amp; Actualiser</button>
            </div>
          </div>

          <div id="maj-postes-summary" class="py-selection-help">0 élève(s)</div>
          <div id="maj-postes-grid" class="maj-matrix-wrapper"></div>
        </div>
      `;

      const tpTab = document.getElementById("tab-tp");
      if (tpTab) main.insertBefore(section, tpTab);
      else main.appendChild(section);
    }
  }

  function syncMajPostesSelect(app) {
    const sel = document.getElementById("maj-postes-classe");
    if (!sel || !app || !app.appConfigService) return;

    const classes = app.appConfigService.getConfig().classes || [];
    const prev = sel.value || document.getElementById("tp-classe")?.value || "";
    sel.innerHTML = "";

    classes.forEach((cls) => {
      const opt = document.createElement("option");
      opt.value = cls;
      opt.textContent = cls;
      sel.appendChild(opt);
    });

    if (classes.includes(prev)) sel.value = prev;
  }

  function getRowAssignment(row) {
    const checked = row.querySelector(".maj-grid-chk:checked");
    if (!checked) return null;
    return { poste: checked.dataset.poste, seat: Number(checked.dataset.seat) };
  }

  function setRowAssignment(row, assignment) {
    row.querySelectorAll(".maj-grid-chk").forEach((cb) => {
      const match =
        assignment &&
        cb.dataset.poste === assignment.poste &&
        Number(cb.dataset.seat) === Number(assignment.seat);
      cb.checked = Boolean(match);
      const td = cb.closest("td");
      if (td) {
        td.classList.remove("is-checked-g", "is-checked-d");
        if (match) {
          td.classList.add(Number(assignment.seat) === 2 ? "is-checked-d" : "is-checked-g");
        }
      }
    });

    const pill = row.querySelector(".maj-poste-pill");
    if (pill) {
      pill.textContent = assignment
        ? `${assignment.poste}-${Number(assignment.seat) === 2 ? "D" : "G"}`
        : "-";
    }
  }

  function openPrintWindow(app, title, htmlBody, rowCount) {
    const win = window.open("", "_blank", "width=1280,height=850");
    if (!win) {
      app?.showToast?.("Autorisez les pop-ups pour exporter ou imprimer en PDF.");
      return;
    }

    const count = Math.max(1, Number(rowCount) || 42);
    const availableMm = 178;
    const rowHeightMm = Math.min(5.4, Math.max(3.4, availableMm / (count + 2.2)));
    const fontPx = rowHeightMm <= 4.0 ? 7.6 : 8.6;

    win.document.write(`
      <!DOCTYPE html>
      <html lang="fr">
      <head>
        <meta charset="UTF-8" />
        <title>${title}</title>
        <style>
          @page { size: A4 landscape; margin: 4mm 5mm; }
          * {
            box-sizing: border-box;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
          }
          html, body {
            margin: 0;
            padding: 0;
            font-family: Arial, sans-serif;
            color: #000000;
            background: #ffffff;
            font-size: ${fontPx}px;
          }
          .print-head {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 2px solid #000000;
            padding-bottom: 2px;
            margin-bottom: 3px;
          }
          .print-head h1 { margin: 0; font-size: 11px; color: #000000; font-weight: 800; }
          .print-head span { font-size: 9px; font-weight: 700; color: #000000; }
          table {
            width: 100%;
            border-collapse: collapse;
            table-layout: fixed;
            page-break-inside: avoid;
            border: 1.2px solid #000000;
          }
          tr {
            height: ${rowHeightMm.toFixed(2)}mm;
            page-break-inside: avoid;
          }
          th, td {
            border: 0.9px solid #000000;
            padding: 0 1px;
            text-align: center;
            overflow: hidden;
            white-space: nowrap;
            line-height: 1.05;
            color: #000000;
          }
          th {
            background: #000000;
            color: #ffffff;
            font-weight: 800;
            font-size: 8px;
          }
          th.sub {
            background: #222222;
            color: #ffffff;
            font-size: 7.2px;
          }
          td.left {
            text-align: left;
            padding-left: 3px;
            text-overflow: ellipsis;
            font-weight: 700;
            color: #000000;
          }
          td.cls-cell {
            font-weight: 800;
            background: #e5e7eb;
            color: #000000;
            border-right: 1.5px solid #000000;
          }
          td.chk-g {
            background: #cbd5e1 !important;
            font-weight: 900;
            color: #000000 !important;
          }
          td.chk-d {
            background: #e2e8f0 !important;
            font-weight: 900;
            color: #000000 !important;
          }
          .cell-stu {
            font-size: 7.1px;
            line-height: 1.15;
            text-align: left;
            vertical-align: top;
            white-space: normal;
            padding: 1px 2px;
            color: #000000;
            background: #ffffff;
          }
          .stu-line {
            color: #000000;
            border-bottom: 0.4px dashed #9ca3af;
            padding: 0.5px 0;
          }
          .stu-line:last-child { border-bottom: none; }
          .grp-tag {
            font-weight: 900;
            color: #000000;
          }
        </style>
      </head>
      <body>
        ${htmlBody}
        <script>
          window.onload = function () {
            window.focus();
            window.print();
          };
        </script>
      </body>
      </html>
    `);
    win.document.close();
  }

  function exportSingleClassMatrix(app) {
    const cls = document.getElementById("maj-postes-classe")?.value;
    const grp = document.getElementById("maj-postes-groupe")?.value || "ALL";
    if (!cls || !app?.store) return;

    const cfg = app.appConfigService?.getConfig() || {};
    const school = cfg.etablissement || "Lycée Ibn Al-Yassamine";
    const year = cfg.annee || "2026/2027";
    const maxPostes = Math.max(MAX_POSTES_DEFAUT, Number(cfg.nb_postes_tp) || MAX_POSTES_DEFAUT);

    const students = (app.store.getClassStudents(cls) || [])
      .map((stu, idx) => ({ stu, idx }))
      .filter(({ stu, idx }) => {
        const stuGrp = stu.groupe || ((idx + 1) % 2 === 1 ? "G1" : "G2");
        return grp === "ALL" || stuGrp === grp;
      });

    const posteNumbers = Array.from({ length: maxPostes }, (_, i) => i + 1);
    const thTop = posteNumbers.map((n) => `<th colspan="2">P${n}</th>`).join("");
    const thSub = posteNumbers.map(() => `<th class="sub">G</th><th class="sub">D</th>`).join("");

    const rowsHtml = students
      .map(({ stu, idx }) => {
        const curP = stu.poste ? String(stu.poste).toUpperCase() : "";
        const curS = Number(stu.seat) === 2 ? 2 : 1;
        const badge = curP ? `${curP}-${curS === 2 ? "D" : "G"}` : "-";
        const cells = posteNumbers
          .map((n) => {
            const pCode = `P${n}`;
            const isG = curP === pCode && curS === 1;
            const isD = curP === pCode && curS === 2;
            return `<td class="${isG ? "chk-g" : ""}">${isG ? "■" : ""}</td>` +
                   `<td class="${isD ? "chk-d" : ""}">${isD ? "■" : ""}</td>`;
          })
          .join("");

        return `
          <tr>
            <td>${idx + 1}</td>
            <td class="left">${stu.nom}</td>
            <td><strong>${badge}</strong></td>
            ${cells}
          </tr>
        `;
      })
      .join("");

    const htmlBody = `
      <div class="print-head">
        <h1>Répartition des postes TP — Classe ${cls} (${grp === "ALL" ? "Tous les groupes" : grp})</h1>
        <span>${school} | Année ${year}</span>
      </div>
      <table>
        <thead>
          <tr>
            <th rowspan="2" style="width:20px;">N°</th>
            <th rowspan="2" style="width:125px;">Nom &amp; Prénom</th>
            <th rowspan="2" style="width:38px;">Poste</th>
            ${thTop}
          </tr>
          <tr>${thSub}</tr>
        </thead>
        <tbody>${rowsHtml}</tbody>
      </table>
    `;

    openPrintWindow(app, `Postes_${cls}`, htmlBody, students.length);
  }

  function exportAllClassesOneSheet(app) {
    if (!app?.store || !app?.appConfigService) return;
    const cfg = app.appConfigService.getConfig() || {};
    const classes = cfg.classes || [];
    const school = cfg.etablissement || "Lycée Ibn Al-Yassamine";
    const year = cfg.annee || "2026/2027";
    const maxPostes = Math.max(MAX_POSTES_DEFAUT, Number(cfg.nb_postes_tp) || MAX_POSTES_DEFAUT);
    const posteNumbers = Array.from({ length: maxPostes }, (_, i) => i + 1);

    const thPostes = posteNumbers.map((n) => `<th>P${n}</th>`).join("");

    const rowsHtml = classes
      .map((cls) => {
        const students = app.store.getClassStudents(cls) || [];
        const byPoste = new Map();
        posteNumbers.forEach((n) => byPoste.set(`P${n}`, []));

        students.forEach((stu, idx) => {
          const p = stu.poste ? String(stu.poste).toUpperCase() : "";
          if (!byPoste.has(p)) return;
          const side = Number(stu.seat) === 2 ? "D" : "G";
          const grp = stu.groupe || ((idx + 1) % 2 === 1 ? "G1" : "G2");
          const shortNom = String(stu.nom || "").split(" ").slice(0, 2).join(" ");
          byPoste.get(p).push({ side, grp, num: idx + 1, nom: shortNom });
        });

        const cells = posteNumbers
          .map((n) => {
            const list = byPoste.get(`P${n}`) || [];
            list.sort((a, b) => (a.grp + a.side).localeCompare(b.grp + b.side));
            const lines = list
              .map((it) => `<div class="stu-line"><span class="grp-tag">${it.grp}-${it.side}:</span> ${it.num}.${it.nom}</div>`)
              .join("");
            return `<td class="cell-stu">${lines || "-"}</td>`;
          })
          .join("");

        return `
          <tr>
            <td class="cls-cell">${cls}</td>
            ${cells}
          </tr>
        `;
      })
      .join("");

    const htmlBody = `
      <div class="print-head">
        <h1>Plan Général des Postes Informatiques (P1 à P${maxPostes}) — Toutes les classes</h1>
        <span>${school} | Année ${year}</span>
      </div>
      <table>
        <thead>
          <tr>
            <th style="width:54px;">Classe</th>
            ${thPostes}
          </tr>
        </thead>
        <tbody>${rowsHtml}</tbody>
      </table>
    `;

    openPrintWindow(app, "Plan_General_Postes_Toutes_Classes", htmlBody, classes.length * 3.5);
  }

  function renderMajPostesGrid(app) {
    const clsSel = document.getElementById("maj-postes-classe");
    const grpSel = document.getElementById("maj-postes-groupe");
    const grid = document.getElementById("maj-postes-grid");
    const summary = document.getElementById("maj-postes-summary");
    if (!clsSel || !grid || !app || !app.store) return;

    syncMajPostesSelect(app);

    const cls = clsSel.value || document.getElementById("tp-classe")?.value;
    const grp = grpSel ? grpSel.value : "ALL";
    const students = app.store.getClassStudents(cls);
    const maxPostes = Math.max(
      MAX_POSTES_DEFAUT,
      Number(app.appConfigService?.getConfig()?.nb_postes_tp) || MAX_POSTES_DEFAUT
    );

    const filtered = students
      .map((stu, idx) => ({ stu, idx }))
      .filter(({ stu, idx }) => {
        const stuGrp = stu.groupe || ((idx + 1) % 2 === 1 ? "G1" : "G2");
        return grp === "ALL" || stuGrp === grp;
      });

    if (summary) {
      summary.textContent = `${filtered.length} élève(s) — Échange auto activé (1 seul élève par P#-G / P#-D) — P1 à P${maxPostes}`;
    }

    if (!filtered.length) {
      grid.innerHTML = `<div class="empty-row">Aucun élève dans ${cls || "cette classe"}.</div>`;
      return;
    }

    const posteNumbers = Array.from({ length: maxPostes }, (_, i) => i + 1);

    const headerTop = posteNumbers
      .map((n) => `<th colspan="2" class="maj-th-poste ${n % 2 === 0 ? "alt-col" : ""}">P${n}</th>`)
      .join("");

    const headerSub = posteNumbers
      .map(
        (n) =>
          `<th class="maj-th-side ${n % 2 === 0 ? "alt-col" : ""}" title="Gauche / Haut">G</th>` +
          `<th class="maj-th-side ${n % 2 === 0 ? "alt-col" : ""}" title="Droite / Bas">D</th>`
      )
      .join("");

    const bodyRows = filtered
      .map(({ stu, idx }) => {
        const currentPoste = stu.poste ? String(stu.poste).toUpperCase() : "";
        const currentSeat = Number(stu.seat) === 2 ? 2 : 1;
        const badgeTxt = currentPoste ? `${currentPoste}-${currentSeat === 2 ? "D" : "G"}` : "-";

        const cellsHtml = posteNumbers
          .map((n) => {
            const pCode = `P${n}`;
            const altCls = n % 2 === 0 ? "alt-col" : "";
            const isG = currentPoste === pCode && currentSeat === 1;
            const isD = currentPoste === pCode && currentSeat === 2;

            return `
              <td class="maj-td-chk ${altCls} ${isG ? "is-checked-g" : ""}">
                <input type="checkbox" class="maj-grid-chk" data-mat="${stu.matricule}" data-poste="${pCode}" data-seat="1" ${isG ? "checked" : ""} />
              </td>
              <td class="maj-td-chk ${altCls} ${isD ? "is-checked-d" : ""}">
                <input type="checkbox" class="maj-grid-chk" data-mat="${stu.matricule}" data-poste="${pCode}" data-seat="2" ${isD ? "checked" : ""} />
              </td>
            `;
          })
          .join("");

        return `
          <tr data-mat="${stu.matricule}">
            <td class="maj-sticky-num">${idx + 1}</td>
            <td class="maj-sticky-nom" title="${stu.nom} (${stu.matricule})">${stu.nom}</td>
            <td class="maj-sticky-val"><span class="maj-poste-pill">${badgeTxt}</span></td>
            ${cellsHtml}
          </tr>
        `;
      })
      .join("");

    grid.innerHTML = `
      <table class="maj-matrix-table">
        <thead>
          <tr>
            <th rowspan="2" class="maj-sticky-num">N°</th>
            <th rowspan="2" class="maj-sticky-nom">Nom &amp; Prénom</th>
            <th rowspan="2" class="maj-sticky-val">Poste</th>
            ${headerTop}
          </tr>
          <tr>
            ${headerSub}
          </tr>
        </thead>
        <tbody>
          ${bodyRows}
        </tbody>
      </table>
    `;

    const rows = Array.from(grid.querySelectorAll("tbody tr"));
    const prevAssignments = new Map();
    rows.forEach((r) => prevAssignments.set(r.dataset.mat, getRowAssignment(r)));

    const snapshotAssignments = () => {
      rows.forEach((r) => prevAssignments.set(r.dataset.mat, getRowAssignment(r)));
    };

    grid.querySelectorAll(".maj-grid-chk").forEach((chk) => {
      chk.addEventListener("change", () => {
        const activeRow = chk.closest("tr");
        if (!activeRow) return;
        const activeMat = activeRow.dataset.mat;
        const oldAssign = prevAssignments.get(activeMat) || null;

        if (!chk.checked) {
          setRowAssignment(activeRow, null);
          snapshotAssignments();
          return;
        }

        const targetAssign = { poste: chk.dataset.poste, seat: Number(chk.dataset.seat) };

        const occupantRow = rows.find((r) => {
          if (r === activeRow) return false;
          const a = getRowAssignment(r);
          return a && a.poste === targetAssign.poste && Number(a.seat) === targetAssign.seat;
        });

        setRowAssignment(activeRow, targetAssign);
        if (occupantRow) {
          setRowAssignment(occupantRow, oldAssign);
          app.showToast(
            `⇄ Échange : ${activeRow.querySelector(".maj-sticky-nom")?.textContent || ""} ↔ ${
              occupantRow.querySelector(".maj-sticky-nom")?.textContent || ""
            }`
          );
        }

        snapshotAssignments();
      });
    });

    grid.querySelectorAll(".maj-td-chk").forEach((td) => {
      td.addEventListener("click", (e) => {
        if (e.target.tagName === "INPUT") return;
        const cb = td.querySelector("input.maj-grid-chk");
        if (cb) {
          cb.checked = !cb.checked;
          cb.dispatchEvent(new Event("change"));
        }
      });
    });
  }

  function saveMajPostes(app) {
    const cls = document.getElementById("maj-postes-classe")?.value;
    if (!cls || !app || !app.store) return;

    const students = app.store.getClassStudents(cls);
    const assignedMap = new Map();

    document.querySelectorAll("#maj-postes-grid tbody tr").forEach((tr) => {
      assignedMap.set(tr.dataset.mat, getRowAssignment(tr));
    });

    students.forEach((stu) => {
      if (!assignedMap.has(stu.matricule)) return;
      const a = assignedMap.get(stu.matricule);
      if (a) {
        stu.poste = a.poste;
        stu.seat = a.seat;
      } else {
        stu.poste = "";
        stu.seat = 1;
      }
    });

    app.store.save();
    if (typeof app.setTpDirty === "function") app.setTpDirty(false);

    const tpClasse = document.getElementById("tp-classe");
    if (tpClasse) tpClasse.value = cls;

    app.refreshAllViews();
    app.showToast(`✅ Postes enregistrés et synchronisés pour ${cls}.`);
  }

  function installIntoApp(app) {
    if (!app || app._majPostesInstalled) return;
    app._majPostesInstalled = true;

    ensureMajPostesNavAndSection();
    syncMajPostesSelect(app);

    const navBtn = document.querySelector('.nav-btn[data-tab="maj-postes"]');
    if (navBtn) {
      navBtn.addEventListener("click", () => {
        app.switchTab("maj-postes");
        renderMajPostesGrid(app);
      });
    }

    ["maj-postes-classe", "maj-postes-groupe"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.addEventListener("change", () => renderMajPostesGrid(app));
    });

    document.getElementById("btn-maj-postes-auto")?.addEventListener("click", () => {
      const cls = document.getElementById("maj-postes-classe")?.value;
      if (!cls || !app.classesService) return;
      app.classesService.regrouperPostes(cls, "ALL");
      renderMajPostesGrid(app);
      app.showToast("Attribution automatique P1..P22 appliquée (cliquez sur Enregistrer).");
    });

    document.getElementById("btn-maj-postes-print-one")?.addEventListener("click", () => exportSingleClassMatrix(app));
    document.getElementById("btn-maj-postes-print-all")?.addEventListener("click", () => exportAllClassesOneSheet(app));
    document.getElementById("btn-maj-postes-save")?.addEventListener("click", () => saveMajPostes(app));

    const origRefresh = app.refreshAllViews.bind(app);
    app.refreshAllViews = function () {
      origRefresh();
      syncMajPostesSelect(app);
      renderMajPostesGrid(app);
    };

    app.renderMajPostesGrid = () => renderMajPostesGrid(app);
    app.saveMajPostes = () => saveMajPostes(app);

    renderMajPostesGrid(app);
  }

  document.addEventListener("DOMContentLoaded", () => {
    ensureMajPostesNavAndSection();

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
    js_path = BASE_DIR / "js" / "maj-postes.js"
    js_path.parent.mkdir(parents=True, exist_ok=True)
    js_path.write_text(JS_MAJ_POSTES.strip() + "\n", encoding="utf-8")
    print(f"[OK] Export noir haute lisibilité mis à jour dans : {js_path}")


if __name__ == "__main__":
    main()