# Mettre BusMalin en ligne

En production, **une seule application** tourne : l'API FastAPI, qui sert aussi
l'interface React déjà construite (`frontend/dist`). Une seule adresse, pas de
problème de CORS, un seul service à surveiller.

Le `Dockerfile` à la racine fait tout :

1. il construit l'interface avec Node (`npm ci` puis `npm run build`) ;
2. il installe l'API Python, copie `backend/`, `data/` et l'interface construite ;
3. il lance `uvicorn app.api.main:app` sur le port donné par l'hébergeur (`PORT`).

## Option conseillée : Render (gratuit)

1. Pousser le dépôt sur GitHub (déjà fait : `yahyab500/BusMalin`).
2. Sur [render.com](https://render.com), se connecter avec GitHub.
3. **New → Blueprint**, choisir le dépôt : Render lit `render.yaml` et crée le service.
4. Attendre la fin du build (5 minutes environ), puis ouvrir l'adresse donnée
   (`https://busmalin-xxxx.onrender.com`). Vérifier `/api/health` → `{"status":"ok"}`.

À chaque push sur `main`, Render redéploie automatiquement.

### Limites de l'offre gratuite (à dire à l'oral)

- Le service **s'endort après 15 minutes** sans visite : la première page met environ
  50 secondes à s'afficher. Ouvrir le site quelques minutes **avant la démo**.
- Le disque n'est pas permanent : **le classement SQLite est remis à zéro** à chaque
  redéploiement. Pour un vrai service, on brancherait une base PostgreSQL ; seul
  `app/repositories/score_repository.py` changerait.

## Tester l'image sur son ordinateur (facultatif)

Avec [Docker Desktop](https://www.docker.com/products/docker-desktop/) installé :

```bash
docker build -t busmalin .
docker run -p 8000:8000 busmalin
```

puis ouvrir http://localhost:8000.

## Sans Docker

```bash
cd frontend && npm ci && npm run build
cd ../backend && pip install -r requirements.txt
uvicorn app.api.main:app --host 0.0.0.0 --port 8000
```

## Variables d'environnement

| Variable | Rôle | Par défaut |
|---|---|---|
| `PORT` | Port d'écoute (fourni par l'hébergeur) | `8000` |
| `BUSMALIN_DB` | Chemin du fichier SQLite du classement | `data/busmalin.db` |
| `VITE_API_URL` | (au build du front) adresse de l'API si elle est sur un autre domaine | vide = même adresse |
