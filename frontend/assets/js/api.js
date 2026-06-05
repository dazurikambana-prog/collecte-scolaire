/* api.js — petit client HTTP pour l'API de collecte */
const API = {
  base: "",

  async creerEcole(payload) {
    const r = await fetch(`${API.base}/api/ecoles`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!r.ok) {
      const detail = await r.json().catch(() => ({}));
      throw new Error(detail.detail ? JSON.stringify(detail.detail) : `Erreur ${r.status}`);
    }
    return r.json();
  },

  async listerEcoles(filtres = {}) {
    const params = new URLSearchParams(
      Object.entries(filtres).filter(([, v]) => v !== "" && v != null)
    );
    const r = await fetch(`${API.base}/api/ecoles?${params}`);
    if (!r.ok) throw new Error(`Erreur ${r.status}`);
    return r.json();
  },
};
