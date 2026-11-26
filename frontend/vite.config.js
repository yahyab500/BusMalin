import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    // Autorise la lecture des scénarios d'exemple dans ../data (en attendant l'API)
    fs: { allow: ['..'] },
  },
})
