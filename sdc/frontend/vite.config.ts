/// <reference types="vitest/config" />
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// In SageMaker Studio, open the dev server through the Jupyter proxy, e.g.
//   VITE_BASE=/jupyterlab/default/proxy/absolute/5173/ npm run dev
export default defineConfig({
  base: process.env.VITE_BASE ?? '/',
  plugins: [react()],
  server: {
    port: 5173,
    allowedHosts: true,
    proxy: {
      // Forward <base>/api/* to the backend: uv run uvicorn sdc.api.app:app --reload
      '^.*/api/': {
        target: 'http://localhost:8000',
        rewrite: (path) => path.replace(/^.*\/api\//, '/api/'),
      },
    },
  },
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./src/test/setup.ts'],
    css: false,
  },
})
