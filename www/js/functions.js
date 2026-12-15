class AppConfigService {
  constructor(store) {
    this.store = store;
  }

  getConfig() {
    return this.store.state.config;
  }

  updateConfig(newConfig) {
    this.store.state.config = {
      ...this.store.state.config,
      ...newConfig
    };
    this.store.state.config.classes.forEach((cls) => {
      if (!this.store.state.students[cls]) {
        this.store.state.students[cls] = [];
      }
    });
    this.store.save();
  }
}

class ClassesConfigService {
  constructor(store) {
    this.store = store;
  }

  getClasses() {
    return this.store.state.config.classes;
  }

  getActiveClassesCount() {
    return this.getClasses().filter((c) => (this.store.state.students[c] || []).length > 0).length;
  }

  getTotalStudentsCount() {
    return this.getClasses().reduce((total, c) => total + (this.store.state.students[c] || []).length, 0);
  }

  static formatPosteLabel(stu) {
    if (!stu || !stu.poste) return "-";
    const posSide = Number(stu.seat) === 2 ? "Bas" : "Haut";
    return `${stu.poste} (${posSide})`;
  }

  regrouperPostes(className, groupe) {
    const allStudents = this.store.getClassStudents(className);

    if (groupe === "G1") {
      const odds = allStudents.filter((_, idx) => (idx + 1) % 2 === 1);
      odds.forEach((stu, posIdx) => {
        stu.groupe = "G1";
        stu.poste = `P${posIdx + 1}`;
        stu.seat = 1;
      });
      return odds.length;
    }

    if (groupe === "G2") {
      const evens = allStudents.filter((_, idx) => (idx + 1) % 2 === 0);
      evens.forEach((stu, posIdx) => {
        stu.groupe = "G2";
        stu.poste = `P${posIdx + 1}`;
        stu.seat = 2;
      });
      return evens.length;
    }

    allStudents.forEach((stu, idx) => {
      const num = idx + 1;
      stu.numero = num;
      stu.groupe = num % 2 === 1 ? "G1" : "G2";
      stu.poste = `P${Math.floor(idx / 2) + 1}`;
      stu.seat = (idx % 2) + 1;
    });

    return allStudents.length;
  }
}

class ExcelService {
  constructor(store) {
    this.store = store;
  }

  _parseNoteCell(val) {
    if (val === "" || val === null || val === undefined) return "";
    const num = parseFloat(String(val).replace(",", ".").trim());
    if (Number.isNaN(num) || num < 0 || num > 20) return "";
    return String(num);
  }

  _detectSemesterFromSheet(rows) {
    const semCell = String(rows[10]?.[3] || "").toLowerCase(); // D11
    if (semCell.includes("الثانية") || semCell.includes("2") || semCell.includes("s2")) {
      return "S2";
    }
    return "S1";
  }

  _detectClassFromI9(rows) {
    const rawI9 = String(rows[8]?.[8] || "").trim(); // Cellule I9 (ligne 9, col I)
    if (!rawI9) return "";
    const configured = this.store.state.config.classes || [];
    const norm = (s) => String(s || "").toUpperCase().replace(/[\s_-]+/g, "");
    const exactMatch = configured.find((c) => norm(c) === norm(rawI9));
    return exactMatch || rawI9;
  }

