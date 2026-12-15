class AppController {
  constructor() {
    this.store = new DataStore();
    this.appConfigService = new AppConfigService(this.store);
    this.classesService = new ClassesConfigService(this.store);
    this.excelService = new ExcelService(this.store);
    this.exportService = new ExportService(this.store);

    this.selectedCahierStudentNums = new Set();
    this.lastSelectedCahierNum = null;
    this.sessionAddedSeances = [];

    this.selectedTpStudentMatricule = null;
    this.draggedStudentMatricule = null;
    this.swapModeActive = false;
    this.swapFirstStudent = null;
    this.hasUnsavedTpChanges = false;

    this.initDOM();
    this.bindEvents();
    this.refreshAllViews();
  }

  initDOM() {
    const today = new Date().toISOString().split("T")[0];
    document.getElementById("py-cahier-date").value = today;
  }

  showToast(message) {
    const toast = document.getElementById("toast");
    toast.textContent = message;
    toast.classList.remove("hidden");
    clearTimeout(this._toastTimer);
    this._toastTimer = setTimeout(() => toast.classList.add("hidden"), 3200);
  }

  setTpDirty(isDirty) {
    this.hasUnsavedTpChanges = isDirty;
    const badge = document.getElementById("tp-unsaved-badge");
    if (badge) badge.classList.toggle("hidden", !isDirty);
  }

  switchTab(tabName) {
    document.querySelectorAll(".nav-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.tab === tabName);
    });
    document.querySelectorAll(".tab-panel").forEach((p) => {
      p.classList.toggle("active", p.id === `tab-${tabName}`);
    });
    document.getElementById("sidebar").classList.remove("open");
    this.refreshAllViews();
  }

  bindEvents() {
    document.querySelectorAll(".nav-btn").forEach((btn) => {
      btn.addEventListener("click", () => this.switchTab(btn.dataset.tab));
    });

    document.getElementById("mobile-menu-toggle").addEventListener("click", () => {
      document.getElementById("sidebar").classList.toggle("open");
    });

    document.getElementById("btn-export-xlsx").addEventListener("click", () => {
      this.exportService.exportClasseurXlsx();
      this.showToast("Classeur Excel (.xlsx) exporté avec succès.");
    });

    document.getElementById("dash-btn-afficher").addEventListener("click", () => this.renderDashboardNotes());
    document.getElementById("dash-semester-select").addEventListener("change", () => this.renderDashboardNotes());

    document.getElementById("btn-import-single").addEventListener("click", () => {
      document.getElementById("input-single-xlsx").click();
    });

    document.getElementById("input-single-xlsx").addEventListener("change", async (e) => {
      const file = e.target.files[0];
      const targetClass = document.getElementById("classes-target-select").value;
      if (!file || !targetClass) return;
      try {
        const count = await this.excelService.importSingleFile(file, targetClass);
        this.refreshAllViews();
        this.showToast(`${count} élève(s) importé(s) dans ${targetClass}.`);
      } catch (err) {
        this.showToast(`Erreur : ${err.message}`);
      }
      e.target.value = "";
    });

    document.getElementById("btn-import-multi").addEventListener("click", () => {
      document.getElementById("input-multi-xlsx").click();
    });

    document.getElementById("input-multi-xlsx").addEventListener("change", async (e) => {
      const files = Array.from(e.target.files);
      if (files.length === 0) return;
      try {
        const count = await this.excelService.importMultipleFiles(files);
        this.refreshAllViews();
        this.showToast(`Importation multiple réussie (${count} élève(s)).`);
      } catch (err) {
        this.showToast(`Erreur : ${err.message}`);
      }
      e.target.value = "";
    });

    document.getElementById("classes-target-select").addEventListener("change", () => this.renderClassesTable());

    document.getElementById("btn-add-student-modal").addEventListener("click", () => {
      document.getElementById("modal-add-student").classList.remove("hidden");
    });
    document.getElementById("btn-close-modal").addEventListener("click", () => {
      document.getElementById("modal-add-student").classList.add("hidden");
    });
    document.getElementById("form-add-student").addEventListener("submit", (e) => {
      e.preventDefault();
      const targetClass = document.getElementById("classes-target-select").value;
      try {
        this.store.addStudent(targetClass, {
          matricule: document.getElementById("stu-matricule").value.trim().toUpperCase(),
          nom: document.getElementById("stu-nom").value.trim(),
          date_naiss: document.getElementById("stu-date").value,
          groupe: document.getElementById("stu-groupe").value
        });
        e.target.reset();
        document.getElementById("modal-add-student").classList.add("hidden");
        this.refreshAllViews();
        this.showToast("Élève ajouté avec succès.");
      } catch (err) {
        this.showToast(err.message);
      }
    });

    document.getElementById("btn-clear-class").addEventListener("click", () => {
      const targetClass = document.getElementById("classes-target-select").value;
      if (confirm(`Voulez-vous vraiment vider la liste de ${targetClass} ?`)) {
        this.store.setClassStudents(targetClass, []);
        this.refreshAllViews();
        this.showToast(`Classe ${targetClass} vidée.`);
      }
    });

    document.getElementById("notes-class-select").addEventListener("change", () => this.renderSaisieNotes());
    document.getElementById("notes-semester-select").addEventListener("change", () => this.renderSaisieNotes());
    document.getElementById("btn-save-notes").addEventListener("click", () => {
      this.store.save();
      this.refreshAllViews();
      this.showToast("Notes enregistrées avec succès.");
    });

    // ==================== 4. CAHIER DE TEXTES & ABSENCES ====================
    document.getElementById("cahier-classe").addEventListener("change", () => {
      this.selectedCahierStudentNums.clear();
      this.lastSelectedCahierNum = null;
      this.syncCahierDateMode();
      this.renderCahierStudentsGrid();
      this.renderCahierJournalTable();
    });
    document.getElementById("py-cahier-date").addEventListener("change", () => {
      this.syncCahierDateMode();
      this.renderCahierStudentsGrid();
    });

    document.getElementById("btn-abs-plus").addEventListener("click", () => {
      if (this.selectedCahierStudentNums.size === 0) {
        this.showToast("Sélectionnez un ou plusieurs élèves dans la grille.");
        return;
      }
      this.selectedCahierStudentNums.forEach((num) => this.toggleStudentAbsenceByNum(num, true, false));
      this.store.save();
      this.renderCahierStudentsGrid();
      this.showToast(`${this.selectedCahierStudentNums.size} élève(s) ajouté(s) aux absents.`);
    });

    document.getElementById("btn-abs-minus").addEventListener("click", () => {
      if (this.selectedCahierStudentNums.size === 0) {
        this.showToast("Sélectionnez un ou plusieurs élèves dans la grille.");
        return;
      }
      this.selectedCahierStudentNums.forEach((num) => this.toggleStudentAbsenceByNum(num, false, false));
      this.store.save();
      this.renderCahierStudentsGrid();
      this.showToast(`Absence retirée pour ${this.selectedCahierStudentNums.size} élève(s).`);
    });

    document.getElementById("btn-bonus-ok").addEventListener("click", () => {
      const bonusVal = parseFloat(document.getElementById("cahier-bonus-select").value);
      if (this.selectedCahierStudentNums.size === 0 || isNaN(bonusVal)) {
        this.showToast("Sélectionnez un ou plusieurs élèves et une valeur de Bonus.");
        return;
      }
      const cls = document.getElementById("cahier-classe").value;
      const students = this.store.getClassStudents(cls);
      this.selectedCahierStudentNums.forEach((num) => {
        const stu = students[num - 1];
        if (stu) stu.bonus = (parseFloat(stu.bonus) || 0) + bonusVal;
      });
      this.store.save();
      this.renderCahierStudentsGrid();
      this.showToast(`Bonus (${bonusVal > 0 ? "+" : ""}${bonusVal}) appliqué.`);
    });

    document.getElementById("cahier-filter-module").addEventListener("change", () => this.populateSeanceDropdowns());

    document.getElementById("cahier-choose-seance").addEventListener("change", (e) => {
      const found = this.store.state.dictionnaire_seances.find((s) => s.id === e.target.value);
      document.getElementById("cahier-seance-preview").value = found ? found.contenu : "";
    });

    // 1 seule séance par date : si existe déjà -> demande modification puis enregistre la modification
    document.getElementById("btn-ajouter-cahier-journal").addEventListener("click", () => {
      const cls = document.getElementById("cahier-classe").value;
      const sem = document.getElementById("cahier-semestre").value;
      const date = document.getElementById("py-cahier-date").value;
      const seanceId = document.getElementById("cahier-choose-seance").value;
      const seanceObj = this.store.state.dictionnaire_seances.find((s) => s.id === seanceId);
      const contenu = document.getElementById("cahier-seance-preview").value.trim();

      if (!contenu) {
        this.showToast("Veuillez choisir une séance ou saisir son contenu.");
        return;
      }

      const students = this.store.getClassStudents(cls);
      const absentsNums = [];
      students.forEach((stu, idx) => {
        if ((stu.absences || []).includes(date)) absentsNums.push(idx + 1);
      });

      const entry = {
        id: Date.now(),
        date,
        semestre: sem,
        classe: cls,
        seance_id: seanceId || "",
        titre: seanceObj ? seanceObj.titre : "Séance du " + date,
        contenu,
        absents_nums: absentsNums
      };

      const res = this.store.addOrUpdateSeanceUniquePerDate(entry, false);
      if (res.status === "EXISTS") {
        if (
          confirm(
            `Une séance existe déjà pour ${cls} à la date du ${date} ("${res.existing.titre}").

Voulez-vous MODIFIER cette séance existante ?`
          )
        ) {
          this.store.addOrUpdateSeanceUniquePerDate(entry, true);
          this.sessionAddedSeances = [entry];
          this.syncCahierDateMode();
          this.renderAddedSeancesZone();
          this.renderCahierJournalTable();
          this.showToast(`✅ Séance du ${date} modifiée pour ${cls}.`);
        }
        return;
      }

      this.sessionAddedSeances.unshift(entry);
      this.syncCahierDateMode();
      this.renderAddedSeancesZone();
      this.renderCahierJournalTable();
      this.showToast(`Séance du ${date} enregistrée pour ${cls}.`);
    });

    document.getElementById("btn-annuler-vue-seances").addEventListener("click", () => {
      this.sessionAddedSeances = [];
      this.renderAddedSeancesZone();
      this.showToast("Aperçu effacé.");
    });

    document.getElementById("btn-dernieres-seances").addEventListener("click", () => {
      const cls = document.getElementById("cahier-classe").value;
      const classEntries = this.store.state.cahier_journal.filter((x) => x.classe === cls);

      if (classEntries.length === 0) {
        this.showToast(`Aucune séance enregistrée pour ${cls}.`);
        return;
      }

      const latest = classEntries[0];
      this.sessionAddedSeances = classEntries.slice(0, 5);
      this.renderAddedSeancesZone();

      if (latest.date) document.getElementById("py-cahier-date").value = latest.date;
      if (latest.semestre) document.getElementById("cahier-semestre").value = latest.semestre;
      if (latest.seance_id) document.getElementById("cahier-choose-seance").value = latest.seance_id;
      document.getElementById("cahier-seance-preview").value = latest.contenu || "";

      const students = this.store.getClassStudents(cls);
      this.selectedCahierStudentNums.clear();
      const recordedNums = Array.isArray(latest.absents_nums) ? latest.absents_nums : [];

      recordedNums.forEach((num) => {
        this.selectedCahierStudentNums.add(num);
        const stu = students[num - 1];
        if (stu && latest.date) {
          stu.absences = stu.absences || [];
          if (!stu.absences.includes(latest.date)) stu.absences.push(latest.date);
        }
      });

      this.store.save();
      this.syncCahierDateMode();
      this.renderCahierStudentsGrid();
      this.renderCahierJournalTable();
      this.showToast(`Dernière séance de ${cls} chargée (${recordedNums.length} absent(s)).`);
    });

    document.getElementById("btn-abs-modifier-seance").addEventListener("click", () => {
      this.switchTab("params");
    });

    document.getElementById("btn-fermer-cahier").addEventListener("click", () => this.switchTab("dashboard"));

    document.getElementById("btn-charger-absences").addEventListener("click", () => {
      this.syncCahierDateMode();
      this.renderCahierStudentsGrid();
      this.showToast("Absences chargées pour la date sélectionnée.");
    });

    document.getElementById("btn-chercher-info").addEventListener("click", () => {
      const query = document.getElementById("py-search-student-input").value.trim().toLowerCase();
      const cls = document.getElementById("cahier-classe").value;
      const students = this.store.getClassStudents(cls);
      const infoBox = document.getElementById("py-student-info-result");

      if (!query) {
        infoBox.classList.add("hidden");
        return;
      }

      const idx = students.findIndex(
        (s, i) => String(i + 1) === query || s.nom.toLowerCase().includes(query) || s.matricule.toLowerCase().includes(query)
      );

      if (idx === -1) {
        infoBox.textContent = "Aucun élève trouvé.";
      } else {
        const s = students[idx];
        const moy = DataStore.computeMoyenne(s.notes?.S1, s.bonus);
        infoBox.innerHTML = `<strong>N°${idx + 1} - ${s.nom}</strong><br/>Massar: ${s.matricule}<br/>Groupe: ${s.groupe} | Poste: ${ClassesConfigService.formatPosteLabel(s)}<br/>Absences: ${(s.absences || []).length} | Moy S1: ${moy ?? "-"}`;
      }
      infoBox.classList.remove("hidden");
    });

    document.getElementById("btn-cahier-retour").addEventListener("click", () => this.switchTab("dashboard"));

    // ==================== 5. SUIVI PRATIQUE ====================
    document.getElementById("tp-classe").addEventListener("change", () => this.renderTpRoomGrid());
    document.getElementById("tp-semestre").addEventListener("change", () => this.renderTpRoomGrid());
    document.querySelectorAll('input[name="tp-groupe-radio"]').forEach((r) => {
      r.addEventListener("change", () => {
        const cls = document.getElementById("tp-classe").value;
        this.classesService.regrouperPostes(cls, r.value);
        this.renderTpRoomGrid();
      });
    });

    document.getElementById("btn-tp-regrouper").addEventListener("click", () => {
      const cls = document.getElementById("tp-classe").value;
      const grp = document.querySelector('input[name="tp-groupe-radio"]:checked').value;
      const count = this.classesService.regrouperPostes(cls, grp);
      this.setTpDirty(true);
      this.renderTpRoomGrid();
      this.showToast(`${count} élève(s) regroupé(s). Cliquez sur « Enregistrer / Actualiser » (2412) pour valider.`);
    });

    document.getElementById("btn-tp-note-ok").addEventListener("click", () => {
      const noteVal = document.getElementById("tp-quick-note-val").value;
      if (!this.selectedTpStudentMatricule || noteVal === "") {
        this.showToast("Cliquez sur un élève sur son poste puis saisissez la note.");
        return;
      }
      const cls = document.getElementById("tp-classe").value;
      const semKey = `S${document.getElementById("tp-semestre").value}`;
      const stu = this.store.getClassStudents(cls).find((s) => s.matricule === this.selectedTpStudentMatricule);
      if (stu) {
        stu.notes[semKey].cc3 = noteVal;
        stu.notes[semKey].tp = noteVal;
        this.store.save();
        this.renderTpRoomGrid();
        this.showToast(`Note TP (${noteVal}) attribuée à ${stu.nom}.`);
      }
    });

    document.getElementById("btn-tp-permuter").addEventListener("click", () => {
      this.swapModeActive = !this.swapModeActive;
      this.swapFirstStudent = null;
      this.showToast(
        this.swapModeActive
          ? "Mode clic-permutation activé (ou glissez-déposez directement un élève)."
          : "Mode clic-permutation désactivé."
      );
      this.renderTpRoomGrid();
    });

    document.getElementById("tp-module-filter").addEventListener("change", () => this.populateSeanceDropdowns());

    document.getElementById("btn-tp-ajouter-seance").addEventListener("click", () => {
      const cls = document.getElementById("tp-classe").value;
      const sem = document.getElementById("tp-semestre").value;
      const seanceId = document.getElementById("tp-seance-select").value;
      const seanceObj = this.store.state.dictionnaire_seances.find((s) => s.id === seanceId);
      const today = document.getElementById("py-cahier-date").value || new Date().toISOString().split("T")[0];

      const entry = {
        id: Date.now(),
        date: today,
        semestre: sem,
        classe: cls,
        seance_id: seanceId || "",
        titre: seanceObj ? `[TP] ${seanceObj.titre}` : "[TP] Séance pratique",
        contenu: seanceObj ? seanceObj.contenu : "Séance de travaux pratiques sur postes.",
        absents_nums: []
      };

      const res = this.store.addOrUpdateSeanceUniquePerDate(entry, false);
      if (res.status === "EXISTS") {
        if (confirm(`Une séance existe déjà pour ${cls} le ${today}. Voulez-vous la modifier ?`)) {
          this.store.addOrUpdateSeanceUniquePerDate(entry, true);
          this.renderCahierJournalTable();
          this.showToast("Séance TP modifiée.");
        }
        return;
      }

      this.renderCahierJournalTable();
      this.showToast("Séance TP ajoutée au journal.");
    });

    document.getElementById("btn-tp-goto-absences").addEventListener("click", () => this.switchTab("cahier"));
    document.getElementById("btn-tp-goto-cahier").addEventListener("click", () => this.switchTab("cahier"));
    document.getElementById("btn-tp-dernieres").addEventListener("click", () => this.switchTab("cahier"));
    document.getElementById("btn-tp-modifier-seance").addEventListener("click", () => this.switchTab("params"));
    document.getElementById("btn-tp-journal").addEventListener("click", () => this.switchTab("cahier"));

    document.getElementById("btn-tp-enregistrer").addEventListener("click", () => {
      document.getElementById("tp-confirm-password-input").value = "";
      document.getElementById("modal-tp-password").classList.remove("hidden");
      setTimeout(() => document.getElementById("tp-confirm-password-input").focus(), 50);
    });

    document.getElementById("btn-cancel-tp-pwd").addEventListener("click", () => {
      document.getElementById("modal-tp-password").classList.add("hidden");
    });

    document.getElementById("form-tp-password").addEventListener("submit", (e) => {
      e.preventDefault();
      const entered = document.getElementById("tp-confirm-password-input").value.trim();
      const expected = this.appConfigService.getConfig().password_tp || "2412";
      if (entered !== expected) {
        this.showToast("❌ Mot de passe incorrect. Modifications non enregistrées.");
        return;
      }
      this.store.save();
      this.setTpDirty(false);
      document.getElementById("modal-tp-password").classList.add("hidden");
      this.renderClassesTable();
      this.renderTpRoomGrid();
      this.showToast("✅ Emplacements enregistrés définitivement !");
    });

    document.getElementById("btn-tp-retour").addEventListener("click", () => this.switchTab("dashboard"));

    // ==================== 6. STATISTIQUES ====================
    document.getElementById("stats-class-select").addEventListener("change", () => this.renderStats());
    document.getElementById("btn-print-bilan").addEventListener("click", () => window.print());

    // ==================== 7. PARAMÈTRES & DICTIONNAIRE ====================
    document.getElementById("param-nb-classes").addEventListener("change", (e) => {
      const count = Math.max(1, Math.min(15, parseInt(e.target.value, 10) || 10));
      this.renderClassesInputsGrid(count);
    });

    document.getElementById("form-params").addEventListener("submit", (e) => {
      e.preventDefault();
      const classInputs = Array.from(document.querySelectorAll(".py-class-name-field"))
        .map((inp) => inp.value.trim())
        .filter(Boolean);

      this.appConfigService.updateConfig({
        etablissement: document.getElementById("param-etablissement").value.trim(),
        matiere: document.getElementById("param-matiere").value.trim(),
        professeur: document.getElementById("param-prof").value.trim(),
        annee_scolaire: document.getElementById("param-annee").value.trim(),
        password_tp: document.getElementById("param-password").value.trim() || "2412",
        classes: classInputs.length > 0 ? classInputs : DEFAULT_CONFIG.classes
      });

      this.refreshAllViews();
      this.showToast("Paramètres de l'Établissement enregistrés.");
    });

    document.getElementById("dict-filter-module").addEventListener("change", () => this.populateDictionaryEditorSelect());
    document.getElementById("dict-select-seance").addEventListener("change", () => this.loadSelectedDictionaryItem());

    document.getElementById("btn-dict-save-modif").addEventListener("click", () => {
      const id = document.getElementById("dict-select-seance").value;
      const item = this.store.state.dictionnaire_seances.find((s) => s.id === id);
      if (!item) return;
      item.titre = document.getElementById("dict-titre-input").value.trim();
      item.contenu = document.getElementById("dict-contenu-textarea").value.trim();
      this.store.save();
      this.populateSeanceDropdowns();
      this.populateDictionaryEditorSelect(id);
      this.showToast("Séance mise à jour dans le dictionnaire.");
    });

    document.getElementById("btn-dict-new").addEventListener("click", () => {
      const mod = document.getElementById("dict-filter-module").value;
      const newId = `S-${Date.now()}`;
      this.store.state.dictionnaire_seances.push({
        id: newId,
        module: mod === "ALL" ? "Module I : Généralité sur les systèmes informatiques" : mod,
        titre: "Nouvelle séance",
        contenu: ""
      });
      this.store.save();
      this.populateSeanceDropdowns();
      this.populateDictionaryEditorSelect(newId);
      this.showToast("Nouvelle séance ajoutée.");
    });

    document.getElementById("btn-dict-delete").addEventListener("click", () => {
      const id = document.getElementById("dict-select-seance").value;
      if (this.store.state.dictionnaire_seances.length <= 1) {
        this.showToast("Impossible de supprimer la dernière séance.");
        return;
      }
      this.store.state.dictionnaire_seances = this.store.state.dictionnaire_seances.filter((s) => s.id !== id);
      this.store.save();
      this.populateSeanceDropdowns();
      this.populateDictionaryEditorSelect();
      this.showToast("Séance supprimée.");
    });

    document.getElementById("btn-export-json").addEventListener("click", () => {
      const blob = new Blob([JSON.stringify(this.store.state, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "config_et_donnees_ibn_alyassamine.json";
      a.click();
      URL.revokeObjectURL(url);
    });

    document.getElementById("btn-import-json").addEventListener("click", () => {
      document.getElementById("input-import-json").click();
    });

    document.getElementById("input-import-json").addEventListener("change", (e) => {
      const file = e.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = (ev) => {
        try {
          const imported = JSON.parse(ev.target.result);
          if (imported.config) {
            this.store.state = { ...this.store.state, ...imported };
            this.store.save();
            this.refreshAllViews();
            this.showToast("Sauvegarde JSON restaurée.");
          }
        } catch {
          this.showToast("Fichier JSON invalide.");
        }
      };
      reader.readAsText(file);
      e.target.value = "";
    });

    document.getElementById("btn-reset-demo").addEventListener("click", () => {
      if (confirm("Réinitialiser avec 10 classes vierges (TCSF-1 à TCSF-10) ?")) {
        this.store.reset();
        this.refreshAllViews();
        this.showToast("Application réinitialisée avec 10 classes vides.");
      }
    });
  }

  refreshAllViews() {
    this.syncHeaderAndSelects();
    this.populateModuleFilters();
    this.populateSeanceDropdowns();
    this.renderDashboardKPIs();
    this.renderDashboardNotes();
    this.renderClassesTable();
    this.renderSaisieNotes();
    this.syncCahierDateMode();
    this.renderCahierStudentsGrid();
    this.renderAddedSeancesZone();
    this.renderCahierJournalTable();
    this.renderTpRoomGrid();
    this.renderStats();
    this.renderParamsForm();
  }

  syncCahierDateMode() {
    const cls = document.getElementById("cahier-classe").value;
    const date = document.getElementById("py-cahier-date").value;
    const existing = this.store.findSeanceByClassAndDate(cls, date);
    const banner = document.getElementById("cahier-date-conflict-banner");
    const btnAdd = document.getElementById("btn-ajouter-cahier-journal");

    if (existing) {
      banner.classList.remove("hidden");
      btnAdd.classList.add("is-modify-mode");
      btnAdd.innerHTML = "Modifier la séance<br />existante";
      if (!document.getElementById("cahier-seance-preview").value.trim()) {
        document.getElementById("cahier-seance-preview").value = existing.contenu || "";
      }
    } else {
      banner.classList.add("hidden");
      btnAdd.classList.remove("is-modify-mode");
      btnAdd.innerHTML = "Ajouter au Cahier<br />journal";
    }
  }

  syncHeaderAndSelects() {
    const cfg = this.appConfigService.getConfig();
    document.getElementById("sidebar-school").textContent = cfg.etablissement;
    document.getElementById("sidebar-meta-year").textContent = `Année : ${cfg.annee_scolaire} | ${cfg.matiere}`;
    document.getElementById("sidebar-meta-prof").textContent = `Prof : ${cfg.professeur}`;
    document.getElementById("dash-subtitle").textContent = `${cfg.etablissement} | ${cfg.matiere} | Prof : ${cfg.professeur} (${cfg.annee_scolaire})`;

    const selectIds = [
      "dash-class-select",
      "classes-target-select",
      "notes-class-select",
      "cahier-classe",
      "tp-classe",
      "stats-class-select"
    ];

    selectIds.forEach((id) => {
      const select = document.getElementById(id);
      const prevValue = select.value;
      select.innerHTML = "";
      cfg.classes.forEach((cls) => {
        const opt = document.createElement("option");
        opt.value = cls;
        opt.textContent = cls;
        select.appendChild(opt);
      });
      if (cfg.classes.includes(prevValue)) select.value = prevValue;
    });
  }

  populateModuleFilters() {
    const modules = Array.from(new Set(this.store.state.dictionnaire_seances.map((s) => s.module)));
    ["cahier-filter-module", "tp-module-filter", "dict-filter-module"].forEach((id) => {
      const sel = document.getElementById(id);
      const prev = sel.value;
      sel.innerHTML = `<option value="ALL">Tous les modules</option>`;
      modules.forEach((m) => {
        const opt = document.createElement("option");
        opt.value = m;
        opt.textContent = m;
        sel.appendChild(opt);
      });
      if (modules.includes(prev)) sel.value = prev;
    });
  }

  populateSeanceDropdowns() {
    const pairs = [
      { filterId: "cahier-filter-module", selectId: "cahier-choose-seance" },
      { filterId: "tp-module-filter", selectId: "tp-seance-select" }
    ];

    pairs.forEach(({ filterId, selectId }) => {
      const mod = document.getElementById(filterId).value;
      const sel = document.getElementById(selectId);
      const prev = sel.value;
      const list = mod === "ALL"
        ? this.store.state.dictionnaire_seances
        : this.store.state.dictionnaire_seances.filter((s) => s.module === mod);

      sel.innerHTML = `<option value="">-- Choisir la séance --</option>`;
      list.forEach((s) => {
        const opt = document.createElement("option");
        opt.value = s.id;
        opt.textContent = s.titre;
        sel.appendChild(opt);
      });
      if (list.some((s) => s.id === prev)) sel.value = prev;
    });
  }

  renderDashboardKPIs() {
    document.getElementById("kpi-classes-count").textContent = this.classesService.getActiveClassesCount();
    document.getElementById("kpi-students-count").textContent = this.classesService.getTotalStudentsCount();
  }

  renderDashboardNotes() {
    const cls = document.getElementById("dash-class-select").value;
    const sem = document.getElementById("dash-semester-select").value || "S1";
    const tbody = document.getElementById("dash-notes-tbody");
    const students = this.store.getClassStudents(cls);

    if (!cls || students.length === 0) {
      tbody.innerHTML = `<tr><td colspan="10" class="empty-row">Classe ${cls || ""} vierge — importez son fichier Excel dans « Gestion des Classes ».</td></tr>`;
      return;
    }

    const fmt = (v) => (v !== "" && v !== undefined && v !== null ? v : "-");

    tbody.innerHTML = students
      .map((s, idx) => {
        const n = s.notes?.[sem] || createEmptySemNotes();
        const moy = DataStore.computeMoyenne(n, s.bonus);
        const moyBadge =
          moy === null
            ? "-"
            : `<span class="${moy >= 10 ? "badge-pass" : "badge-fail"}">${moy.toFixed(2)}</span>`;
        return `
          <tr>
            <td>${idx + 1}</td>
            <td>${s.matricule}</td>
            <td><strong>${s.nom}</strong></td>
            <td>${fmt(n.cc1)}</td>
            <td>${fmt(n.cc2)}</td>
            <td>${fmt(n.activite)}</td>
            <td>${fmt(n.cahier)}</td>
            <td>${fmt(n.cc3)}</td>
            <td>${fmt(n.cc4)}</td>
            <td>${moyBadge}</td>
          </tr>
        `;
      })
      .join("");
  }

  renderClassesTable() {
    const cls = document.getElementById("classes-target-select").value;
    const tbody = document.getElementById("classes-tbody");
    const students = this.store.getClassStudents(cls);

    if (students.length === 0) {
      tbody.innerHTML = `<tr><td colspan="8" class="empty-row">Aucun élève dans ${cls} (classe vide). Utilisez « Importer la classe (.xlsx) ».</td></tr>`;
      return;
    }

    tbody.innerHTML = students
      .map(
        (s, idx) => `
        <tr>
          <td>${idx + 1}</td>
          <td>${cls}</td>
          <td><strong>${s.matricule}</strong></td>
          <td><strong>${s.nom}</strong></td>
          <td>${s.date_naiss || "-"}</td>
          <td>${s.groupe || ((idx + 1) % 2 === 1 ? "G1" : "G2")}</td>
          <td><strong>${ClassesConfigService.formatPosteLabel(s)}</strong></td>
          <td>
            <button class="btn-danger btn-del-stu" data-matricule="${s.matricule}">Supprimer</button>
          </td>
        </tr>
      `
      )
      .join("");

    tbody.querySelectorAll(".btn-del-stu").forEach((btn) => {
      btn.addEventListener("click", () => {
        this.store.removeStudent(cls, btn.dataset.matricule);
        this.refreshAllViews();
      });
    });
  }

  renderSaisieNotes() {
    const cls = document.getElementById("notes-class-select").value;
    const sem = document.getElementById("notes-semester-select").value;
    const tbody = document.getElementById("saisie-notes-tbody");
    const students = this.store.getClassStudents(cls);

    if (students.length === 0) {
      tbody.innerHTML = `<tr><td colspan="10" class="empty-row">Aucun élève dans ${cls}.</td></tr>`;
      return;
    }

    const fields = ["cc1", "cc2", "activite", "cahier", "cc3", "cc4"];

    tbody.innerHTML = students
      .map((s, idx) => {
        const n = s.notes[sem];
        const moy = DataStore.computeMoyenne(n, s.bonus);
        const inputsHtml = fields
          .map(
            (f) =>
              `<td><input type="number" step="0.25" min="0" max="20" class="note-input" data-mat="${s.matricule}" data-field="${f}" value="${n[f] ?? ""}" /></td>`
          )
          .join("");
        return `
          <tr>
            <td>${idx + 1}</td>
            <td>${s.matricule}</td>
            <td><strong>${s.nom}</strong></td>
            ${inputsHtml}
            <td id="moy-${s.matricule}"><strong>${moy !== null ? moy.toFixed(2) : "-"}</strong></td>
          </tr>
        `;
      })
      .join("");

    tbody.querySelectorAll(".note-input").forEach((inp) => {
      inp.addEventListener("input", () => {
        const stu = students.find((s) => s.matricule === inp.dataset.mat);
        if (!stu) return;
        let val = inp.value;
        if (val !== "" && (parseFloat(val) < 0 || parseFloat(val) > 20)) {
          val = Math.max(0, Math.min(20, parseFloat(val)));
          inp.value = val;
        }
        stu.notes[sem][inp.dataset.field] = val;
        const moy = DataStore.computeMoyenne(stu.notes[sem], stu.bonus);
        document.getElementById(`moy-${stu.matricule}`).innerHTML =
          `<strong>${moy !== null ? moy.toFixed(2) : "-"}</strong>`;
        this.store.save();
      });
    });
  }

  toggleStudentAbsenceByNum(num, forceAbsent, autoSave = true) {
    const cls = document.getElementById("cahier-classe").value;
    const date = document.getElementById("py-cahier-date").value;
    const students = this.store.getClassStudents(cls);
    const stu = students[num - 1];
    if (!stu) return;
    stu.absences = stu.absences || [];
    const exists = stu.absences.includes(date);
    if (forceAbsent && !exists) stu.absences.push(date);
    else if (!forceAbsent && exists) stu.absences = stu.absences.filter((d) => d !== date);
    if (autoSave) {
      this.store.save();
      this.renderCahierStudentsGrid();
    }
  }

  renderAbsentsNumbersZone(students, date) {
    const zone = document.getElementById("py-absents-nums-zone");
    const absentNums = [];
    students.forEach((stu, idx) => {
      if ((stu.absences || []).includes(date)) absentNums.push(String(idx + 1).padStart(2, "0"));
    });

    if (absentNums.length === 0) zone.textContent = "Aucun absent";
    else zone.innerHTML = absentNums.map((n) => `<span class="py-abs-num-pill">N°${n}</span>`).join("");
  }

  renderAddedSeancesZone() {
    const zone = document.getElementById("py-added-seances-zone");
    if (!this.sessionAddedSeances || this.sessionAddedSeances.length === 0) {
      zone.textContent = "Aucune séance";
      return;
    }
    zone.innerHTML = this.sessionAddedSeances
      .map((s) => {
        const absCount = Array.isArray(s.absents_nums) ? s.absents_nums.length : 0;
        return `<div class="py-added-seance-item">• [${s.date}] ${s.titre} (${absCount} abs.)</div>`;
      })
      .join("");
  }

  renderCahierStudentsGrid() {
    const cls = document.getElementById("cahier-classe").value;
    const date = document.getElementById("py-cahier-date").value;
    const students = this.store.getClassStudents(cls);
    const grid = document.getElementById("py-cahier-students-grid");

    this.renderAbsentsNumbersZone(students, date);

    const maxSlots = Math.max(44, students.length);
    const half = Math.ceil(maxSlots / 2);
    let html = "";

    for (let row = 0; row < half; row++) {
      const leftNum = row + 1;
      const rightNum = row + 1 + half;
      html += this.buildCahierSlotHTML(leftNum, students[leftNum - 1], date);
      html += this.buildCahierSlotHTML(rightNum, students[rightNum - 1], date);
    }
    grid.innerHTML = html;

    grid.querySelectorAll(".py-student-bar").forEach((bar) => {
      bar.addEventListener("click", (e) => {
        const num = Number(bar.dataset.num);
        if (!students[num - 1]) return;

        if (e.shiftKey && this.lastSelectedCahierNum !== null) {
          const start = Math.min(this.lastSelectedCahierNum, num);
          const end = Math.max(this.lastSelectedCahierNum, num);
          for (let i = start; i <= end; i++) {
            if (students[i - 1]) this.selectedCahierStudentNums.add(i);
          }
        } else {
          if (this.selectedCahierStudentNums.has(num)) this.selectedCahierStudentNums.delete(num);
          else this.selectedCahierStudentNums.add(num);
          this.lastSelectedCahierNum = num;
        }
        this.renderCahierStudentsGrid();
      });

      bar.addEventListener("dblclick", () => {
        const num = Number(bar.dataset.num);
        const stu = students[num - 1];
        if (!stu) return;
        const isAbs = (stu.absences || []).includes(date);
        this.toggleStudentAbsenceByNum(num, !isAbs, true);
      });
    });
  }

  buildCahierSlotHTML(num, stu, date) {
    const isAbsent = stu ? (stu.absences || []).includes(date) : false;
    const isSelected = this.selectedCahierStudentNums.has(num);
    const bonusTxt = stu && stu.bonus ? ` (${stu.bonus > 0 ? "+" : ""}${stu.bonus})` : "";
    return `
      <div class="py-student-slot">
        <div class="py-student-bar ${isAbsent ? "is-absent" : ""} ${isSelected ? "is-selected" : ""}" data-num="${num}" title="${stu ? `${stu.nom} (${stu.matricule})` : ""}">
          <span>${stu ? stu.nom + bonusTxt : ""}</span>
          <span>${isAbsent ? "ABS" : ""}</span>
        </div>
        <span class="py-slot-num">${String(num).padStart(2, "0")}</span>
      </div>
    `;
  }

  renderCahierJournalTable() {
    const cls = document.getElementById("cahier-classe").value;
    const tbody = document.getElementById("cahier-journal-tbody");
    const list = this.store.state.cahier_journal.filter((x) => !cls || x.classe === cls);
    document.getElementById("cahier-journal-count").textContent = `${list.length} séance(s)`;

    if (list.length === 0) {
      tbody.innerHTML = `<tr><td colspan="7" class="empty-row">Aucune séance enregistrée pour ${cls}.</td></tr>`;
      return;
    }

    tbody.innerHTML = list
      .map((item) => {
        const absLabel =
          Array.isArray(item.absents_nums) && item.absents_nums.length > 0
            ? item.absents_nums.map((n) => `N°${String(n).padStart(2, "0")}`).join(", ")
            : "Aucun";
        return `
          <tr>
            <td>${item.date}</td>
            <td>S${item.semestre}</td>
            <td><strong>${item.classe}</strong></td>
            <td>${item.titre}</td>
            <td>${item.contenu}</td>
            <td><strong>${absLabel}</strong></td>
            <td><button class="btn-danger btn-del-journal" data-id="${item.id}">✕</button></td>
          </tr>
        `;
      })
      .join("");

    tbody.querySelectorAll(".btn-del-journal").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = Number(btn.dataset.id);
        this.store.state.cahier_journal = this.store.state.cahier_journal.filter((x) => x.id !== id);
        this.store.save();
        this.syncCahierDateMode();
        this.renderCahierJournalTable();
      });
    });
  }

  renderTpRoomGrid() {
    const cls = document.getElementById("tp-classe").value;
    const semKey = `S${document.getElementById("tp-semestre").value}`;
    const grp = document.querySelector('input[name="tp-groupe-radio"]:checked').value;
    const allStudents = this.store.getClassStudents(cls);

    const filtered = allStudents.filter((stu, idx) => {
      const num = idx + 1;
      if (grp === "G1") return num % 2 === 1;
      if (grp === "G2") return num % 2 === 0;
      return true;
    });

    allStudents.forEach((stu, idx) => {
      if (!stu.poste) {
        stu.poste = `P${Math.floor(idx / 2) + 1}`;
        stu.seat = (idx % 2) + 1;
      }
    });

    const maxPosteFromStudents = filtered.reduce((maxP, s) => {
      const m = parseInt(String(s.poste || "").replace(/^P/i, ""), 10);
      return !isNaN(m) && m > maxP ? m : maxP;
    }, 0);

    const MAX_POSTES_TP = 22;
    const totalPostesNeeded = Math.min(
      MAX_POSTES_TP,
      Math.max(
        MAX_POSTES_TP,
        maxPosteFromStudents,
        grp === "ALL" ? Math.ceil(filtered.length / 2) : filtered.length
      )
    );

    const mainPostes = [];
    for (let i = 1; i <= Math.min(20, totalPostesNeeded); i++) mainPostes.push(`P${i}`);

    const extraPostes = [];
    for (let i = 21; i <= totalPostesNeeded; i++) extraPostes.push(`P${i}`);

    document.getElementById("py-tp-room-grid").innerHTML = mainPostes
      .map((posteCode) => this.buildTpStationHTML(posteCode, filtered, allStudents, semKey, grp))
      .join("");

    document.getElementById("py-tp-extra-container").innerHTML = extraPostes
      .map((posteCode) => this.buildTpStationHTML(posteCode, filtered, allStudents, semKey, grp))
      .join("");

    this.bindTpInteractions(allStudents, semKey);
  }

  bindTpInteractions(allStudents, semKey) {
    document.querySelectorAll(".py-tp-note-cell").forEach((inp) => {
      inp.addEventListener("input", () => {
        const stu = allStudents.find((s) => s.matricule === inp.dataset.mat);
        if (!stu) return;
        stu.notes[semKey].cc3 = inp.value;
        stu.notes[semKey].tp = inp.value;
        this.store.save();
      });
    });

    document.querySelectorAll(".py-tp-student-cell").forEach((cell) => {
      const mat = cell.dataset.mat;
      const poste = cell.dataset.poste;
      const seat = Number(cell.dataset.seat || 1);

      cell.addEventListener("dragstart", (e) => {
        if (!mat) {
          e.preventDefault();
          return;
        }
        this.draggedStudentMatricule = mat;
        e.dataTransfer.setData("text/plain", mat);
      });

      cell.addEventListener("dragover", (e) => {
        e.preventDefault();
        cell.classList.add("drag-over");
      });

      cell.addEventListener("dragleave", () => cell.classList.remove("drag-over"));

      cell.addEventListener("drop", (e) => {
        e.preventDefault();
        cell.classList.remove("drag-over");
        const sourceMat = this.draggedStudentMatricule || e.dataTransfer.getData("text/plain");
        this.draggedStudentMatricule = null;
        if (!sourceMat) return;

        const s1 = allStudents.find((s) => s.matricule === sourceMat);
        if (!s1) return;

        if (mat && mat !== sourceMat) {
          const s2 = allStudents.find((s) => s.matricule === mat);
          if (s2) {
            const tmpPoste = s1.poste;
            const tmpSeat = s1.seat;
            s1.poste = s2.poste;
            s1.seat = s2.seat;
            s2.poste = tmpPoste;
            s2.seat = tmpSeat;
            this.setTpDirty(true);
            this.renderTpRoomGrid();
            this.showToast(`Permuté : ${s1.nom} ↔ ${s2.nom}. Cliquez sur « Enregistrer / Actualiser » (2412) pour fixer.`);
          }
        } else if (!mat) {
          s1.poste = poste;
          s1.seat = seat;
          this.setTpDirty(true);
          this.renderTpRoomGrid();
          this.showToast(`${s1.nom} déplacé vers ${poste}. Cliquez sur « Enregistrer / Actualiser » (2412) pour fixer.`);
        }
      });

      cell.addEventListener("click", () => {
        if (!mat) return;
        if (this.swapModeActive) {
          if (!this.swapFirstStudent) {
            this.swapFirstStudent = mat;
            this.showToast("1er élève sélectionné. Cliquez sur le 2ème élève.");
            this.renderTpRoomGrid();
          } else if (this.swapFirstStudent !== mat) {
            const s1 = allStudents.find((s) => s.matricule === this.swapFirstStudent);
            const s2 = allStudents.find((s) => s.matricule === mat);
            if (s1 && s2) {
              const tmpPoste = s1.poste;
              const tmpSeat = s1.seat;
              s1.poste = s2.poste;
              s1.seat = s2.seat;
              s2.poste = tmpPoste;
              s2.seat = tmpSeat;
              this.setTpDirty(true);
              this.showToast(`Permuté : ${s1.nom} ↔ ${s2.nom}. Cliquez sur « Enregistrer / Actualiser » (2412) pour fixer.`);
            }
            this.swapModeActive = false;
            this.swapFirstStudent = null;
            this.renderTpRoomGrid();
          }
          return;
        }
        this.selectedTpStudentMatricule = mat;
        this.renderTpRoomGrid();
      });
    });
  }

  buildTpStationHTML(posteCode, filteredStudents, allStudents, semKey, grp) {
    const assigned = filteredStudents.filter((s) => s.poste === posteCode);
    let topStu = null;
    let botStu = null;

    if (grp === "G1") {
      topStu = assigned[0] || null;
      botStu = assigned[1] || null;
    } else if (grp === "G2") {
      botStu = assigned[0] || null;
      topStu = assigned[1] || null;
    } else {
      topStu = assigned.find((s) => s.seat === 1) || assigned[0] || null;
      botStu = assigned.find((s) => s.seat === 2 && s !== topStu) || assigned[1] || null;
    }

    const topNum = topStu ? allStudents.indexOf(topStu) + 1 : "";
    const botNum = botStu ? allStudents.indexOf(botStu) + 1 : "";

    const topVal = topStu ? topStu.notes?.[semKey]?.cc3 ?? topStu.notes?.[semKey]?.tp ?? "" : "";
    const botVal = botStu ? botStu.notes?.[semKey]?.cc3 ?? botStu.notes?.[semKey]?.tp ?? "" : "";

    return `
      <div class="py-tp-station">
        <div class="py-tp-rows">
          <div class="py-tp-seat-row">
            <input type="number" step="0.25" min="0" max="20" class="py-tp-note-cell"
              data-mat="${topStu ? topStu.matricule : ""}" value="${topVal}" ${topStu ? "" : "disabled"} />
            <div class="py-tp-student-cell seat-top ${this.swapFirstStudent === topStu?.matricule || this.selectedTpStudentMatricule === topStu?.matricule ? "is-swap-selected" : ""}"
              draggable="${topStu ? "true" : "false"}"
              data-poste="${posteCode}" data-seat="1"
              data-mat="${topStu ? topStu.matricule : ""}"
              title="${topStu ? `${topStu.nom} — ${topStu.matricule}` : ""}">
              <span class="py-tp-stu-name">${topStu ? topStu.nom : ""}</span>
              ${topNum ? `<span class="py-tp-stu-num">${topNum}</span>` : ""}
            </div>
          </div>
          <div class="py-tp-seat-row">
            <input type="number" step="0.25" min="0" max="20" class="py-tp-note-cell"
              data-mat="${botStu ? botStu.matricule : ""}" value="${botVal}" ${botStu ? "" : "disabled"} />
            <div class="py-tp-student-cell seat-bottom ${this.swapFirstStudent === botStu?.matricule || this.selectedTpStudentMatricule === botStu?.matricule ? "is-swap-selected" : ""}"
              draggable="${botStu ? "true" : "false"}"
              data-poste="${posteCode}" data-seat="2"
              data-mat="${botStu ? botStu.matricule : ""}"
              title="${botStu ? `${botStu.nom} — ${botStu.matricule}` : ""}">
              <span class="py-tp-stu-name">${botStu ? botStu.nom : ""}</span>
              ${botNum ? `<span class="py-tp-stu-num">${botNum}</span>` : ""}
            </div>
          </div>
        </div>
        <div class="py-tp-badge-col">
          <span>:||:</span>
          <div class="py-tp-p-badge">${posteCode}</div>
        </div>
      </div>
    `;
  }

  renderStats() {
    const cls = document.getElementById("stats-class-select").value;
    const students = this.store.getClassStudents(cls);
    const moyennes = students
      .map((s) => DataStore.computeMoyenne(s.notes?.S1, s.bonus))
      .filter((m) => m !== null);

    document.getElementById("stat-effectif").textContent = moyennes.length;
    if (moyennes.length === 0) {
      document.getElementById("stat-moyenne").textContent = "0.00";
      document.getElementById("stat-minmax").textContent = "- / -";
      document.getElementById("stat-taux").textContent = "0%";
      document.getElementById("stats-distribution-tbody").innerHTML =
        `<tr><td colspan="4" class="empty-row">Aucune note saisie pour ${cls}.</td></tr>`;
      return;
    }

    const avg = moyennes.reduce((a, b) => a + b, 0) / moyennes.length;
    const max = Math.max(...moyennes);
    const min = Math.min(...moyennes);
    const passed = moyennes.filter((m) => m >= 10).length;
    const rate = Math.round((passed / moyennes.length) * 100);

    document.getElementById("stat-moyenne").textContent = avg.toFixed(2);
    document.getElementById("stat-minmax").textContent = `${max.toFixed(2)} / ${min.toFixed(2)}`;
    document.getElementById("stat-taux").textContent = `${rate}%`;

    const tranches = [
      { label: "< 08.00 (Insuffisant)", count: moyennes.filter((m) => m < 8).length },
      { label: "08.00 – 09.99 (Passable faible)", count: moyennes.filter((m) => m >= 8 && m < 10).length },
      { label: "10.00 – 13.99 (Assez bien)", count: moyennes.filter((m) => m >= 10 && m < 14).length },
      { label: "14.00 – 20.00 (Bien / Très bien)", count: moyennes.filter((m) => m >= 14).length }
    ];

    document.getElementById("stats-distribution-tbody").innerHTML = tranches
      .map((t) => {
        const pct = Math.round((t.count / moyennes.length) * 100);
        return `
          <tr>
            <td>${t.label}</td>
            <td><strong>${t.count}</strong></td>
            <td>${pct}%</td>
            <td>
              <div class="progress-bar-bg">
                <div class="progress-bar-fill" style="width:${pct}%"></div>
              </div>
            </td>
          </tr>
        `;
      })
      .join("");
  }

  renderParamsForm() {
    const cfg = this.appConfigService.getConfig();
    document.getElementById("param-etablissement").value = cfg.etablissement;
    document.getElementById("param-matiere").value = cfg.matiere;
    document.getElementById("param-prof").value = cfg.professeur;
    document.getElementById("param-annee").value = cfg.annee_scolaire;
    document.getElementById("param-password").value = cfg.password_tp || "2412";
    document.getElementById("param-nb-classes").value = cfg.classes.length;
    this.renderClassesInputsGrid(cfg.classes.length, cfg.classes);
    this.populateDictionaryEditorSelect();
  }

  renderClassesInputsGrid(count, existingClasses = null) {
    const cfgClasses = existingClasses || this.appConfigService.getConfig().classes;
    const container = document.getElementById("py-classes-inputs-grid");
    let html = "";
    for (let i = 0; i < count; i++) {
      const val = cfgClasses[i] || `TCSF-${i + 1}`;
      html += `
        <div class="py-class-mini-row">
          <label>Classe ${i + 1} :</label>
          <input type="text" class="py-class-name-field" value="${val}" />
        </div>
      `;
    }
    container.innerHTML = html;
  }

  populateDictionaryEditorSelect(selectedId = null) {
    const mod = document.getElementById("dict-filter-module").value;
    const sel = document.getElementById("dict-select-seance");
    const list = mod === "ALL"
      ? this.store.state.dictionnaire_seances
      : this.store.state.dictionnaire_seances.filter((s) => s.module === mod);

    sel.innerHTML = "";
    list.forEach((s) => {
      const opt = document.createElement("option");
      opt.value = s.id;
      opt.textContent = s.titre;
      sel.appendChild(opt);
    });

    if (selectedId && list.some((s) => s.id === selectedId)) sel.value = selectedId;
    this.loadSelectedDictionaryItem();
  }

  loadSelectedDictionaryItem() {
    const id = document.getElementById("dict-select-seance").value;
    const item = this.store.state.dictionnaire_seances.find((s) => s.id === id);
    document.getElementById("dict-titre-input").value = item ? item.titre : "";
    document.getElementById("dict-contenu-textarea").value = item ? item.contenu : "";
  }
}

