// Module d'accès Supabase pour : classes, parametres, cahier_de_texte
(function () {
  const getClient = () => {
    if (!window.supabaseClient) {
      throw new Error("supabaseClient n'est pas initialisé. Vérifiez index.html.");
    }
    return window.supabaseClient;
  };

  // --- CLASSES ---
  async function fetchClasses() {
    const { data, error } = await getClient()
      .from("classes")
      .select("*")
      .order("name", { ascending: true });
    if (error) throw error;
    return data || [];
  }

  async function upsertClasse(classeObj) {
    const { data, error } = await getClient()
      .from("classes")
      .upsert(classeObj, { onConflict: "name" })
      .select();
    if (error) throw error;
    return data;
  }

  async function deleteClasse(id) {
    const { error } = await getClient()
      .from("classes")
      .delete()
      .eq("id", id);
    if (error) throw error;
  }

  // --- PARAMÈTRES ---
  async function fetchParametres() {
    const { data, error } = await getClient()
      .from("parametres")
      .select("*");
    if (error) throw error;

    // Convertit [{ key, value }] en objet clé -> valeur
    const map = {};
    for (const row of data || []) {
      map[row.key] = row.value;
    }
    return map;
  }

  async function setParametre(key, value, description = null) {
    const payload = { key, value, updated_at: new Date().toISOString() };
    if (description !== null) payload.description = description;

    const { data, error } = await getClient()
      .from("parametres")
      .upsert(payload, { onConflict: "key" })
      .select();
    if (error) throw error;
    return data;
  }

  // --- CAHIER DE TEXTE ---
  async function fetchCahierDeTexte(classId = null) {
    let query = getClient()
      .from("cahier_de_texte")
      .select("*, classes(name, level)")
      .order("session_date", { ascending: false });

    if (classId) {
      query = query.eq("class_id", classId);
    }

    const { data, error } = await query;
    if (error) throw error;
    return data || [];
  }

  async function addEntreeCahier(entryObj) {
    const { data, error } = await getClient()
      .from("cahier_de_texte")
      .insert(entryObj)
      .select();
    if (error) throw error;
    return data;
  }

  async function updateEntreeCahier(id, patchObj) {
    const payload = { ...patchObj, updated_at: new Date().toISOString() };
    const { data, error } = await getClient()
      .from("cahier_de_texte")
      .update(payload)
      .eq("id", id)
      .select();
    if (error) throw error;
    return data;
  }

  async function deleteEntreeCahier(id) {
    const { error } = await getClient()
      .from("cahier_de_texte")
      .delete()
      .eq("id", id);
    if (error) throw error;
  }

  // Exposition globale pour vos scripts existants
  window.SupabaseDB = {
    fetchClasses,
    upsertClasse,
    deleteClasse,
    fetchParametres,
    setParametre,
    fetchCahierDeTexte,
    addEntreeCahier,
    updateEntreeCahier,
    deleteEntreeCahier,
  };
})();