  parseWorkbookFile(file) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = (e) => {
        try {
          const data = new Uint8Array(e.target.result);
          const workbook = XLSX.read(data, { type: "array" });
          const sheetName = workbook.SheetNames.includes("NotesCC")
            ? "NotesCC"
            : workbook.SheetNames[0];
          const worksheet = workbook.Sheets[sheetName];
          const rows = XLSX.utils.sheet_to_json(worksheet, { header: 1, defval: "" });

          const detectedClass = this._detectClassFromI9(rows);
          const semester = this._detectSemesterFromSheet(rows);

          const extracted = [];
          const massarRegex = /^[A-Z]{1,2}\d{7,12}$/i;
          const dateRegex = /^(\d{2}[\/\-]\d{2}[\/\-]\d{4}|\d{4}[\/\-]\d{2}[\/\-]\d{2})$/;

          const isMassarNotesLayout =
            String(rows[15]?.[2] || "").includes("التلميذ") ||
            String(rows[15]?.[6] || "").includes("الأول");

          for (let i = 0; i < rows.length; i++) {
            const row = rows[i].map((cell) => String(cell).trim());
            const massarIdx = row.findIndex((c) => massarRegex.test(c));
            if (massarIdx === -1) continue;

            const matricule = row[massarIdx].toUpperCase();
            let nom = "";
            let date_naiss = "";

            for (let j = 0; j < row.length; j++) {
              if (j === massarIdx) continue;
              const val = row[j];
              if (!val) continue;

              if (dateRegex.test(val)) {
                date_naiss = val;
              } else if (!/^\d+$/.test(val) && val.length > 2) {
                const lower = val.toLowerCase();
                if (
                  ![
                    "nom",
                    "prénom",
                    "prenom",
                    "nom & prénom",
                    "nom et prénom",
                    "massar",
                    "code massar",
                    "sexe",
                    "f",
                    "m",
                    "g",
                    "date naissance"
                  ].includes(lower)
                ) {
                  if (!nom || j > massarIdx) {
                    if (!nom) nom = val;
                  }
                }
              }
            }

            const notesForSem = isMassarNotesLayout
              ? {
                  cc1: this._parseNoteCell(rows[i]?.[6]),
                  cc2: this._parseNoteCell(rows[i]?.[8]),
                  cc3: this._parseNoteCell(rows[i]?.[10]),
                  cc4: this._parseNoteCell(rows[i]?.[12]),
                  activite: this._parseNoteCell(rows[i]?.[14])
                }
              : null;

            const massar_id = /^\d+$/.test(String(rows[i]?.[1] || "").trim())
              ? Number(String(rows[i][1]).trim())
              : "";

            if (matricule && nom) {
              extracted.push({
                massar_id,
                matricule,
                nom,
                date_naiss,
                semester,
                notesForSem
              });
            }
          }

          const meta = {
            row5: rows[4] ? [...rows[4]] : [],
            academie: String(rows[6]?.[3] || "فاس - مكناس").trim(),
            direction: String(rows[6]?.[8] || "إقليم: تازة").trim(),
            etablissement_ar: String(rows[6]?.[14] || "").trim(),
            niveau: String(rows[8]?.[3] || "الجذع المشترك العلمي – خيار فرنسية").trim(),
            prof_ar: String(rows[8]?.[14] || "").trim(),
            matiere_ar: String(rows[10]?.[14] || "المعلوميات").trim(),
            annee: String(rows[12]?.[3] || "").trim()
          };

          resolve({
            fileName: file.name,
            sheetName,
            detectedClass,
            semester,
            meta,
            students: extracted
          });
        } catch (err) {
          reject(err);
        }
      };
      reader.onerror = () => reject(new Error("Impossible de lire le fichier Excel."));
      reader.readAsArrayBuffer(file);
    });
  }

  _applyParsedStudentsToClass(parsed, finalClass, replaceExisting = false) {
    if (!this.store.state.config.classes.includes(finalClass)) {
      this.store.state.config.classes.push(finalClass);
    }

    let existing = this.store.getClassStudents(finalClass);
    if (replaceExisting) {
      existing = [];
      this.store.state.students[finalClass] = existing;
    }

    parsed.students.forEach((item) => {
      let stu = existing.find((s) => s.matricule === item.matricule);
      if (!stu) {
        const num = existing.length + 1;
        stu = {
          numero: num,
          massar_id: item.massar_id || "",
          matricule: item.matricule,
          nom: item.nom,
          date_naiss: item.date_naiss,
          groupe: num % 2 === 1 ? "G1" : "G2",
          poste: `P${Math.floor((num - 1) / 2) + 1}`,
          seat: ((num - 1) % 2) + 1,
          bonus: 0,
          notes: {
            S1: createEmptySemNotes(),
            S2: createEmptySemNotes()
          },
          absences: []
        };
        existing.push(stu);
      } else if (item.date_naiss) {
        stu.date_naiss = item.date_naiss;
      }

      if (item.notesForSem) {
        const semKey = item.semester || "S1";
        stu.notes[semKey] = {
          ...createEmptySemNotes(),
          ...(replaceExisting ? {} : (stu.notes[semKey] || {}))
        };
        Object.entries(item.notesForSem).forEach(([field, val]) => {
          if (val !== "") {
            stu.notes[semKey][field] = val;
            if (field === "cc3") {
              stu.notes[semKey].tp = val;
            }
          }
        });
      }
    });

    if (!this.store.state.massar_meta) this.store.state.massar_meta = {};
    if (parsed.meta) {
      this.store.state.massar_meta[finalClass] = parsed.meta;
    }

    this.store.save();
    return {
      status: "IMPORTED",
      count: parsed.students.length,
      className: finalClass,
      semester: parsed.semester
    };
  }

  async importSingleFile(file, targetClass, useDetectedClassIfPresent = true, conflictResolver = null) {
    const parsed = await this.parseWorkbookFile(file);
    if (parsed.students.length === 0) {
      throw new Error("Aucun élève (Code Massar + Nom) détecté dans ce fichier Excel.");
    }

    const finalClass =
      useDetectedClassIfPresent && parsed.detectedClass
        ? parsed.detectedClass
        : targetClass;

    const currentConfig = this.store.state.config.classes || [];
    const norm = (s) => String(s || "").toUpperCase().replace(/[\s_-]+/g, "");
    const existingMatch = currentConfig.find((c) => norm(c) === norm(finalClass));

    if (!existingMatch) {
      const freeEmptyClass = currentConfig.find(
        (c) => this.store.getClassStudents(c).length === 0
      );
      if (freeEmptyClass) {
        const idx = currentConfig.indexOf(freeEmptyClass);
        if (idx !== -1) {
          currentConfig[idx] = finalClass;
        }
        if (this.store.state.students[freeEmptyClass] !== undefined) {
          delete this.store.state.students[freeEmptyClass];
        }
        return this._applyParsedStudentsToClass(parsed, finalClass, true);
      }
      return this._applyParsedStudentsToClass(parsed, finalClass, false);
    }

    const currentStudents = this.store.getClassStudents(existingMatch);
    if (currentStudents.length === 0) {
      return this._applyParsedStudentsToClass(parsed, existingMatch, false);
    }

    const shouldReplace =
      typeof conflictResolver === "function"
        ? await conflictResolver(existingMatch, currentStudents.length, parsed.students.length)
        : confirm(
            `La classe "${existingMatch}" existe déjà (${currentStudents.length} élève(s)).\n\nCliquez sur OK pour REMPLACER, ou Annuler pour IGNORER.`
          );

    if (!shouldReplace) {
      return {
        status: "IGNORED",
        count: 0,
        className: existingMatch,
        semester: parsed.semester
      };
    }

    return this._applyParsedStudentsToClass(parsed, existingMatch, true);
  }

  async importMultipleFiles(files, conflictResolver = null, selectedClasses = null) {
    const configuredClasses = this.store.state.config.classes || [];
    const norm = (s) => String(s || "").toUpperCase().replace(/[\s_-]+/g, "");
    const selectedSet =
      Array.isArray(selectedClasses) && selectedClasses.length > 0
        ? new Set(selectedClasses.map((c) => norm(c)))
        : null;

    let totalImported = 0;
    let ignoredCount = 0;
    const claimedEmptyClasses = new Set();

    const parsedItems = [];
    for (let i = 0; i < files.length; i++) {
      const file = files[i];
      const parsed = await this.parseWorkbookFile(file);
      if (!parsed.students || parsed.students.length === 0) continue;

      const upperName = norm(file.name);
      const exactOrNameClass =
        (parsed.detectedClass &&
          configuredClasses.find((c) => norm(c) === norm(parsed.detectedClass))) ||
        configuredClasses.find((c) => upperName.includes(norm(c))) ||
        null;

      const candidateClass =
        parsed.detectedClass ||
        exactOrNameClass ||
        (Array.isArray(selectedClasses) && selectedClasses[i % selectedClasses.length]) ||
        configuredClasses[i % configuredClasses.length];

      if (!candidateClass) continue;

      const existsInConfig = configuredClasses.some((c) => norm(c) === norm(candidateClass));
      const matchedExistingName =
        configuredClasses.find((c) => norm(c) === norm(candidateClass)) || candidateClass;
      const currentCount = existsInConfig
        ? this.store.getClassStudents(matchedExistingName).length
        : 0;

      let step = 2;
      if (!existsInConfig) {
        step = 0;
      } else if (currentCount === 0) {
        step = 1;
      } else {
        step = 3;
      }

      parsedItems.push({ file, parsed, candidateClass, matchedExistingName, step });
    }

    parsedItems.sort((a, b) => a.step - b.step);

    for (const item of parsedItems) {
      const { parsed, candidateClass, step } = item;
      const currentConfig = this.store.state.config.classes || [];
      const existingMatch = currentConfig.find((c) => norm(c) === norm(candidateClass));

      if (step === 0 && !existingMatch) {
        const emptyCandidates = currentConfig.filter(
          (c) => !claimedEmptyClasses.has(c) && this.store.getClassStudents(c).length === 0
        );
        const preferredEmpty = selectedSet
          ? emptyCandidates.find((c) => selectedSet.has(norm(c))) || emptyCandidates[0]
          : emptyCandidates[0];

        if (preferredEmpty) {
          claimedEmptyClasses.add(preferredEmpty);
          const idx = currentConfig.indexOf(preferredEmpty);
          if (idx !== -1) {
            currentConfig[idx] = candidateClass;
          }
          if (this.store.state.students[preferredEmpty] !== undefined) {
            delete this.store.state.students[preferredEmpty];
          }
          const res = this._applyParsedStudentsToClass(parsed, candidateClass, true);
          totalImported += res.count;
          continue;
        }
      }

      const targetName = existingMatch || candidateClass;
      const nowExists = currentConfig.includes(targetName);
      const currentStudents = this.store.getClassStudents(targetName);
      const isEmptyClass = currentStudents.length === 0;

      if (!nowExists || isEmptyClass) {
        if (nowExists && isEmptyClass) {
          claimedEmptyClasses.add(targetName);
        }
        const res = this._applyParsedStudentsToClass(parsed, targetName, false);
        totalImported += res.count;
      } else {
        const shouldReplace =
          typeof conflictResolver === "function"
            ? await conflictResolver(targetName, currentStudents.length, parsed.students.length)
            : confirm(
                `La classe "${targetName}" existe déjà (${currentStudents.length} élève(s)).\n\nCliquez sur OK pour REMPLACER, ou Annuler pour IGNORER.`
              );

        if (!shouldReplace) {
          ignoredCount++;
        } else {
          const res = this._applyParsedStudentsToClass(parsed, targetName, true);
          totalImported += res.count;
        }
      }
    }

    return { totalImported, ignoredCount };
  }
}

