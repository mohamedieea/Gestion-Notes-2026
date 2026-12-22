(function () {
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

        // Trouver un autre élève qui occupait déjà ce poste/côté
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