document.addEventListener("DOMContentLoaded", () => {
  window.app = new AppController();
});


/* ==================== MODULE AUTONOME SCANNER DOCUMENT (OCR) ==================== */
document.addEventListener("DOMContentLoaded", () => {
  const btnOpen = document.getElementById("btn-open-scan-modal");
  const btnClose = document.getElementById("btn-close-scan-modal");
  const modal = document.getElementById("modal-scan-ocr");
  const inputImg = document.getElementById("input-scan-image");
  const statusEl = document.getElementById("scan-status-bar");
  const textArea = document.getElementById("scan-extracted-textarea");
  const btnExport = document.getElementById("btn-scan-export-direct");
  const btnApply = document.getElementById("btn-apply-scan-notes");

  if (!btnOpen || !modal) return;

  function syncClassOptions() {
    const targetSel = document.getElementById("scan-target-class");
    const sourceSel = document.getElementById("notes-class-select") || document.getElementById("dash-class-select") || document.getElementById("tp-classe");
    if (targetSel && sourceSel) {
      targetSel.innerHTML = sourceSel.innerHTML;
      targetSel.value = sourceSel.value;
    }
  }

  function extractPairsFromText(text) {
    const lines = String(text || "").split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
    const out = [];
    for (const line of lines) {
      const massarMatch = line.match(/([A-Z]{1,2}\d{7,12})/i);
      const numMatch = line.match(/\b(\d{1,2})\b/);
      const noteMatches = [...line.matchAll(/\b([0-1]?\d(?:[.,]\d{1,2})?|20(?:[.,]0+)?)\b/g)];
      if (noteMatches.length === 0) continue;
      const lastNote = parseFloat(noteMatches[noteMatches.length - 1][1].replace(",", "."));
      if (Number.isNaN(lastNote) || lastNote < 0 || lastNote > 20) continue;
      if (massarMatch) out.push(`${massarMatch[1].toUpperCase()}  ${lastNote}`);
      else if (numMatch) out.push(`${numMatch[1]}  ${lastNote}`);
    }
    return out;
  }

  function parseTextarea(rawText) {
    const lines = String(rawText || "").split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
    const parsed = [];
    for (const line of lines) {
      const parts = line.split(/[\s;|,\t]+/).filter(Boolean);
      if (parts.length < 2) continue;
      const key = parts[0];
      const noteVal = parseFloat(parts[parts.length - 1].replace(",", "."));
      if (!Number.isNaN(noteVal) && noteVal >= 0 && noteVal <= 20) {
        parsed.push({ key, note: noteVal });
      }
    }
    return parsed;
  }

  btnOpen.addEventListener("click", () => {
    syncClassOptions();
    if (statusEl) statusEl.textContent = "";
    modal.classList.remove("hidden");
    modal.style.display = "flex";
  });

  if (btnClose) {
    btnClose.addEventListener("click", () => {
      modal.classList.add("hidden");
      modal.style.display = "none";
    });
  }

  if (inputImg) {
    inputImg.addEventListener("change", async (e) => {
      const file = e.target.files?.[0];
      if (!file) return;
      if (statusEl) statusEl.textContent = "⏳ Analyse OCR en cours...";
      try {
        if (typeof Tesseract !== "undefined" && Tesseract.recognize) {
          const result = await Tesseract.recognize(file, "fra+eng", {
            logger: (m) => {
              if (m.status === "recognizing text" && typeof m.progress === "number" && statusEl) {
                statusEl.textContent = `⏳ Reconnaissance : ${Math.round(m.progress * 100)}%`;
              }
            }
          });
          const rawText = (result?.data?.text || "").trim();
          const parsedLines = extractPairsFromText(rawText);
          if (textArea) textArea.value = parsedLines.length > 0 ? parsedLines.join("\n") : rawText;
          if (statusEl) statusEl.textContent = `✅ Scan terminé (${parsedLines.length} ligne(s) détectée(s)).`;
        } else if (statusEl) {
          statusEl.textContent = "⚠️ Tesseract non chargé : saisissez manuellement (N° ou CodeMassar  Note).";
        }
      } catch (err) {
        console.error(err);
        if (statusEl) statusEl.textContent = "❌ Erreur OCR.";
      }
    });
  }

  if (btnExport) {
    btnExport.addEventListener("click", () => {
      const cls = document.getElementById("scan-target-class")?.value || "Classe";
      const sem = document.getElementById("scan-target-sem")?.value || "S1";
      const field = document.getElementById("scan-target-field")?.value || "cc1";
      const pairs = parseTextarea(textArea?.value || "");
      if (pairs.length === 0) {
        alert("Aucune ligne valide détectée.");
        return;
      }
      if (typeof XLSX !== "undefined") {
        const rows = [["Classe", cls, "Semestre", sem, "Colonne", field.toUpperCase()], ["Identifiant", "Note / 20"]];
        pairs.forEach((p) => rows.push([p.key, p.note]));
        const wb = XLSX.utils.book_new();
        const ws = XLSX.utils.aoa_to_sheet(rows);
        XLSX.utils.book_append_sheet(wb, ws, `Scan_${cls}`.slice(0, 31));
        XLSX.writeFile(wb, `Scan_Notes_${cls}_${sem}_${field.toUpperCase()}.xlsx`);
      }
    });
  }

  if (btnApply) {
    btnApply.addEventListener("click", () => {
      const cls = document.getElementById("scan-target-class")?.value;
      const sem = document.getElementById("scan-target-sem")?.value || "S1";
      const field = document.getElementById("scan-target-field")?.value || "cc1";
      const pairs = parseTextarea(textArea?.value || "");
      if (!cls || !window.app || !window.app.store) return;

      const students = window.app.store.getClassStudents(cls);
      if (!students || students.length === 0) {
        alert(`La classe ${cls} est vide.`);
        return;
      }

      let updated = 0;
      pairs.forEach(({ key, note }) => {
        const cleanKey = String(key).trim().toUpperCase();
        const st = students.find((s, idx) => {
          const numStr = String(s.numero || idx + 1);
          const matStr = String(s.matricule || "").trim().toUpperCase();
          return numStr === cleanKey || (matStr && matStr === cleanKey);
        });
        if (st) {
          if (!st.notes) st.notes = { S1: {}, S2: {} };
          if (!st.notes[sem]) st.notes[sem] = {};
          st.notes[sem][field] = note;
          updated++;
        }
      });

      window.app.store.save();
      if (window.app.refreshAllViews) window.app.refreshAllViews();
      modal.classList.add("hidden");
      modal.style.display = "none";
      alert(`${updated} note(s) injectée(s) dans ${cls} (${sem}).`);
    });
  }
});