class ExportService {
  constructor(store) {
    this.store = store;
  }

  _sanitizeSheetName(name) {
    return String(name).replace(/[\/?*[\]:]/g, "_").substring(0, 31);
  }

  _styleCell(ws, cellRef, { fillRgb = null, fontRgb = null, bold = false, align = "center", border = true, fontSize = 9 }) {
    if (!ws[cellRef]) return;
    const style = {
      font: {
        name: "Arial",
        sz: fontSize,
        bold,
        color: { rgb: fontRgb || "000000" }
      },
      alignment: {
        horizontal: align,
        vertical: "center",
        wrapText: true
      }
    };
    if (fillRgb) {
      style.fill = { patternType: "solid", fgColor: { rgb: fillRgb } };
    }
    if (border) {
      style.border = {
        top: { style: "thin", color: { rgb: "000000" } },
        bottom: { style: "thin", color: { rgb: "000000" } },
        left: { style: "thin", color: { rgb: "000000" } },
        right: { style: "thin", color: { rgb: "000000" } }
      };
    }
    ws[cellRef].s = style;
  }

  exportClasseurXlsx() {
    const wb = XLSX.utils.book_new();
    const cfg = this.store.state.config;
    const classes = cfg.classes || [];

    // 1. ONGLET ACCUEIL
    const accueilRows = [
      [cfg.etablissement, "", "", ""],
      [`Matière : ${cfg.matiere} | Prof : ${cfg.professeur} | Année : ${cfg.annee_scolaire}`, "", "", ""],
      ["", "", "", ""],
      ["CLASSE", "EFFECTIF", "CAHIER DE TEXTE", "LISTE NOTES & ABSENCES"]
    ];

    const linkTargets = [];
    classes.forEach((cls) => {
      const students = this.store.getClassStudents(cls);
      const cahierSheetName = this._sanitizeSheetName(cls);
      const listeSheetName = this._sanitizeSheetName(`liste ${cls}`);
      const rowIndex = accueilRows.length + 1;
      accueilRows.push([cls, students.length, cls, `liste ${cls}`]);
      linkTargets.push({ rowIndex, cahierSheetName, listeSheetName });
    });

    const wsAccueil = XLSX.utils.aoa_to_sheet(accueilRows);
    wsAccueil["!cols"] = [{ wch: 16 }, { wch: 12 }, { wch: 22 }, { wch: 24 }];
    wsAccueil["!merges"] = [
      { s: { r: 0, c: 0 }, e: { r: 0, c: 3 } },
      { s: { r: 1, c: 0 }, e: { r: 1, c: 3 } }
    ];

    ["A1", "B1", "C1", "D1"].forEach((r) =>
      this._styleCell(wsAccueil, r, { fillRgb: "16325C", fontRgb: "FFFFFF", bold: true, fontSize: 11 })
    );
    ["A4", "B4", "C4", "D4"].forEach((r) =>
      this._styleCell(wsAccueil, r, { fillRgb: "D9E1F2", fontRgb: "000000", bold: true })
    );

    linkTargets.forEach(({ rowIndex, cahierSheetName, listeSheetName }) => {
      const cRef = `C${rowIndex}`;
      const dRef = `D${rowIndex}`;
      if (wsAccueil[cRef]) {
        wsAccueil[cRef].l = { Target: `#'${cahierSheetName}'!A1` };
        this._styleCell(wsAccueil, cRef, { fillRgb: "2563EB", fontRgb: "FFFFFF", bold: true });
      }
      if (wsAccueil[dRef]) {
        wsAccueil[dRef].l = { Target: `#'${listeSheetName}'!A1` };
        this._styleCell(wsAccueil, dRef, { fillRgb: "93C5FD", fontRgb: "0F172A", bold: true });
      }
      this._styleCell(wsAccueil, `A${rowIndex}`, { fillRgb: "F8FAFC", bold: true });
      this._styleCell(wsAccueil, `B${rowIndex}`, { fillRgb: "F8FAFC" });
    });

    XLSX.utils.book_append_sheet(wb, wsAccueil, this._sanitizeSheetName("ACCUEIL"));

    // 2. POUR CHAQUE CLASSE : ONGLET CAHIER (<Classe>) + ONGLET LISTE (liste <Classe>)
    classes.forEach((cls) => {
      const students = this.store.getClassStudents(cls);
      const seenDates = new Set();
      const classSeances = this.store.state.cahier_journal.filter((s) => {
        if (s.classe !== cls || seenDates.has(s.date)) return false;
        seenDates.add(s.date);
        return true;
      });

      const cahierRows = [["Date", "classe", "Sujet", "Observations"]];
      if (classSeances.length === 0) {
        for (let k = 1; k <= 4; k++) {
          cahierRows.push(["", cls, "", ""]);
        }
      } else {
        classSeances.forEach((sec) => {
          const absTxt =
            Array.isArray(sec.absents_nums) && sec.absents_nums.length > 0
              ? `Absents : ${sec.absents_nums.map((n) => `N°${n}`).join(", ")}`
              : "Aucun absent";
          cahierRows.push([
            sec.date || "",
            cls,
            `${sec.titre || ""} — ${sec.contenu || ""}`,
            `S${sec.semestre || "1"} | ${absTxt}`
          ]);
        });
      }

      const wsCahier = XLSX.utils.aoa_to_sheet(cahierRows);
      wsCahier["!cols"] = [{ wch: 14 }, { wch: 12 }, { wch: 65 }, { wch: 28 }];
      ["A1", "B1", "C1", "D1"].forEach((r) =>
        this._styleCell(wsCahier, r, { fillRgb: "D9E1F2", bold: true })
      );
      XLSX.utils.book_append_sheet(wb, wsCahier, this._sanitizeSheetName(cls));

      const absenceDatesSet = new Set();
      students.forEach((stu) => (stu.absences || []).forEach((d) => absenceDatesSet.add(d)));
      const absenceDates = Array.from(absenceDatesSet).sort();

      const row1 = [
        "CEN", "", "Nom et Prénom",
        "1 ere semestre", "", "", "", "", "", "",
        "2eme semestre", "", "", "", "", "", "",
        "P",
        ...absenceDates
      ];
      const row2 = [
        "", "", "",
        "C1", "C2", "Activité", "NOTE DU TP", "", "", "MOY",
        "C1", "C2", "Activité", "NOTE DU TP", "", "", "MOY",
        "",
        ...absenceDates.map(() => "")
      ];
      const row3 = [
        "", "", "",
        "", "", "", "cahier", "C3", "C4", "",
        "", "", "", "cahier", "C3", "C4", "",
        "",
        ...absenceDates.map(() => "")
      ];

      const sheetData = [row1, row2, row3];
      const redAbsentCells = [];

      students.forEach((s, idx) => {
        const n1 = s.notes?.S1 || createEmptySemNotes();
        const n2 = s.notes?.S2 || createEmptySemNotes();
        const m1 = DataStore.computeMoyenne(n1, s.bonus);
        const m2 = DataStore.computeMoyenne(n2, s.bonus);
        const absList = s.absences || [];

        const rowCells = [
          s.matricule,
          idx + 1,
          s.nom,
          n1.cc1 ?? "",
          n1.cc2 ?? "",
          n1.activite ?? "",
          n1.cahier ?? "",
          n1.cc3 ?? n1.tp ?? "",
          n1.cc4 ?? "",
          m1 !== null ? m1 : "",
          n2.cc1 ?? "",
          n2.cc2 ?? "",
          n2.activite ?? "",
          n2.cahier ?? "",
          n2.cc3 ?? n2.tp ?? "",
          n2.cc4 ?? "",
          m2 !== null ? m2 : "",
          ClassesConfigService.formatPosteLabel(s)
        ];

        const currentRowNum = sheetData.length + 1;
        absenceDates.forEach((d, dIdx) => {
          const isAbs = absList.includes(d);
          rowCells.push(isAbs ? "A" : "");
          if (isAbs) {
            const colLetter = XLSX.utils.encode_col(18 + dIdx);
            redAbsentCells.push(`${colLetter}${currentRowNum}`);
          }
        });

        sheetData.push(rowCells);
      });

      const wsList = XLSX.utils.aoa_to_sheet(sheetData);
      wsList["!merges"] = [
        { s: { r: 0, c: 0 }, e: { r: 2, c: 0 } },
        { s: { r: 0, c: 1 }, e: { r: 2, c: 1 } },
        { s: { r: 0, c: 2 }, e: { r: 2, c: 2 } },
        { s: { r: 0, c: 3 }, e: { r: 0, c: 9 } },
        { s: { r: 1, c: 6 }, e: { r: 1, c: 8 } },
        { s: { r: 0, c: 10 }, e: { r: 0, c: 16 } },
        { s: { r: 1, c: 13 }, e: { r: 1, c: 15 } },
        { s: { r: 0, c: 17 }, e: { r: 2, c: 17 } }
      ];

      wsList["!cols"] = [
        { wch: 14 }, { wch: 5 }, { wch: 24 },
        { wch: 6 }, { wch: 6 }, { wch: 8 }, { wch: 7 }, { wch: 6 }, { wch: 6 }, { wch: 7 },
        { wch: 6 }, { wch: 6 }, { wch: 8 }, { wch: 7 }, { wch: 6 }, { wch: 6 }, { wch: 7 },
        { wch: 13 },
        ...absenceDates.map(() => ({ wch: 4.5 }))
      ];

      if (!wsList["!rows"]) wsList["!rows"] = [];
      if (absenceDates.length > 0) {
        wsList["!rows"][0] = { hpt: 68 };
      }

      for (let r = 0; r <= 2; r++) {
        for (let c = 0; c < row1.length; c++) {
          const ref = XLSX.utils.encode_cell({ r, c });
          this._styleCell(wsList, ref, { fillRgb: "D9D9D9", bold: true });
          if (r === 0 && c >= 18 && wsList[ref]?.s?.alignment) {
            wsList[ref].s.alignment.textRotation = 90;
            wsList[ref].s.alignment.wrapText = false;
          }
        }
      }

      for (let r = 3; r < sheetData.length; r++) {
        for (let c = 0; c < row1.length; c++) {
          const ref = XLSX.utils.encode_cell({ r, c });
          const isMoyCol = c === 9 || c === 16;
          this._styleCell(wsList, ref, {
            fillRgb: isMoyCol ? "E5E7EB" : null,
            bold: isMoyCol || c === 2,
            align: c === 2 ? "left" : "center"
          });
        }
      }

      redAbsentCells.forEach((cellRef) => {
        this._styleCell(wsList, cellRef, {
          fillRgb: "DC2626",
          fontRgb: "FFFFFF",
          bold: true,
          align: "center"
        });
      });

      XLSX.utils.book_append_sheet(wb, wsList, this._sanitizeSheetName(`liste ${cls}`));
    });

    const fileName = `CAHIER_DE_TEXTE_NOTES_${cfg.etablissement.replace(/\s+/g, "_")}.xlsx`;
    XLSX.writeFile(wb, fileName);
  }



