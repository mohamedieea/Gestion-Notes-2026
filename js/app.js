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
    this._initCloudSync();
  }

  async _initCloudSync() {
    if (this.store && typeof this.store.syncFromCloud === "function") {
      const synced = await this.store.syncFromCloud();
      if (synced) {
        this.refreshAllViews();
      }
    }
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

    const getCurrentClassAndSem = () => {
      const notesActive = document.getElementById("tab-notes")?.classList.contains("active");
      const classesActive = document.getElementById("tab-classes")?.classList.contains("active");
      const tpActive = document.getElementById("tab-tp")?.classList.contains("active");
      const cls = notesActive
        ? document.getElementById("notes-class-select").value
        : classesActive
        ? document.getElementById("classes-target-select").value
        : tpActive
        ? document.getElementById("tp-classe").value
        : document.getElementById("dash-class-select").value;
      const sem = notesActive
        ? document.getElementById("notes-semester-select").value
        : tpActive
        ? `S${document.getElementById("tp-semestre").value}`
        : document.getElementById("dash-semester-select").value || "S1";
      return { cls, sem };
    };

    const handleExportMassarSelected = () => {
      const { cls, sem } = getCurrentClassAndSem();
      if (!cls || this.store.getClassStudents(cls).length === 0) {
        this.showToast(`La classe ${cls || ""} est vide.`);
        return;
      }
      const fileName = this.exportService.exportMassarSelectedClass(cls, sem);
      this.showToast(`Export Massar réussi : ${fileName}`);
    };

    const handleExportMassarAll = () => {
      const { sem } = getCurrentClassAndSem();
      const count = this.exportService.exportMassarAllClasses(sem);
      if (count === 0) {
        this.showToast("Aucune classe active à exporter.");
      } else {
        this.showToast(`${count} fichier(s) Massar (${sem}) exporté(s).`);
      }
    };

    ["btn-export-massar-selected", "btn-notes-massar-selected"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.addEventListener("click", handleExportMassarSelected);
    });

    ["btn-export-massar-all", "btn-notes-massar-all"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.addEventListener("click", handleExportMassarAll);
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
        const res = await this.excelService.importSingleFile(file, targetClass, true);
        this.refreshAllViews();
        document.getElementById("classes-target-select").value = res.className;
        document.getElementById("dash-class-select").value = res.className;
        if (res.semester) {
          document.getElementById("dash-semester-select").value = res.semester;
          document.getElementById("notes-semester-select").value = res.semester;
        }
        this.refreshAllViews();
        this.showToast(`${res.count} élève(s) et notes (${res.semester}) importés dans ${res.className}.`);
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
    // ==================== 6. STATISTIQUES ====================
    document.querySelectorAll(".stats-subtab-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.dataset.statsTab;
        document.querySelectorAll(".stats-subtab-btn").forEach((b) => {
          const active = b.dataset.statsTab === target;
          b.classList.toggle("btn-primary", active);
          b.classList.toggle("btn-outline", !active);
        });
        document.querySelectorAll(".stats-subtab-panel").forEach((panel) => {
          panel.style.display = panel.id === `stats-subtab-${target}` ? "" : "none";
        });
        this.renderStats();
      });
    });

    document.querySelectorAll('input[name="stats-gen-sem"]').forEach((radio) => {
      radio.addEventListener("change", () => this.renderGeneralStats());
    });

    document.getElementById("stats-eleve-class-select").addEventListener("change", () => {
      document.getElementById("stats-eleve-query").value = "";
    });
    document.getElementById("stats-eleve-sem-select").addEventListener("change", () => {
      if (document.getElementById("stats-eleve-query").value.trim()) {
        this.renderStudentStats();
      }
    });
    document.getElementById("stats-eleve-query").addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        this.renderStudentStats();
      }
    });
    document.getElementById("btn-stats-eleve-search").addEventListener("click", () => this.renderStudentStats());

    document.getElementById("stats-class-select").addEventListener("change", () => this.renderStats());
    document.getElementById("stats-cls-sem-select").addEventListener("change", () => this.renderStats());
    document.getElementById("btn-stats-cls-ok").addEventListener("click", () => this.renderStats());

    document.getElementById("btn-stats-refresh").addEventListener("click", () => {
      this.renderStats();
      this.showToast("Statistiques actualisées.");
    });

    document.getElementById("btn-stats-export-xlsx").addEventListener("click", () => this.exportStatsBilanXlsx());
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

    // ==================== 8. GESTION AUTO-ÉVALUATION (PROF) ====================
    const formQuizAdmin = document.getElementById("form-quiz-admin");
    if (formQuizAdmin) {
      formQuizAdmin.addEventListener("submit", (e) => {
        e.preventDefault();
        this.store.state.quiz_config = {
          active: document.getElementById("qa-active").value === "true",
          titre: document.getElementById("qa-titre").value.trim() || "Auto-évaluation Informatique",
          semestre: document.getElementById("qa-semestre").value,
          colonne: document.getElementById("qa-colonne").value,
          date_debut: document.getElementById("qa-date-debut").value,
          date_fin: document.getElementById("qa-date-fin").value,
          max_essais: parseInt(document.getElementById("qa-max-essais").value, 10) || 3,
          lien_quiz: document.getElementById("qa-lien-quiz").value.trim() || "www/systeme/index.html"
        };
        this.store.save();
        this.showToast("✅ Paramètres de l'auto-évaluation enregistrés et synchronisés.");
      });
    }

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
    this.renderQuizAdminForm();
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
      "stats-class-select",
      "stats-eleve-class-select"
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

  _applyTpMoveOrSwap(allStudents, sourceMat, targetCell) {
    if (!sourceMat || !targetCell) return;
    const s1 = allStudents.find((s) => s.matricule === sourceMat);
    if (!s1) return;

    const targetMat = targetCell.dataset.mat;
    const targetPoste = targetCell.dataset.poste;
    const targetSeat = Number(targetCell.dataset.seat || 1);

    if (targetMat && targetMat !== sourceMat) {
      const s2 = allStudents.find((s) => s.matricule === targetMat);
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
    } else if (!targetMat && targetPoste) {
      s1.poste = targetPoste;
      s1.seat = targetSeat;
      this.setTpDirty(true);
      this.renderTpRoomGrid();
      this.showToast(`${s1.nom} déplacé vers ${targetPoste}. Cliquez sur « Enregistrer / Actualiser » (2412) pour fixer.`);
    }
  }

  _applyTpMoveOrSwap(allStudents, sourceMat, targetCell) {
    if (!sourceMat || !targetCell) return;
    const s1 = allStudents.find((s) => s.matricule === sourceMat);
    if (!s1) return;

    const targetMat = targetCell.dataset.mat;
    const targetPoste = targetCell.dataset.poste;
    const targetSeat = Number(targetCell.dataset.seat || 1);

    if (targetMat && targetMat !== sourceMat) {
      const s2 = allStudents.find((s) => s.matricule === targetMat);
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
    } else if (!targetMat && targetPoste) {
      s1.poste = targetPoste;
      s1.seat = targetSeat;
      this.setTpDirty(true);
      this.renderTpRoomGrid();
      this.showToast(`${s1.nom} déplacé vers ${targetPoste}. Cliquez sur « Enregistrer / Actualiser » (2412) pour fixer.`);
    }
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

    let touchSourceMat = null;
    let touchSourceEl = null;
    let touchMoved = false;

    document.querySelectorAll(".py-tp-student-cell").forEach((cell) => {
      const mat = cell.dataset.mat;

      // Support Souris (HTML5 Drag & Drop)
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
        this._applyTpMoveOrSwap(allStudents, sourceMat, cell);
      });

      // Support Tactile Tablette (Touch Events)
      cell.addEventListener("touchstart", (e) => {
        if (!mat) return;
        touchSourceMat = mat;
        touchSourceEl = cell;
        touchMoved = false;
        cell.classList.add("is-swap-selected");
      }, { passive: true });

      cell.addEventListener("touchmove", (e) => {
        if (!touchSourceMat) return;
        touchMoved = true;
        if (e.cancelable) e.preventDefault();
        const touch = e.touches[0];
        document.querySelectorAll(".py-tp-student-cell.drag-over").forEach((el) => el.classList.remove("drag-over"));
        const elemUnder = document.elementFromPoint(touch.clientX, touch.clientY);
        const targetCell = elemUnder ? elemUnder.closest(".py-tp-student-cell") : null;
        if (targetCell && targetCell !== touchSourceEl) {
          targetCell.classList.add("drag-over");
        }
      }, { passive: false });

      cell.addEventListener("touchend", (e) => {
        if (!touchSourceMat) return;
        const srcMat = touchSourceMat;
        touchSourceMat = null;
        if (touchSourceEl) touchSourceEl.classList.remove("is-swap-selected");
        document.querySelectorAll(".py-tp-student-cell.drag-over").forEach((el) => el.classList.remove("drag-over"));

        if (!touchMoved) return;
        const touch = e.changedTouches[0];
        const elemUnder = document.elementFromPoint(touch.clientX, touch.clientY);
        const targetCell = elemUnder ? elemUnder.closest(".py-tp-student-cell") : null;
        if (targetCell && targetCell !== cell) {
          this._applyTpMoveOrSwap(allStudents, srcMat, targetCell);
        }
      });

      // Clic simple / Mode permutation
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
      topStu = assigned.find((s) => Number(s.seat) === 1) || assigned[0] || null;
      botStu = assigned.find((s) => Number(s.seat) === 2 && s !== topStu) || (assigned.length > 1 ? assigned[1] : null);
    } else if (grp === "G2") {
      botStu = assigned.find((s) => Number(s.seat) === 2) || assigned[0] || null;
      topStu = assigned.find((s) => Number(s.seat) === 1 && s !== botStu) || (assigned.length > 1 ? assigned[1] : null);
    } else {
      topStu = assigned.find((s) => Number(s.seat) === 1) || assigned[0] || null;
      botStu = assigned.find((s) => Number(s.seat) === 2 && s !== topStu) || assigned[1] || null;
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

  _getStudentMoyenneForMode(student, semMode) {
    if (semMode === "ALL") {
      const m1 = DataStore.computeMoyenne(student.notes?.S1, student.bonus);
      const m2 = DataStore.computeMoyenne(student.notes?.S2, student.bonus);
      if (m1 !== null && m2 !== null) return +((m1 + m2) / 2).toFixed(2);
      return m1 !== null ? m1 : m2;
    }
    return DataStore.computeMoyenne(student.notes?.[semMode], student.bonus);
  }

  renderGeneralStats() {
    const semMode = document.querySelector('input[name="stats-gen-sem"]:checked')?.value || "S1";
    const classes = this.appConfigService.getConfig().classes || [];
    const toutesMoyennes = [];
    let totalAbsences = 0;
    const lignesSynthese = [];

    classes.forEach((cls) => {
      const students = this.store.getClassStudents(cls);
      const moys = students
        .map((s) => this._getStudentMoyenneForMode(s, semMode))
        .filter((m) => m !== null);
      const absCls = students.reduce((acc, s) => acc + (s.absences || []).length, 0);

      toutesMoyennes.push(...moys);
      totalAbsences += absCls;

      const moyC = moys.length ? (moys.reduce((a, b) => a + b, 0) / moys.length).toFixed(2) : "0.00";
      const admisC = moys.filter((m) => m >= 10).length;
      const tauxC = moys.length ? ((admisC / moys.length) * 100).toFixed(1) : "0.0";

      lignesSynthese.push(
        `• ${cls} (${moys.length}/${students.length} évalués) : Moyenne = ${moyC}/20 | Réussite = ${tauxC}% | Absences = ${absCls}`
      );
    });

    const nbEleves = toutesMoyennes.length;
    const moyMax = nbEleves ? Math.max(...toutesMoyennes).toFixed(2) : "0.00";
    const moyMin = nbEleves ? Math.min(...toutesMoyennes).toFixed(2) : "0.00";
    const nbSup10 = toutesMoyennes.filter((m) => m >= 10).length;
    const nbInf10 = toutesMoyennes.filter((m) => m < 10).length;
    const moyGlob = nbEleves ? (toutesMoyennes.reduce((a, b) => a + b, 0) / nbEleves).toFixed(2) : "0.00";
    const tauxGlob = nbEleves ? ((nbSup10 / nbEleves) * 100).toFixed(1) : "0.0";

    document.getElementById("gen-total-eleves").textContent = String(nbEleves);
    document.getElementById("gen-moy-max").textContent = moyMax;
    document.getElementById("gen-moy-min").textContent = moyMin;
    document.getElementById("gen-sup-10").textContent = String(nbSup10);
    document.getElementById("gen-inf-10").textContent = String(nbInf10);
    document.getElementById("gen-moy-globale").textContent = `${moyGlob}/20 (${tauxGlob}%)`;

    document.getElementById("gen-synthese-box").textContent =
      `Semestre : ${semMode}  |  Total absences : ${totalAbsences} séance(s)\n` +
      `----------------------------------------------------------------------\n` +
      (lignesSynthese.length ? lignesSynthese.join("\n") : "Aucune classe configurée.");
  }

  renderStudentStats() {
    const cls = document.getElementById("stats-eleve-class-select").value;
    const sem = document.getElementById("stats-eleve-sem-select").value || "S1";
    const query = document.getElementById("stats-eleve-query").value.trim().toLowerCase();

    if (!cls) return;
    const students = this.store.getClassStudents(cls);
    if (!query) {
      this.showToast("Saisissez le numéro (N°), le nom ou le code Massar de l'élève.");
      return;
    }

    const idxFound = students.findIndex(
      (s, i) =>
        String(s.numero || i + 1) === query ||
        String(s.nom || "").toLowerCase().includes(query) ||
        String(s.matricule || "").toLowerCase().includes(query)
    );

    if (idxFound === -1) {
      this.showToast(`Aucun élève trouvé pour « ${query} » dans ${cls}.`);
      return;
    }

    const stu = students[idxFound];
    const numAffiche = stu.numero || idxFound + 1;
    const notesSem = stu.notes?.[sem] || createEmptySemNotes();
    const moyEl = DataStore.computeMoyenne(notesSem, stu.bonus);

    const toutesMoys = students
      .map((s) => DataStore.computeMoyenne(s.notes?.[sem], s.bonus))
      .filter((m) => m !== null)
      .sort((a, b) => b - a);

    const rang = moyEl !== null ? toutesMoys.indexOf(moyEl) + 1 : "-";
    const totalAbs = (stu.absences || []).length;
    const bonusVal = parseFloat(stu.bonus) || 0;
    const decision =
      moyEl === null
        ? "Non évalué"
        : moyEl >= 10
        ? "مقبول / Validé (≥ 10)"
        : "غير مقبول / Non validé (< 10)";

    document.getElementById("el-kpi-identite").textContent = `N°${numAffiche} — ${stu.nom}`;
    document.getElementById("el-kpi-absences").textContent = `${totalAbs} séance(s)`;
    document.getElementById("el-kpi-moyenne").textContent =
      moyEl !== null ? `${moyEl.toFixed(2)} / 20 (Rang ${rang}/${toutesMoys.length})` : `- / 20`;

    const fmtNote = (v) => (v !== "" && v !== undefined && v !== null ? `${v}/20` : "-");

    document.getElementById("el-details-box").textContent =
      `Classe : ${cls}   |   Semestre : ${sem}   |   Massar : ${stu.matricule}\n` +
      `----------------------------------------------------------------------\n` +
      `• C1 : ${fmtNote(notesSem.cc1)}        |  • C2 : ${fmtNote(notesSem.cc2)}\n` +
      `• C3 (TP1) : ${fmtNote(notesSem.cc3)} |  • C4 (TP2) : ${fmtNote(notesSem.cc4)}\n` +
      `• Activités : ${fmtNote(notesSem.activite)} |  • Cahier : ${fmtNote(notesSem.cahier)}\n` +
      `• Bonus : ${bonusVal >= 0 ? "+" : ""}${bonusVal}\n` +
      `----------------------------------------------------------------------\n` +
      `Décision : ${decision}`;

    const datesAbs = stu.absences || [];
    document.getElementById("el-absences-box").textContent =
      `Groupe : ${stu.groupe || "-"}  |  Poste TP : ${ClassesConfigService.formatPosteLabel(stu)}\n\n` +
      `Dates d'absence :\n` +
      (datesAbs.length ? datesAbs.map((d) => `• ${d}`).join("\n") : "Aucune absence enregistrée");
  }

  renderStats() {
    this.renderGeneralStats();

    const cls = document.getElementById("stats-class-select").value;
    const sem = document.getElementById("stats-cls-sem-select")?.value || "S1";
    const students = this.store.getClassStudents(cls);

    const entries = students
      .map((s, idx) => ({
        num: s.numero || idx + 1,
        nom: s.nom,
        absCount: (s.absences || []).length,
        moy: DataStore.computeMoyenne(s.notes?.[sem], s.bonus)
      }))
      .filter((item) => item.moy !== null);

    const moyennes = entries.map((e) => e.moy);

    document.getElementById("stat-effectif").textContent = `${entries.length} / ${students.length}`;
    if (moyennes.length === 0) {
      document.getElementById("stat-moyenne").textContent = "0.00";
      document.getElementById("stat-minmax").textContent = "- / -";
      document.getElementById("stat-taux").textContent = "0%";
      document.getElementById("cls-details-box").textContent = `Aucune note saisie pour ${cls} (${sem}).`;
      document.getElementById("cls-resume-box").textContent = "Admis (≥ 10) : 0\nNon admis (< 10) : 0";
      document.getElementById("stats-distribution-tbody").innerHTML =
        `<tr><td colspan="4" class="empty-row">Aucune note saisie pour ${cls} (${sem}).</td></tr>`;
      return;
    }

    const avg = moyennes.reduce((a, b) => a + b, 0) / moyennes.length;
    const max = Math.max(...moyennes);
    const min = Math.min(...moyennes);
    const passed = moyennes.filter((m) => m >= 10).length;
    const failed = moyennes.length - passed;
    const rate = ((passed / moyennes.length) * 100).toFixed(1);

    document.getElementById("stat-moyenne").textContent = `${avg.toFixed(2)} / 20`;
    document.getElementById("stat-minmax").textContent = `${max.toFixed(2)} / ${min.toFixed(2)}`;
    document.getElementById("stat-taux").textContent = `${rate}%`;

    const totalAbsCls = students.reduce((acc, s) => acc + (s.absences || []).length, 0);
    let plusAbsentStr = "Aucun";
    if (students.length > 0) {
      const topAbsStu = students.reduce(
        (best, s) => ((s.absences || []).length > (best.absences || []).length ? s : best),
        students[0]
      );
      const maxAbs = (topAbsStu.absences || []).length;
      if (maxAbs > 0) plusAbsentStr = `${topAbsStu.nom} (${maxAbs} séance(s))`;
    }

    const top3 = [...entries]
      .sort((a, b) => b.moy - a.moy)
      .slice(0, 3)
      .map((item, i) => `  ${i + 1}. ${item.nom} : ${item.moy.toFixed(2)}/20`);

    document.getElementById("cls-details-box").textContent =
      `Total absences : ${totalAbsCls} séance(s) | Plus absent : ${plusAbsentStr}\n` +
      `----------------------------------------------------------------------\n` +
      `Top 3 (${cls} — ${sem}) :\n${top3.join("\n")}`;

    document.getElementById("cls-resume-box").textContent =
      `Classe : ${cls} (${sem})\n` +
      `• Moyenne ≥ 10 : ${passed} élève(s) (${rate}%)\n` +
      `• Moyenne < 10 : ${failed} élève(s)`;

    const tranches = [
      { label: "18.00 – 20.00 (Excellent)", count: moyennes.filter((m) => m >= 18).length },
      { label: "16.00 – 17.99 (Très bien)", count: moyennes.filter((m) => m >= 16 && m < 18).length },
      { label: "14.00 – 15.99 (Bien)", count: moyennes.filter((m) => m >= 14 && m < 16).length },
      { label: "12.00 – 13.99 (Assez bien)", count: moyennes.filter((m) => m >= 12 && m < 14).length },
      { label: "10.00 – 11.99 (Passable)", count: moyennes.filter((m) => m >= 10 && m < 12).length },
      { label: "< 10.00 (Insuffisant)", count: moyennes.filter((m) => m < 10).length }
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

  exportStatsBilanXlsx() {
    if (typeof XLSX === "undefined") {
      this.showToast("Bibliothèque Excel indisponible.");
      return;
    }
    const sem = document.getElementById("stats-cls-sem-select")?.value || "S1";
    const classes = this.appConfigService.getConfig().classes || [];
    const lignes = classes.map((cls) => {
      const students = this.store.getClassStudents(cls);
      const moys = students
        .map((s) => DataStore.computeMoyenne(s.notes?.[sem], s.bonus))
        .filter((m) => m !== null);
      const eff = moys.length;
      const moyC = eff ? +(moys.reduce((a, b) => a + b, 0) / eff).toFixed(2) : 0;
      const admis = moys.filter((m) => m >= 10).length;
      const taux = eff ? +((admis / eff) * 100).toFixed(1) : 0;
      const absTot = students.reduce((acc, s) => acc + (s.absences || []).length, 0);

      return {
        Classe: cls,
        Semestre: sem,
        Effectif_Evalue: eff,
        Effectif_Total: students.length,
        Moyenne_Classe: moyC,
        Admis_Sup_10: admis,
        Non_Admis_Inf_10: eff - admis,
        Taux_Reussite_Pct: taux,
        Note_Max: eff ? Math.max(...moys) : 0,
        Note_Min: eff ? Math.min(...moys) : 0,
        Total_Absences: absTot
      };
    });

    const wb = XLSX.utils.book_new();
    const ws = XLSX.utils.json_to_sheet(lignes);
    XLSX.utils.book_append_sheet(wb, ws, `Statistiques_${sem}`);
    const today = new Date().toISOString().slice(0, 10).replace(/-/g, "");
    XLSX.writeFile(wb, `Statistiques_Classes_${sem}_${today}.xlsx`);
    this.showToast("Bilan statistique Excel exporté.");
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

/* ==================== SÉLECTEUR & ÉDITEUR QUIZ (TAB AUTO-ÉVALUATION UNIQUEMENT) ==================== */
(function initQuizSelectorInTabOnly() {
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

  const cacheQuestions = {};
  let selectedPath = QUIZ_MODULES[0].path;
  let selectedLabel = QUIZ_MODULES[0].label;

  function cloneQuestions(list) {
    return (list || []).map((q, idx) => ({
      id: q.id || `q${idx + 1}`,
      text: String(q.text ?? ""),
      type: q.type || "choix_multiple",
      options: Array.isArray(q.options) ? [...q.options] : [],
      source: q.source || selectedPath
    }));
  }

  function fallbackQuestions(label) {
    return [
      { id: "q1", text: `${label} - Question 1`, type: "choix_multiple", options: [], source: "fallback" },
      { id: "q2", text: `${label} - Question 2`, type: "cliquer_glisser", options: [], source: "fallback" },
      { id: "q3", text: `${label} - Question 3`, type: "table_correspondance", options: [], source: "fallback" }
    ];
  }

  function cleanText(raw) {
    return String(raw || "")
      .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, "$1")
      .replace(/<[^>]+>/g, " ")
      .replace(/&nbsp;/gi, " ")
      .replace(/&amp;/gi, "&")
      .replace(/&lt;/gi, "<")
      .replace(/&gt;/gi, ">")
      .replace(/&quot;/gi, '"')
      .replace(/&#39;/gi, "'")
      .replace(/\s+/g, " ")
      .trim();
  }

  function detectTypeFromContent(hint, text) {
    const low = `${hint || ""} ${text || ""}`.toLowerCase();
    if (low.includes("drag") || low.includes("glisser") || low.includes("drop") || low.includes("dnd")) {
      return "cliquer_glisser";
    }
    if (low.includes("table") || low.includes("correspond") || low.includes("match")) {
      return "table_correspondance";
    }
    return "choix_multiple";
  }

  function parseXmlQuizDocument(xmlText, sourceUrl) {
    const out = [];
    const seen = new Set();
    try {
      const parser = new DOMParser();
      const xmlDoc = parser.parseFromString(xmlText, "text/xml");
      if (xmlDoc.querySelector("parsererror")) return out;

      const qNodes = Array.from(
        xmlDoc.querySelectorAll("question, item, slide, page, exercice, quizItem, step, problem")
      );

      for (const node of qNodes) {
        const titleEl = node.querySelector(
          "title, text, enonce, intitule, stem, prompt, label, header, qtext"
        );
        const rawCandidate = titleEl ? titleEl.textContent : node.getAttribute("title") || node.getAttribute("question") || "";
        const txt = cleanText(rawCandidate);
        if (!txt || txt.length < 4 || seen.has(txt)) continue;
        seen.add(txt);

        const options = Array.from(
          node.querySelectorAll("choice, option, answer, reponse, item, row, target")
        )
          .map((el) => cleanText(el.textContent))
          .filter((t) => t && t !== txt);

        const typeHint =
          node.getAttribute("type") ||
          node.getAttribute("kind") ||
          node.tagName ||
          "";

        out.push({
          id: node.getAttribute("id") || `q${out.length + 1}`,
          text: txt,
          type: detectTypeFromContent(typeHint, txt),
          options,
          source: sourceUrl
        });
      }

      if (out.length === 0) {
        const textNodes = Array.from(xmlDoc.querySelectorAll("text, t, p, span, label"));
        const combined = [];
        for (const tn of textNodes) {
          const val = cleanText(tn.textContent);
          if (val.length >= 5 && !seen.has(val)) {
            seen.add(val);
            combined.push(val);
          }
        }
        const questionLike = combined.filter(
          (line) =>
            line.includes("?") ||
            /^(?:q(?:uestion)?\s*\d+|ex(?:ercice)?\s*\d+|\d+[\).\s:-])/i.test(line)
        );
        const chosen = questionLike.length > 0 ? questionLike : combined.slice(0, 15);
        chosen.forEach((line, idx) => {
          out.push({
            id: `q${idx + 1}`,
            text: line,
            type: detectTypeFromContent("", line),
            options: [],
            source: sourceUrl
          });
        });
      }
    } catch (_) {}
    return out;
  }

  function parseJsOrJsonQuiz(rawText, sourceUrl) {
    const out = [];
    const seen = new Set();

    try {
      const cleaned = rawText
        .trim()
        .replace(/^\s*(?:export\s+)?(?:const|let|var)\s+[a-zA-Z0-9_$]+\s*=\s*/, "")
        .replace(/;\s*$/, "");
      const parsed = JSON.parse(cleaned);
      const arr = Array.isArray(parsed)
        ? parsed
        : parsed && typeof parsed === "object"
        ? parsed.questions || parsed.quiz || parsed.items || parsed.data || []
        : [];

      if (Array.isArray(arr)) {
        arr.forEach((item, idx) => {
          const txt = cleanText(
            typeof item === "string"
              ? item
              : item && (item.question || item.text || item.intitule || item.enonce || item.title || item.q)
          );
          if (!txt || seen.has(txt)) return;
          seen.add(txt);
          const opts = Array.isArray(item && (item.options || item.choices || item.reponses))
            ? (item.options || item.choices || item.reponses).map((o) => cleanText(typeof o === "string" ? o : o.text || o.label || ""))
            : [];
          out.push({
            id: String((item && item.id) || `q${idx + 1}`),
            text: txt,
            type: detectTypeFromContent(item && (item.type || item.kind), txt),
            options: opts.filter(Boolean),
            source: sourceUrl
          });
        });
        if (out.length > 0) return out;
      }
    } catch (_) {}

    const propRx = /(?:question|text|intitule|enonce|title|prompt|q)\s*:\s*["'`]([^"'`\r\n]{4,350})["'`]/gi;
    let m;
    while ((m = propRx.exec(rawText)) !== null) {
      const txt = cleanText(m[1]);
      if (!txt || seen.has(txt)) continue;
      seen.add(txt);
      out.push({
        id: `q${out.length + 1}`,
        text: txt,
        type: detectTypeFromContent("", txt),
        options: [],
        source: sourceUrl
      });
    }

    const xmlEmbeddedRx = /<question[\s\S]*?<\/question>|<item[\s\S]*?<\/item>/gi;
    let xm;
    while ((xm = xmlEmbeddedRx.exec(rawText)) !== null) {
      const sub = parseXmlQuizDocument(`<root>${xm[0]}</root>`, sourceUrl);
      sub.forEach((q) => {
        if (!seen.has(q.text)) {
          seen.add(q.text);
          q.id = `q${out.length + 1}`;
          out.push(q);
        }
      });
    }

    return out;
  }

  function parseHtmlQuiz(htmlText, sourceUrl) {
    const doc = new DOMParser().parseFromString(htmlText, "text/html");
    const out = [];
    const seen = new Set();

    const selectors = [
      "[data-question]",
      ".question-card",
      ".question-box",
      ".question-item",
      ".quiz-question",
      ".question",
      "fieldset"
    ];

    for (const sel of selectors) {
      const blocks = Array.from(doc.querySelectorAll(sel));
      for (const blk of blocks) {
        const heading = blk.querySelector("legend, .question-title, .question-text, .enonce, h2, h3, h4, p");
        const txt = cleanText(
          (blk.dataset && blk.dataset.question) || (heading ? heading.textContent : blk.textContent)
        );
        if (!txt || txt.length < 4 || seen.has(txt)) continue;
        seen.add(txt);
        const opts = Array.from(blk.querySelectorAll("label, li, .option, .choice"))
          .map((o) => cleanText(o.textContent))
          .filter(Boolean);
        out.push({
          id: blk.id || `q${out.length + 1}`,
          text: txt,
          type: detectTypeFromContent(blk.className, txt),
          options: opts,
          source: sourceUrl
        });
      }
      if (out.length > 0) return out;
    }

    Array.from(doc.querySelectorAll("h1, h2, h3, h4, p, li, label")).forEach((node) => {
      const txt = cleanText(node.textContent);
      if (
        (txt.includes("?") || /^(?:q(?:uestion)?\s*\d+|ex(?:ercice)?\s*\d+|\d+[\).\s:-])/i.test(txt)) &&
        !seen.has(txt)
      ) {
        seen.add(txt);
        out.push({
          id: `q${out.length + 1}`,
          text: txt,
          type: detectTypeFromContent("", txt),
          options: [],
          source: sourceUrl
        });
      }
    });

    return out;
  }

  async function tryFetchText(url) {
    try {
      const res = await fetch(url, { cache: "no-store" });
      if (!res.ok) return null;
      const txt = await res.text();
      return txt && txt.trim() ? txt : null;
    } catch (_) {
      return null;
    }
  }

  async function discoverAndParseModuleFiles(mod) {
    const folder = mod.folder;
    const collected = [];
    const seen = new Set();

    function mergeParsed(items) {
      for (const item of items) {
        if (!item.text || seen.has(item.text)) continue;
        seen.add(item.text);
        collected.push({
          ...item,
          id: `q${collected.length + 1}`
        });
      }
    }

    // 1. Explorer data/*.xml (page1.xml .. page25.xml + quiz.xml / data.xml)
    const xmlCandidates = [
      `${folder}/data/quiz.xml`,
      `${folder}/data/data.xml`,
      `${folder}/data/questions.xml`,
      `${folder}/quiz.xml`
    ];
    for (let i = 1; i <= 25; i++) {
      xmlCandidates.push(`${folder}/data/page${i}.xml`);
    }

    let consecutive404 = 0;
    for (const xmlUrl of xmlCandidates) {
      const xmlTxt = await tryFetchText(xmlUrl);
      if (!xmlTxt) {
        if (xmlUrl.includes("/data/page")) {
          consecutive404++;
          if (consecutive404 >= 3 && collected.length > 0) break;
        }
        continue;
      }
      consecutive404 = 0;
      mergeParsed(parseXmlQuizDocument(xmlTxt, xmlUrl));
    }
    if (collected.length > 0) return collected;

    // 2. Explorer les fichiers JS / JSON du module
    const jsJsonCandidates = [
      `${folder}/questions.json`,
      `${folder}/quiz.json`,
      `${folder}/data.json`,
      `${folder}/js/questions.js`,
      `${folder}/js/quiz.js`,
      `${folder}/js/data.js`,
      `${folder}/js/page.js`,
      `${folder}/questions.js`,
      `${folder}/quiz.js`
    ];

    for (const url of jsJsonCandidates) {
      const txt = await tryFetchText(url);
      if (!txt) continue;
      mergeParsed(parseJsOrJsonQuiz(txt, url));
      if (collected.length > 0) return collected;
    }

    // 3. Lire index.html + scripts référencés dans index.html
    const htmlTxt = await tryFetchText(mod.path);
    if (htmlTxt) {
      const doc = new DOMParser().parseFromString(htmlTxt, "text/html");
      const scriptSrcs = Array.from(doc.querySelectorAll("script[src]"))
        .map((s) => s.getAttribute("src"))
        .filter((src) => src && !/^https?:\/\//i.test(src));

      for (const relSrc of scriptSrcs) {
        const cleanRel = relSrc.replace(/^\.?\//, "");
        const scriptUrl = `${folder}/${cleanRel}`;
        const sTxt = await tryFetchText(scriptUrl);
        if (sTxt) {
          mergeParsed(parseJsOrJsonQuiz(sTxt, scriptUrl));
        }
      }
      if (collected.length > 0) return collected;

      mergeParsed(parseHtmlQuiz(htmlTxt, mod.path));
      if (collected.length > 0) return collected;
    }

    return fallbackQuestions(mod.label);
  }

  async function fetchModuleQuestions(mod) {
    if (cacheQuestions[mod.path] && cacheQuestions[mod.path].length > 0) {
      return cacheQuestions[mod.path];
    }
    const questions = await discoverAndParseModuleFiles(mod);
    cacheQuestions[mod.path] = questions;
    return questions;
  }

  function syncEditedQuestionToStore(box) {
    const qSel = box.querySelector("#questionListSelect");
    const typeSel = box.querySelector("#questionTypeSelect");
    const txtInp = box.querySelector("#questionTextInput");
    if (!qSel || !typeSel || !txtInp) return null;

    const list = cacheQuestions[selectedPath] || [];
    const found = list.find((q) => String(q.id) === String(qSel.value));
    if (!found) return null;

    found.text = txtInp.value;
    found.type = typeSel.value;

    const opt = qSel.options[qSel.selectedIndex];
    if (opt) {
      opt.textContent = `${qSel.selectedIndex + 1}. ${found.text}`;
    }
    return found;
  }

  function ensureBoxInQuizAdminTab() {
    const tabSection = document.getElementById("tab-quiz-admin");
    if (!tabSection) return null;

    let box = document.getElementById("quiz-admin-selector-box");
    if (box) {
      if (box.parentNode !== tabSection) tabSection.appendChild(box);
      return box;
    }

    box = document.createElement("div");
    box.id = "quiz-admin-selector-box";
    box.className = "card";
    box.style.marginTop = "14px";
    box.innerHTML = `
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-bottom:10px;">
        <label for="quizTargetSelect" style="font-weight:700;">Quiz à gérer :</label>
        <select id="quizTargetSelect" class="ctk-select" style="min-width:220px;"></select>
        <button type="button" id="btnModifierModule1" class="btn-primary">Modifier</button>
      </div>

      <div id="quizQuestionsEditorBox" style="display:none;padding-top:12px;border-top:1px dashed #cbd5e1;">
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-bottom:10px;">
          <label for="questionListSelect" style="font-weight:700;">Question :</label>
          <select id="questionListSelect" class="ctk-select" style="min-width:260px;max-width:520px;"></select>

          <label for="questionTypeSelect" style="font-weight:700;">Type de question :</label>
          <select id="questionTypeSelect" class="ctk-select"></select>
        </div>

        <div style="margin-bottom:10px;">
          <input type="text" id="questionTextInput" class="ctk-input" placeholder="Texte de la question sélectionnée..." style="width:100%;" />
        </div>

        <div id="questionOptionsPreview" style="margin-bottom:10px;font-size:0.85rem;color:#475569;"></div>

        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;">
          <button type="button" id="btnApplyExportQuiz" class="btn-secondary">Appliquer &amp; Exporter</button>
          <span id="quizEditorStatus" style="font-size:0.85rem;color:#334155;"></span>
        </div>
      </div>
    `;

    const quizSel = box.querySelector("#quizTargetSelect");
    QUIZ_MODULES.forEach((m) => {
      const opt = document.createElement("option");
      opt.value = m.path;
      opt.textContent = m.label;
      quizSel.appendChild(opt);
    });

    const typeSel = box.querySelector("#questionTypeSelect");
    QUESTION_TYPES.forEach((t) => {
      const opt = document.createElement("option");
      opt.value = t.value;
      opt.textContent = t.label;
      typeSel.appendChild(opt);
    });

    const lienInput = document.getElementById("qa-lien-quiz");
    if (lienInput && lienInput.value) {
      const matched = QUIZ_MODULES.find((m) => m.path === lienInput.value.trim());
      if (matched) quizSel.value = matched.path;
    }

    function renderQuestionDetails(q) {
      const optsBox = box.querySelector("#questionOptionsPreview");
      if (!optsBox) return;
      if (q && Array.isArray(q.options) && q.options.length > 0) {
        optsBox.textContent = `Choix / éléments (${q.options.length}) : ${q.options.join(" | ")}`;
      } else {
        optsBox.textContent = "";
      }
    }

    async function loadAndShowQuestions(openEditor) {
      const mod = QUIZ_MODULES.find((m) => m.path === quizSel.value) || QUIZ_MODULES[0];
      selectedPath = mod.path;
      selectedLabel = mod.label;
      window.activeQuizFile = mod.path;
      if (lienInput) lienInput.value = mod.path;

      const statusEl = box.querySelector("#quizEditorStatus");
      const editorPanel = box.querySelector("#quizQuestionsEditorBox");
      if (openEditor) editorPanel.style.display = "block";
      if (statusEl) statusEl.textContent = `Lecture des fichiers de ${mod.label}...`;

      const list = await fetchModuleQuestions(mod);
      const qSel = box.querySelector("#questionListSelect");
      const txtInp = box.querySelector("#questionTextInput");

      qSel.innerHTML = "";
      list.forEach((q, idx) => {
        const opt = document.createElement("option");
        opt.value = q.id;
        opt.textContent = `${idx + 1}. ${q.text}`;
        qSel.appendChild(opt);
      });

      if (list.length > 0) {
        qSel.value = list[0].id;
        const validType = QUESTION_TYPES.some((t) => t.value === list[0].type)
          ? list[0].type
          : "choix_multiple";
        typeSel.value = validType;
        txtInp.value = list[0].text;
        renderQuestionDetails(list[0]);
      }

      const srcInfo = list[0] && list[0].source ? ` (source : ${list[0].source})` : "";
      if (statusEl) {
        statusEl.textContent = `${list.length} question(s) chargée(s) — ${mod.label}${srcInfo}.`;
      }
    }

    quizSel.addEventListener("change", () => {
      loadAndShowQuestions(true);
    });

    box.querySelector("#btnModifierModule1").addEventListener("click", () => {
      loadAndShowQuestions(true);
    });

    box.querySelector("#questionListSelect").addEventListener("change", (e) => {
      const list = cacheQuestions[selectedPath] || [];
      const found = list.find((q) => String(q.id) === String(e.target.value));
      if (found) {
        const validType = QUESTION_TYPES.some((t) => t.value === found.type)
          ? found.type
          : "choix_multiple";
        typeSel.value = validType;
        box.querySelector("#questionTextInput").value = found.text;
        renderQuestionDetails(found);
      }
    });

    typeSel.addEventListener("change", () => {
      syncEditedQuestionToStore(box);
    });

    box.querySelector("#questionTextInput").addEventListener("input", () => {
      syncEditedQuestionToStore(box);
    });

    box.querySelector("#btnApplyExportQuiz").addEventListener("click", () => {
      const editedItem = syncEditedQuestionToStore(box);
      const currentList = cloneQuestions(cacheQuestions[selectedPath] || []);

      window.updatedQuizQuestions = {
        module: selectedLabel,
        path: selectedPath,
        updatedAt: new Date().toISOString(),
        questions: currentList
      };

      const blob = new Blob([JSON.stringify(window.updatedQuizQuestions, null, 2)], {
        type: "application/json;charset=utf-8"
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `quiz_${selectedLabel.toLowerCase().replace(/[^a-z0-9]+/gi, "_")}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);

      const statusEl = box.querySelector("#quizEditorStatus");
      if (statusEl) {
        const qLabel = editedItem ? `"${editedItem.text.slice(0, 45)}"` : selectedLabel;
        statusEl.textContent = `Modifié : ${qLabel} (${currentList.length} question(s)).`;
      }
    });

    tabSection.appendChild(box);
    return box;
  }

  document.addEventListener("DOMContentLoaded", () => {
    ensureBoxInQuizAdminTab();
  });

  document.addEventListener("click", (e) => {
    const navBtn =
      e.target && e.target.closest ? e.target.closest('.nav-btn[data-tab="quiz-admin"]') : null;
    if (navBtn) {
      ensureBoxInQuizAdminTab();
    }
  });
})();


// حفظ أو تحديث سؤال في جدول quiz_questions داخل Supabase
async function sauvegarderQuestionSupabase(questionData) {
  const client = window.supabaseClient || window.supabase;
  if (!client || typeof client.from !== "function") {
    console.warn("عميل Supabase غير مهيأ بعد.");
    return null;
  }

  const payload = {
    module_path: questionData.module_path,
    module_label: questionData.module_label || questionData.module_path,
    question_id: String(questionData.question_id),
    order_index: Number(questionData.order_index || 0),
    question_type: questionData.question_type || "qcm",
    question_text: questionData.question_text || "",
    media_url: questionData.media_url || null,
    options_json: questionData.options_json || [],
    interaction_config: questionData.interaction_config || {},
    correct_answer_json: questionData.correct_answer_json || {},
    explanation: questionData.explanation || null,
    points: Number(questionData.points ?? 1),
    is_active: questionData.is_active !== false,
    updated_at: new Date().toISOString()
  };

  const { data, error } = await client
    .from("quiz_questions")
    .upsert([payload], { onConflict: "module_path,question_id" })
    .select();

  if (error) {
    console.error("خطأ أثناء الحفظ في Supabase:", error);
    return null;
  }

  console.log("تم حفظ السؤال في Supabase بنجاح:", data);
  return data;
}


// جلب الأسئلة المعدلة من Supabase لـ module_path محدد
async function chargerQuestionsDepuisSupabase(modulePath) {
  const client = window.supabaseClient || window.supabase;
  if (!client || typeof client.from !== "function" || !modulePath) {
    return null;
  }

  try {
    const { data, error } = await client
      .from("quiz_questions")
      .select("*")
      .eq("module_path", modulePath)
      .eq("is_active", true)
      .order("order_index", { ascending: true });

    if (error) {
      console.warn("تعذر جلب الأسئلة من Supabase:", error);
      return null;
    }

    if (!Array.isArray(data) || data.length === 0) {
      return null;
    }

    return data.map((row) => ({
      id: row.question_id,
      question_id: row.question_id,
      type: row.question_type || "qcm",
      question_type: row.question_type || "qcm",
      question: row.question_text || "",
      question_text: row.question_text || "",
      media_url: row.media_url || null,
      options: Array.isArray(row.options_json) ? row.options_json : [],
      options_json: Array.isArray(row.options_json) ? row.options_json : [],
      interaction_config: row.interaction_config || {},
      correct_answer: row.correct_answer_json || {},
      correct_answer_json: row.correct_answer_json || {},
      explanation: row.explanation || "",
      points: Number(row.points ?? 1)
    }));
  } catch (err) {
    console.warn("خطأ غير متوقع أثناء قراءة Supabase:", err);
    return null;
  }
}


// حفظ الأسئلة في Supabase + توفير نسخة JSON محلية للتعديل أو الاحتياط
async function enregistrerQuestionSupabaseEtLocal(questionData, filename = "questions_backup.json") {
  const client = window.supabaseClient || window.supabase;
  let supabaseOk = false;

  if (client && typeof client.from === "function" && questionData) {
    const payload = {
      module_path: questionData.module_path || window.currentModulePath || "default",
      module_label: questionData.module_label || questionData.module_path || "Module",
      question_id: String(questionData.question_id ?? questionData.id ?? Date.now()),
      order_index: Number(questionData.order_index ?? 0),
      question_type: questionData.question_type || questionData.type || "qcm",
      question_text: questionData.question_text || questionData.question || "",
      media_url: questionData.media_url || null,
      options_json: questionData.options_json || questionData.options || [],
      interaction_config: questionData.interaction_config || {},
      correct_answer_json: questionData.correct_answer_json || questionData.correct_answer || {},
      explanation: questionData.explanation || null,
      points: Number(questionData.points ?? 1),
      is_active: questionData.is_active !== false,
      updated_at: new Date().toISOString()
    };

    const { error } = await client
      .from("quiz_questions")
      .upsert([payload], { onConflict: "module_path,question_id" });

    if (error) {
      console.error("خطأ أثناء الحفظ في Supabase:", error);
    } else {
      supabaseOk = true;
      console.log("تم الحفظ في Supabase بنجاح.");
    }
  }

  // حفظ نسخة محلية في localStorage لتسهيل التعديل الفوري في الواجهة
  try {
    const key = "local_quiz_questions_" + (questionData?.module_path || window.currentModulePath || "default");
    const existing = JSON.parse(localStorage.getItem(key) || "[]");
    const idx = existing.findIndex(
      (item) => String(item.question_id ?? item.id) === String(questionData.question_id ?? questionData.id)
    );
    if (idx >= 0) {
      existing[idx] = questionData;
    } else {
      existing.push(questionData);
    }
    localStorage.setItem(key, JSON.stringify(existing, null, 2));
  } catch (e) {
    console.warn("تعذر الحفظ في localStorage:", e);
  }

  return supabaseOk;
}

// دالة مساعدة لتنزيل ملف JSON محلي عند الحاجة للتعديل اليدوي
function exporterJsonLocal(dataObj, filename = "questions_export.json") {
  const blob = new Blob([JSON.stringify(dataObj, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}


// --- بداية الربط الهجين مع Supabase والنسخة المحلية ---
function getActiveQuizModulePath(explicitPath) {
  if (explicitPath) return explicitPath;
  const activeSelect = document.querySelector("#moduleSelect, #quizModuleSelect, [data-module-path]");
  if (activeSelect) {
    return activeSelect.value || activeSelect.getAttribute("data-module-path") || window.currentModulePath || null;
  }
  return window.currentModulePath || null;
}

async function chargerQuestionsAvecFallback(modulePath, fallbackFn) {
  const targetModule = getActiveQuizModulePath(modulePath);
  const client = window.supabaseClient || window.supabase;

  if (client && typeof client.from === "function" && targetModule) {
    try {
      const { data, error } = await client
        .from("quiz_questions")
        .select("*")
        .eq("module_path", targetModule)
        .eq("is_active", true)
        .order("order_index", { ascending: true });

      if (!error && Array.isArray(data) && data.length > 0) {
        return data.map((row) => ({
          id: row.question_id,
          question_id: row.question_id,
          module_path: row.module_path,
          order_index: Number(row.order_index ?? 0),
          type: row.question_type || "qcm",
          question_type: row.question_type || "qcm",
          question: row.question_text || "",
          question_text: row.question_text || "",
          media_url: row.media_url || null,
          options: Array.isArray(row.options_json) ? row.options_json : [],
          options_json: Array.isArray(row.options_json) ? row.options_json : [],
          interaction_config: row.interaction_config || {},
          correct_answer: row.correct_answer_json || {},
          correct_answer_json: row.correct_answer_json || {},
          explanation: row.explanation || "",
          points: Number(row.points ?? 1),
          source: "supabase"
        }));
      }
    } catch (err) {
      console.warn("تعذر القراءة من Supabase، سيتم الرجوع للملف المحلي:", err);
    }
  }

  if (typeof fallbackFn === "function") {
    return await fallbackFn(targetModule);
  }
  return [];
}

async function enregistrerQuestionSupabaseEtLocal(questionData, exportJsonFile = false) {
  const targetModule = getActiveQuizModulePath(questionData?.module_path);
  const client = window.supabaseClient || window.supabase;

  const normalized = {
    module_path: targetModule || "default",
    module_label: questionData?.module_label || targetModule || "Module",
    question_id: String(questionData?.question_id ?? questionData?.id ?? Date.now()),
    order_index: Number(questionData?.order_index ?? 0),
    question_type: questionData?.question_type || questionData?.type || "qcm",
    question_text: questionData?.question_text || questionData?.question || "",
    media_url: questionData?.media_url || null,
    options_json: questionData?.options_json || questionData?.options || [],
    interaction_config: questionData?.interaction_config || {},
    correct_answer_json: questionData?.correct_answer_json || questionData?.correct_answer || {},
    explanation: questionData?.explanation || null,
    points: Number(questionData?.points ?? 1),
    is_active: questionData?.is_active !== false,
    updated_at: new Date().toISOString()
  };

  let savedToSupabase = false;
  if (client && typeof client.from === "function") {
    const { error } = await client
      .from("quiz_questions")
      .upsert([normalized], { onConflict: "module_path,question_id" });

    if (!error) {
      savedToSupabase = true;
    } else {
      console.error("خطأ أثناء الحفظ في Supabase:", error);
    }
  }

  try {
    const storageKey = "local_quiz_questions_" + normalized.module_path;
    const currentList = JSON.parse(localStorage.getItem(storageKey) || "[]");
    const idx = currentList.findIndex(
      (item) => String(item.question_id ?? item.id) === normalized.question_id
    );
    if (idx >= 0) {
      currentList[idx] = normalized;
    } else {
      currentList.push(normalized);
    }
    localStorage.setItem(storageKey, JSON.stringify(currentList, null, 2));

    if (exportJsonFile) {
      const blob = new Blob([JSON.stringify(currentList, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `${normalized.module_path.replace(/[^a-zA-Z0-9_-]/g, "_")}_questions.json`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
    }
  } catch (err) {
    console.warn("تعذر تحديث النسخة المحلية:", err);
  }

  return savedToSupabase;
}
// --- نهاية الربط الهجين مع Supabase والنسخة المحلية ---


// --- Chargement des questions Élève depuis Supabase (quiz_questions) ---
const STUDENT_SB_URL = "https://jvmvzmexysifivrlmqfm.supabase.co";
const STUDENT_SB_KEY = "sb_publishable_dSf-6hXaFtJXB6eOC6EUsQ_uHxbYnB6";
const studentSbClient =
    window.sbClient ||
    (window.supabase && window.supabase.createClient
        ? window.supabase.createClient(STUDENT_SB_URL, STUDENT_SB_KEY)
        : null);

const STUDENT_MODULE_MAP = {
  "Module 1": "Module1",
  "Module1": "Module1",
  "Module 2 - Excel": "Module2/Excel",
  "Module2/Excel": "Module2/Excel",
  "Module 2 - Word": "Module2/Word",
  "Module2/Word": "Module2/Word",
  "Module 2 - Systeme Ex": "Module2/systeme_ex",
  "Module2/systeme_ex": "Module2/systeme_ex"
};

function resolveStudentModulePath(rawModule) {
  const clean = (rawModule || "Module1").trim();
  return STUDENT_MODULE_MAP[clean] || clean;
}

async function fetchStudentQuizFromSupabase(rawModule) {
  if (!studentSbClient) {
    throw new Error("Client Supabase non initialisé sur la page.");
  }
  const modulePath = resolveStudentModulePath(rawModule);
  const { data, error } = await studentSbClient
    .from("quiz_questions")
    .select(
      "id, module_path, module_label, question_id, order_index, question_type, question_text, options_json, correct_answer_json"
    )
    .eq("module_path", modulePath)
    .eq("is_active", true)
    .order("order_index", { ascending: true });

  if (error) {
    throw new Error(error.message);
  }
  return { modulePath, questions: data || [] };
}

function renderStudentQuestionsInContainer(questions, modulePath) {
  const container =
    document.getElementById("studentQuizContainer") ||
    document.getElementById("aperçuEleveContainer") ||
    document.getElementById("apercuEleveContainer") ||
    document.getElementById("quizPreviewArea");

  if (!container) return;
  container.innerHTML = "";

  if (!questions.length) {
    container.innerHTML = `<p>Aucune question disponible dans Supabase pour <strong>${modulePath}</strong>.</p>`;
    return;
  }

  questions.forEach((q, idx) => {
    const card = document.createElement("div");
    card.className = "student-question-card";
    card.style.marginBottom = "14px";
    card.style.padding = "12px";
    card.style.border = "1px solid #cbd5e1";
    card.style.borderRadius = "8px";

    const num = q.order_index || idx + 1;
    const title = document.createElement("p");
    title.innerHTML = `<strong>${num}. ${q.question_text}</strong>`;
    card.appendChild(title);

    const options = Array.isArray(q.options_json) ? q.options_json : [];
    const correctList =
      q.correct_answer_json && Array.isArray(q.correct_answer_json.correct)
        ? q.correct_answer_json.correct
        : [];

    if (options.length > 0) {
      options.forEach((optText, optIdx) => {
        const label = document.createElement("label");
        label.style.display = "block";
        label.style.margin = "4px 0";

        const input = document.createElement("input");
        input.type = "radio";
        input.name = `student_q_${q.id || num}`;
        input.value = optText;
        input.dataset.correct = correctList.includes(optText) ? "1" : "0";
        input.id = `q_${num}_opt_${optIdx}`;

        label.appendChild(input);
        label.appendChild(document.createTextNode(" " + optText));
        card.appendChild(label);
      });
    } else {
      const input = document.createElement("input");
      input.type = "text";
      input.placeholder = "Votre réponse...";
      input.dataset.expected = correctList[0] || "";
      card.appendChild(input);
    }

    container.appendChild(card);
  });
}

async function openStudentPreviewFromSupabase() {
  const linkInput = document.getElementById("quizLinkInput") || document.querySelector('input[value*="www/"]');
  const quizSelect = document.getElementById("quizSelect") || document.getElementById("quizModuleSelect");

  let rawModule = quizSelect ? quizSelect.value : "Module1";
  if (linkInput && linkInput.value) {
    const match = linkInput.value.match(/www\/([^/]+(?:\/[^/]+)?)/i);
    if (match && match[1]) {
      rawModule = match[1];
    }
  }

  try {
    const { modulePath, questions } = await fetchStudentQuizFromSupabase(rawModule);
    window.currentStudentQuestions = questions;
    renderStudentQuestionsInContainer(questions, modulePath);
  } catch (err) {
    alert(`Erreur chargement Élève Supabase : ${err.message}`);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const previewBtn =
    document.getElementById("previewStudentBtn") ||
    document.getElementById("btnApercuEleve") ||
    Array.from(document.querySelectorAll("button")).find((b) =>
      b.textContent.includes("Aperçu page Élève")
    );

  if (previewBtn) {
    previewBtn.addEventListener("click", openStudentPreviewFromSupabase);
  }
});
