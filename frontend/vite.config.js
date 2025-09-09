import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  build: {
    entry: './index.html',
    outDir: './dist',
  },
  server: {
    fs: {
      strict: false 
    }
  }
})