// --- Placement du panneau uniquement dans la zone Auto-évaluation ---
// --- Gestionnaire Auto-évaluation complet et non bloquant ---
// --- Gestionnaire Auto-évaluation complet et non bloquant ---
(function initAutoEvalComplet() {
  const QUIZ_MODULES = [
    { label: "Module 1", path: "www/Module1/index.html", folder: "www/Module1" },
    { label: "Système d'exploitation", path: "www/Module2/systeme_ex/index.html", folder: "www/Module2/systeme_ex" },
    { label: "Traitement de texte", path: "www/Module2/Word/index.html", folder: "www/Module2/Word" },
    { label: "Tableur", path: "www/Module2/Excel/index.html", folder: "www/Module2/Excel" }
  ];

  const QUESTION_TYPES = [
    { value: "choix_multiple", label: "Choix multiple" },
    { value: "cliquer_glisser", label: "Cliquer-glisser" },
    { value: "table_correspondance", label: "Table de correspondance" }
  ];

  const state = {
    selectedPath: QUIZ_MODULES[0].path,
    selectedLabel: QUIZ_MODULES[0].label,
    questionsByQuiz: {},
    timer: null
  };

  function defaultQuestionsFor(label) {
    return [
      { id: "q1", text: label + " - Question 1", type: "choix_multiple" },
      { id: "q2", text: label + " - Question 2", type: "cliquer_glisser" },
      { id: "q3", text: label + " - Question 3", type: "table_correspondance" }
    ];
  }

  function extractQuestionsFromText(rawText) {
    const list = [];
    try {
      const parsed = JSON.parse(rawText);
      const arr = Array.isArray(parsed) ? parsed : (parsed.questions || parsed.quiz || []);
      if (Array.isArray(arr)) {
        arr.forEach((item, i) => {
          const title = item.question || item.text || item.intitule || item.title || item.q;
          if (title) {
            list.push({
              id: item.id || ("q" + (i + 1)),
              text: String(title).trim(),
              type: item.type || "choix_multiple"
            });
          }
        });
        if (list.length > 0) return list;
      }
    } catch (_) {}

    const rx = /(?:question|intitule|enonce|text)\s*:\s*["'`]([^"'`\n]{4,220})["'`]/gi;
    let m;
    let idx = 1;
    while ((m = rx.exec(rawText)) !== null) {
      const clean = m[1].trim();
      if (!list.some((q) => q.text === clean)) {
        list.push({ id: "q" + idx++, text: clean, type: "choix_multiple" });
      }
    }
    return list;
  }

  async function loadQuestionsForModule(modObj) {
    if (state.questionsByQuiz[modObj.path] && state.questionsByQuiz[modObj.path].length > 0) {
      return state.questionsByQuiz[modObj.path];
    }

    const candidates = [
      modObj.folder + "/questions.json",
      modObj.folder + "/quiz.json",
      modObj.folder + "/questions.js",
      modObj.folder + "/script.js",
      modObj.folder + "/app.js",
      modObj.path
    ];

    for (const url of candidates) {
      try {
        const resp = await fetch(url, { cache: "no-store" });
        if (!resp.ok) continue;
        const txt = await resp.text();
        if (url.endsWith(".html")) {
          const doc = new DOMParser().parseFromString(txt, "text/html");
          const nodes = Array.from(
            doc.querySelectorAll("[data-question], .question-text, .question-item, .quiz-question, fieldset legend")
          );
          const domQ = nodes
            .map((el, i) => {
              const t = (el.dataset.question || el.textContent || "").trim();
              if (!t) return null;
              return { id: "q" + (i + 1), text: t.slice(0, 180), type: el.dataset.type || "choix_multiple" };
            })
            .filter(Boolean);
          if (domQ.length > 0) {
            state.questionsByQuiz[modObj.path] = domQ;
            return domQ;
          }
        } else {
          const extracted = extractQuestionsFromText(txt);
          if (extracted.length > 0) {
            state.questionsByQuiz[modObj.path] = extracted;
            return extracted;
          }
        }
      } catch (_) {}
    }

    const fb = defaultQuestionsFor(modObj.label);
    state.questionsByQuiz[modObj.path] = fb;
    return fb;
  }

  function isLoginVisible() {
    return Array.from(document.querySelectorAll('input[type="password"]')).some(
      (inp) => inp.offsetParent !== null
    );
  }

  function findAutoEvalContentContainer() {
    if (isLoginVisible()) return null;

    const blocks = Array.from(document.querySelectorAll("section, div, form, fieldset, article"));
    let best = null;
    let bestScore = 0;

    for (const el of blocks) {
      if (el.id === "autoEvalQuizPanel" || el.closest("#autoEvalQuizPanel")) continue;
      if (el.offsetParent === null) continue;

      const meta = ((el.id || "") + " " + (el.className || "")).toLowerCase();
      if (/(sidebar|aside|navbar|sidenav|login|auth|modal|param|settings)/i.test(meta)) continue;

      const txt = el.textContent || "";
      const hasQuizLinks = /liens?\s+des?\s+quiz|[ée]dition\s+des?\s+questions/i.test(txt);
      const hasAutoEval = /auto[\s-]*[ée]valuation/i.test(txt);
      if (!hasQuizLinks && !hasAutoEval) continue;

      let score = 0;
      if (hasQuizLinks) score += 14;
      if (hasAutoEval) score += 6;
      if (/activ[ée]/i.test(txt) || /enregistrer/i.test(txt)) score += 3;
      if (txt.length < 2500) score += 5;

      if (score > bestScore) {
        best = el;
        bestScore = score;
      }
    }
    return best;
  }

  function buildPanel() {
    const panel = document.createElement("div");
    panel.id = "autoEvalQuizPanel";
    panel.style.cssText =
      "display:none;width:100%;box-sizing:border-box;margin:12px 0;padding:14px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;clear:both;";

    panel.innerHTML = `
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-bottom:10px;">
        <label for="quizTargetSelect" style="font-weight:bold;color:#0f172a;">Quiz à gérer :</label>
        <select id="quizTargetSelect" style="padding:6px 10px;border:1px solid #94a3b8;border-radius:4px;background:#fff;color:#0f172a;min-width:220px;"></select>
        <button type="button" id="btnModifierModule1" style="padding:6px 14px;background:#0489B1;color:#fff;border:none;border-radius:4px;cursor:pointer;font-weight:bold;">
          Modifier
        </button>
      </div>

      <div id="quizQuestionsEditorBox" style="display:none;padding-top:10px;border-top:1px dashed #cbd5e1;">
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-bottom:8px;">
          <label for="questionListSelect" style="font-weight:bold;color:#0f172a;">Question :</label>
          <select id="questionListSelect" style="padding:6px 10px;border:1px solid #94a3b8;border-radius:4px;background:#fff;color:#0f172a;min-width:280px;max-width:100%;"></select>

          <label for="questionTypeSelect" style="font-weight:bold;color:#0f172a;">Type de question :</label>
          <select id="questionTypeSelect" style="padding:6px 10px;border:1px solid #94a3b8;border-radius:4px;background:#fff;color:#0f172a;"></select>
        </div>

        <div style="margin-bottom:10px;">
          <input type="text" id="questionTextInput" placeholder="Texte de la question sélectionnée..." style="width:100%;box-sizing:border-box;padding:7px 10px;border:1px solid #94a3b8;border-radius:4px;background:#fff;color:#0f172a;" />
        </div>

        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;">
          <button type="button" id="btnApplyExportQuiz" style="padding:6px 14px;background:#0f766e;color:#fff;border:none;border-radius:4px;cursor:pointer;font-weight:bold;">
            Appliquer &amp; Exporter
          </button>
          <span id="quizEditorStatus" style="font-size:12px;color:#334155;"></span>
        </div>
      </div>
    `;

    const quizSel = panel.querySelector("#quizTargetSelect");
    QUIZ_MODULES.forEach((m) => {
      const opt = document.createElement("option");
      opt.value = m.path;
      opt.textContent = m.label;
      quizSel.appendChild(opt);
    });

    const typeSel = panel.querySelector("#questionTypeSelect");
    QUESTION_TYPES.forEach((t) => {
      const opt = document.createElement("option");
      opt.value = t.value;
      opt.textContent = t.label;
      typeSel.appendChild(opt);
    });

    return panel;
  }

  async function populateQuestions(panel, openEditor) {
    const quizSel = panel.querySelector("#quizTargetSelect");
    const qSel = panel.querySelector("#questionListSelect");
    const typeSel = panel.querySelector("#questionTypeSelect");
    const txtInp = panel.querySelector("#questionTextInput");
    const box = panel.querySelector("#quizQuestionsEditorBox");
    const status = panel.querySelector("#quizEditorStatus");

    const modObj = QUIZ_MODULES.find((m) => m.path === quizSel.value) || QUIZ_MODULES[0];
    state.selectedPath = modObj.path;
    state.selectedLabel = modObj.label;
    window.activeQuizFile = modObj.path;

    const list = await loadQuestionsForModule(modObj);
    qSel.innerHTML = "";
    list.forEach((q, i) => {
      const opt = document.createElement("option");
      opt.value = q.id;
      opt.textContent = `${i + 1}. ${q.text}`;
      qSel.appendChild(opt);
    });

    if (list.length > 0) {
      qSel.value = list[0].id;
      typeSel.value = list[0].type || "choix_multiple";
      txtInp.value = list[0].text;
    }
    if (openEditor) box.style.display = "block";
    if (status) status.textContent = `${list.length} question(s) chargée(s) pour ${modObj.label}.`;
  }

  function bindEvents(panel) {
    if (panel.dataset.boundComplet) return;
    panel.dataset.boundComplet = "1";

    const quizSel = panel.querySelector("#quizTargetSelect");
    const btnMod = panel.querySelector("#btnModifierModule1");
    const qSel = panel.querySelector("#questionListSelect");
    const typeSel = panel.querySelector("#questionTypeSelect");
    const txtInp = panel.querySelector("#questionTextInput");
    const btnExport = panel.querySelector("#btnApplyExportQuiz");
    const status = panel.querySelector("#quizEditorStatus");

    quizSel.addEventListener("change", () => populateQuestions(panel, true));
    btnMod.addEventListener("click", () => populateQuestions(panel, true));

    qSel.addEventListener("change", () => {
      const list = state.questionsByQuiz[state.selectedPath] || [];
      const q = list.find((item) => item.id === qSel.value);
      if (q) {
        typeSel.value = q.type || "choix_multiple";
        txtInp.value = q.text;
      }
    });

    typeSel.addEventListener("change", () => {
      const list = state.questionsByQuiz[state.selectedPath] || [];
      const q = list.find((item) => item.id === qSel.value);
      if (q) q.type = typeSel.value;
    });

    txtInp.addEventListener("input", () => {
      const list = state.questionsByQuiz[state.selectedPath] || [];
      const q = list.find((item) => item.id === qSel.value);
      if (q) {
        q.text = txtInp.value;
        const opt = qSel.options[qSel.selectedIndex];
        if (opt) opt.textContent = `${qSel.selectedIndex + 1}. ${txtInp.value}`;
      }
    });

    btnExport.addEventListener("click", () => {
      const list = state.questionsByQuiz[state.selectedPath] || [];
      const q = list.find((item) => item.id === qSel.value);
      if (q) {
        q.text = txtInp.value;
        q.type = typeSel.value;
      }

      window.updatedQuizQuestions = {
        module: state.selectedLabel,
        path: state.selectedPath,
        questions: list
      };
      document.dispatchEvent(new CustomEvent("quizQuestionsApplied", { detail: window.updatedQuizQuestions }));

      const blob = new Blob([JSON.stringify(window.updatedQuizQuestions, null, 2)], {
        type: "application/json;charset=utf-8"
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `quiz_${state.selectedLabel.toLowerCase().replace(/[^a-z0-9]+/gi, "_")}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);

      if (status) status.textContent = `Appliqué sur ${state.selectedLabel} puis exporté en JSON.`;
    });
  }

  function syncPanel() {
    document.querySelectorAll("#quizModuleSelectorBar").forEach((el) => el.remove());

    let panel = document.getElementById("autoEvalQuizPanel");
    if (!panel) panel = buildPanel();
    bindEvents(panel);

    const container = findAutoEvalContentContainer();
    if (!container) {
      panel.style.display = "none";
      return;
    }
    if (panel.parentNode !== container) container.appendChild(panel);
    panel.style.display = "block";
  }

  function scheduleSync() {
    if (state.timer) clearTimeout(state.timer);
    state.timer = setTimeout(syncPanel, 150);
  }

  document.addEventListener("DOMContentLoaded", scheduleSync);
  window.addEventListener("load", scheduleSync);
  window.addEventListener("hashchange", scheduleSync);
  document.addEventListener("click", (e) => {
    if (e.target && e.target.closest && e.target.closest("#autoEvalQuizPanel")) return;
    scheduleSync();
  });
})();