/* calculations.js — moteur générique d'addition automatique des totaux.
 *
 * Conventions HTML :
 *   - une cellule qui contribue à une somme :  <input data-add="groupe">
 *   - le total d'un groupe :                    <input data-total="groupe" readonly>
 *
 * Exemples d'usage :
 *   - Garçons + Filles = Total :   data-add="ci_debut"  +  data-total="ci_debut"
 *   - Somme d'une colonne (ENSEMBLE) ou d'une ligne : même mécanisme.
 *
 * Un même input peut appartenir à plusieurs groupes :
 *   data-add="ligne_debut col_ci"  (séparés par des espaces).
 */
(function () {
  function valeur(input) {
    const n = parseFloat(input.value);
    return Number.isFinite(n) ? n : 0;
  }

  function recalculer(root) {
    const scope = root || document;
    const totaux = scope.querySelectorAll("[data-total]");
    totaux.forEach((cible) => {
      const groupe = cible.getAttribute("data-total");
      let somme = 0;
      scope
        .querySelectorAll(`[data-add~="${groupe}"]`)
        .forEach((src) => (somme += valeur(src)));
      cible.value = somme ? somme : "";
    });
  }

  function init(root) {
    const scope = root || document;
    scope.addEventListener("input", (e) => {
      if (e.target.matches("[data-add]")) recalculer(scope);
    });
    recalculer(scope);
  }

  window.Calculs = { init, recalculer };
  document.addEventListener("DOMContentLoaded", () => init(document));
})();
