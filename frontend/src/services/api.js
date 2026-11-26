// Client HTTP commun à tous les services : un seul endroit pour l'adresse de l'API
// et la gestion des erreurs.

const API_URL = import.meta.env.VITE_API_URL ?? ''

/** Appelle l'API et renvoie le JSON, ou lève une Error avec le message du serveur. */
export async function request(path, { method = 'GET', body } = {}) {
  let response
  try {
    response = await fetch(`${API_URL}/api${path}`, {
      method,
      headers: body ? { 'Content-Type': 'application/json' } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    })
  } catch {
    throw new Error("Impossible de joindre le serveur. Vérifie que l'API est lancée (uvicorn app.api.main:app).")
  }
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    const detail = typeof data?.detail === 'string' ? data.detail : `Erreur ${response.status}`
    throw new Error(detail)
  }
  return data
}
