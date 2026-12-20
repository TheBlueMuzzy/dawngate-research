import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Served at https://thebluemuzzy.github.io/dawngate-research/
export default defineConfig({
  base: '/dawngate-research/',
  plugins: [react()],
})
