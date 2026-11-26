import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    // En développement, les appels à /api sont transmis à l'API Python (uvicorn sur le port 8000).
    // En production, l'API sert elle-même l'interface : même adresse, aucun réglage.
    proxy: { '/api': 'http://localhost:8000' },
  },
})