  _buildMassarNotesSheet(cls, sem) {
    const cfg = this.store.state.config || {};
    const students = this.store.getClassStudents(cls);
    const meta = (this.store.state.massar_meta && this.store.state.massar_meta[cls]) || {};

    const totalRows = Math.max(18 + students.length, 20);
    const aoa = Array.from({ length: totalRows }, () => Array(26).fill(""));

    // Lignes techniques 1 & 2
    const row1Headers = ["A","B","C","D","E","F","G","H","I","J","K","L","M","N","O","O","O","O","O","O","O","O","O","O","O","O"];
    row1Headers.forEach((v, c) => { aoa[0][c] = v; });
    for (let c = 0; c < 26; c++) aoa[1][c] = c === 6 ? 10 : "sgs";

    // Titre F4:I4
    aoa[3][5] = "نقط المراقبة المستمرة";

    // Ligne technique 5
    if (Array.isArray(meta.row5) && meta.row5.length > 0) {
      for (let c = 0; c < Math.min(26, meta.row5.length); c++) {
        if (meta.row5[c] !== "" && meta.row5[c] !== null && meta.row5[c] !== undefined) {
          aoa[4][c] = meta.row5[c];
        }
      }
    } else {
      aoa[4][6] = 1;
      aoa[4][8] = 0;
      aoa[4][10] = "#0030#";
      aoa[4][12] = 19;
    }

    // Bloc administratif (lignes 7, 9, 11, 13)
    aoa[6][2] = "أكاديمية :";
    aoa[6][3] = meta.academie || "فاس - مكناس";
    aoa[6][6] = "م.الإقليمية : ";
    aoa[6][8] = meta.direction || "إقليم: تازة";
    aoa[6][11] = "مؤسسة";
    aoa[6][14] = meta.etablissement_ar || "الثانوية التأهيلية ابن الياسمين";

    aoa[8][2] = "المستوى  :  ";
    aoa[8][3] = meta.niveau || "الجذع المشترك العلمي – خيار فرنسية";
    aoa[8][6] = "القسم  :";
    aoa[8][8] = cls; // I9
    aoa[8][11] = "الاستاذ";
    aoa[8][14] = meta.prof_ar || "محمد اليعكوبي";

    aoa[10][2] = "الدورة  :";
    aoa[10][3] = sem === "S2" ? "الدورة الثانية" : "الدورة الأولى"; // D11
    aoa[10][6] = "نقط :";
    aoa[10][11] = "المادة";
    aoa[10][14] = meta.matiere_ar || "المعلوميات";

    aoa[12][2] = "السنة الدراسية :";
    aoa[12][3] = meta.annee || cfg.annee_scolaire || "2026/2027";

    // Ligne 15 : Balises Massar
    aoa[14][6] = "#1#";
    aoa[14][8] = "#2#";
    aoa[14][10] = "#3#";
    aoa[14][12] = "#5#";
    aoa[14][14] = "#4#";
    aoa[14][16] = "#100#";

    // Lignes 16 & 17 : En-têtes tableau
    aoa[15][1] = "ID";
    aoa[15][2] = "رقم  التلميذ  ";
    aoa[15][3] = "إسم التلميذ  ";
    aoa[15][5] = " تاريخ الإزدياد";
    aoa[15][6] = "الفرض الأول";
    aoa[15][7] = "الفرض الأول";
    aoa[15][8] = "الفرض الثاني";
    aoa[15][9] = "الفرض الثاني";
    aoa[15][10] = "الفرض الثالث";
    aoa[15][11] = "الفرض الثالث";
    aoa[15][12] = "الفرض الرابع";
    aoa[15][13] = "الفرض الرابع";
    aoa[15][14] = "الأنشطة المندمجة";
    aoa[15][15] = "الأنشطة المندمجة";
    aoa[15][16] = "ملاحظات الأستاذ";
    aoa[15][17] = "ملاحظات الأستاذ";

    aoa[16][6] = "النقطة";
    aoa[16][7] = "التغيب";
    aoa[16][8] = "النقطة";
    aoa[16][9] = "التغيب";
    aoa[16][10] = "النقطة";
    aoa[16][11] = "التغيب";
    aoa[16][12] = "النقطة";
    aoa[16][13] = "التغيب";
    aoa[16][14] = "النقطة";
    aoa[16][15] = "التغيب";
    aoa[16][16] = "-";
    aoa[16][17] = "التغيب";

    const parseNoteNum = (v) => {
      if (v === "" || v === null || v === undefined) return "";
      const n = parseFloat(String(v).replace(",", "."));
      return Number.isNaN(n) ? "" : n;
    };

    // Élèves à partir de la ligne 18 (index 17)
    students.forEach((stu, idx) => {
      const r = 17 + idx;
      const n = stu.notes?.[sem] || createEmptySemNotes();
      const c3Val = n.cc3 !== "" && n.cc3 !== undefined ? n.cc3 : n.tp;

      aoa[r][1] = stu.massar_id !== "" && stu.massar_id !== undefined ? stu.massar_id : idx + 1;
      aoa[r][2] = stu.matricule || "";
      aoa[r][3] = stu.nom || "";
      aoa[r][5] = stu.date_naiss || "";
      aoa[r][6] = parseNoteNum(n.cc1);
      aoa[r][8] = parseNoteNum(n.cc2);
      aoa[r][10] = parseNoteNum(c3Val);
      aoa[r][12] = parseNoteNum(n.cc4);
      aoa[r][14] = parseNoteNum(n.activite);
    });

    const ws = XLSX.utils.aoa_to_sheet(aoa);
    ws["!views"] = [{ rightToLeft: true }];

    const merges = [
      { s: { r: 3, c: 5 }, e: { r: 3, c: 8 } },   // F4:I4
      { s: { r: 6, c: 3 }, e: { r: 6, c: 5 } },   // D7:F7
      { s: { r: 6, c: 8 }, e: { r: 6, c: 10 } },  // I7:K7
      { s: { r: 6, c: 11 }, e: { r: 6, c: 13 } }, // L7:N7
      { s: { r: 6, c: 14 }, e: { r: 6, c: 18 } }, // O7:S7
      { s: { r: 8, c: 3 }, e: { r: 8, c: 5 } },   // D9:F9
      { s: { r: 8, c: 8 }, e: { r: 8, c: 10 } },  // I9:K9
      { s: { r: 8, c: 11 }, e: { r: 8, c: 13 } }, // L9:N9
      { s: { r: 8, c: 14 }, e: { r: 8, c: 18 } }, // O9:S9
      { s: { r: 10, c: 3 }, e: { r: 10, c: 5 } }, // D11:F11
      { s: { r: 10, c: 11 }, e: { r: 10, c: 13 } },// L11:N11
      { s: { r: 10, c: 14 }, e: { r: 10, c: 18 } },// O11:S11
      { s: { r: 12, c: 3 }, e: { r: 12, c: 5 } }, // D13:F13
      { s: { r: 14, c: 6 }, e: { r: 14, c: 7 } }, // G15:H15
      { s: { r: 14, c: 8 }, e: { r: 14, c: 9 } }, // I15:J15
      { s: { r: 14, c: 10 }, e: { r: 14, c: 11 } },// K15:L15
      { s: { r: 14, c: 12 }, e: { r: 14, c: 13 } },// M15:N15
      { s: { r: 14, c: 14 }, e: { r: 14, c: 15 } },// O15:P15
      { s: { r: 14, c: 16 }, e: { r: 14, c: 17 } },// Q15:R15
      { s: { r: 15, c: 1 }, e: { r: 16, c: 1 } }, // B16:B17
      { s: { r: 15, c: 2 }, e: { r: 16, c: 2 } }, // C16:C17
      { s: { r: 15, c: 3 }, e: { r: 16, c: 4 } }, // D16:E17
      { s: { r: 15, c: 5 }, e: { r: 16, c: 5 } }  // F16:F17
    ];
    for (let i = 0; i < students.length; i++) {
      const r = 17 + i;
      merges.push({ s: { r, c: 3 }, e: { r, c: 4 } }); // D:E
    }
    ws["!merges"] = merges;

    // Masquer B (index 1) et les colonnes "التغيب" (H=7, J=9, L=11, N=13, P=15, R=17) comme sur la capture
    const hiddenCols = new Set([1, 7, 9, 11, 13, 15, 17]);
    const baseWidths = [
      6.3, 9.5, 15.0, 14.5, 14.5, 13.5,
      12.5, 5.0, 12.5, 5.0, 12.5, 5.0,
      12.5, 5.0, 14.0, 5.0, 13.0, 5.0
    ];
    ws["!cols"] = baseWidths.map((wch, idx) => ({
      wch,
      hidden: hiddenCols.has(idx)
    }));

    ws["!rows"] = [];
    ws["!rows"][0] = { hpt: 15 };
    ws["!rows"][1] = { hpt: 15 };
    ws["!rows"][3] = { hpt: 32 };
    ws["!rows"][4] = { hpt: 28 };
    ws["!rows"][6] = { hpt: 18 };
    ws["!rows"][8] = { hpt: 18 };
    ws["!rows"][10] = { hpt: 18 };
    ws["!rows"][12] = { hpt: 16 };
    ws["!rows"][13] = { hpt: 20 };
    ws["!rows"][14] = { hpt: 10 };
    ws["!rows"][15] = { hpt: 24 };
    ws["!rows"][16] = { hpt: 20 };

    // Lignes techniques 1, 2 et 15 invisibles
    [0, 1, 14].forEach((r) => {
      for (let c = 0; c < 18; c++) {
        const ref = XLSX.utils.encode_cell({ r, c });
        if (ws[ref]) {
          ws[ref].s = { font: { name: "Calibri", sz: 1, color: { rgb: "FFFFFF" } } };
        }
      }
    });

    // Titre F4 souligné
    const f4 = XLSX.utils.encode_cell({ r: 3, c: 5 });
    if (ws[f4]) {
      ws[f4].s = {
        font: { name: "Calibri", sz: 14, bold: false, underline: true, color: { rgb: "000000" } },
        alignment: { horizontal: "center", vertical: "center" }
      };
    }

    // Métadonnées lignes 7, 9, 11, 13
    [6, 8, 10, 12].forEach((r) => {
      for (let c = 2; c <= 18; c++) {
        const ref = XLSX.utils.encode_cell({ r, c });
        if (!ws[ref]) ws[ref] = { t: "s", v: "" };
        const isLabel = [2, 6, 11].includes(c);
        ws[ref].s = {
          font: { name: "Calibri", sz: 11, bold: isLabel, color: { rgb: "000000" } },
          alignment: { horizontal: isLabel ? "right" : "center", vertical: "center" }
        };
      }
    });

    // En-têtes tableau (lignes 16 & 17)
    for (let r = 15; r <= 16; r++) {
      for (let c = 2; c <= 17; c++) {
        if (hiddenCols.has(c)) continue;
        const ref = XLSX.utils.encode_cell({ r, c });
        if (!ws[ref]) ws[ref] = { t: "s", v: "" };
        const isIdentityCol = c >= 2 && c <= 5;
        ws[ref].s = {
          font: { name: "Calibri", sz: 11, bold: true, color: { rgb: "000000" } },
          alignment: { horizontal: "center", vertical: "center", wrapText: true },
          fill: {
            patternType: "solid",
            fgColor: { rgb: isIdentityCol ? "D9D9D9" : "E7E6E6" }
          },
          border: {
            top: { style: "thin", color: { rgb: "000000" } },
            bottom: { style: "thin", color: { rgb: "000000" } },
            left: { style: "thin", color: { rgb: "000000" } },
            right: { style: "thin", color: { rgb: "000000" } }
          }
        };
      }
    }

    // Lignes élèves (à partir de ligne 18) : notes formatées en 0.00
    const noteCols = new Set([6, 8, 10, 12, 14]);
    for (let i = 0; i < students.length; i++) {
      const r = 17 + i;
      ws["!rows"][r] = { hpt: 21 };
      for (let c = 2; c <= 17; c++) {
        if (hiddenCols.has(c)) continue;
        const ref = XLSX.utils.encode_cell({ r, c });
        if (!ws[ref]) ws[ref] = { t: "s", v: "" };
        const isMassarCode = c === 2;
        const isName = c === 3 || c === 4;
        const isNote = noteCols.has(c) && typeof ws[ref].v === "number";
        if (isNote) {
          ws[ref].z = "0.00";
        }
        ws[ref].s = {
          font: { name: "Calibri", sz: 11, bold: isMassarCode, color: { rgb: "000000" } },
          alignment: { horizontal: isName ? "right" : "center", vertical: "center" },
          border: {
            top: { style: "thin", color: { rgb: "000000" } },
            bottom: { style: "thin", color: { rgb: "000000" } },
            left: { style: "thin", color: { rgb: "000000" } },
            right: { style: "thin", color: { rgb: "000000" } }
          }
        };
      }
    }

    return ws;
  }

