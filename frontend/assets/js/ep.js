/* ep.js — soumission de la section 1 de la fiche EP */
(function () {
  const form = document.getElementById("form-ep");
  const msg = document.getElementById("message");

  function afficher(texte, type) {
    msg.className = "message " + type;
    msg.textContent = texte;
    msg.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function val(name) {
    const el = form.elements[name];
    return el && el.value.trim() ? el.value.trim() : null;
  }

  function anneeCases(prefix) {
    const v = ["1", "2", "3", "4"].map((i) => val(prefix + i) || "").join("");
    return v || null;
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
      type_ecole: "EP",
      nom: val("nom"),
      annee_creation: anneeCases("cr"),
      reference_creation: val("reference_creation"),
      annee_extension: anneeCases("ex"),
      reference_extension: val("reference_extension"),
      statut: val("statut"),
      initiative_communautaire: val("initiative_communautaire"),
      departement: val("departement"),
      commune: val("commune"),
      arrondissement: val("arrondissement"),
      village_quartier: val("village_quartier"),
      boite_postale: val("boite_postale"),
      telephone: val("telephone"),
      email: val("email"),
    };
    if (!payload.nom) {
      afficher("Le nom de l'école est obligatoire.", "err");
      return;
    }
    try {
      const ecole = await API.creerEcole(payload);
      afficher(`École enregistrée (n° ${ecole.id}) — section 1 soumise avec succès.`, "ok");
    } catch (err) {
      afficher("Échec de l'enregistrement : " + err.message, "err");
    }
  });
})();
