import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// /api is proxied to Flask in development, so the browser sees one origin
// and no CORS preflight is involved while developing.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': { target: 'http://localhost:5001', changeOrigin: true },
    },
  },
})