  exportMassarSelectedClass(className, semester = "S1") {
    const wb = XLSX.utils.book_new();
    if (!wb.Workbook) wb.Workbook = {};
    wb.Workbook.Views = [{ RTL: true }];

    const sem = semester === "S2" ? "S2" : "S1";
    const ws = this._buildMassarNotesSheet(className, sem);
    XLSX.utils.book_append_sheet(wb, ws, "NotesCC");

    const wsData = XLSX.utils.aoa_to_sheet([[""], ["مبرر"]]);
    XLSX.utils.book_append_sheet(wb, wsData, "Data");

    const fileName = `export_notesCC_${className}_${sem}.xlsx`;
    XLSX.writeFile(wb, fileName);
    return fileName;
  }

  exportMassarAllClasses(semester = "S1") {
    const cfg = this.store.state.config || {};
    const classes = (cfg.classes || []).filter((c) => this.store.getClassStudents(c).length > 0);
    if (classes.length === 0) return 0;

    const sem = semester === "S2" ? "S2" : "S1";
    classes.forEach((cls) => {
      this.exportMassarSelectedClass(cls, sem);
    });
    return classes.length;
  }

}


// قراءة الأسئلة من Supabase أولاً مع الاحتفاظ بملفات JSON كاحتياط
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

    if (error || !Array.isArray(data) || data.length === 0) {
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
    console.warn("تعذر قراءة الأسئلة من Supabase:", err);
    return null;
  }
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
