# React + TypeScript + Vite

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the ESLint configuration

If you are developing a production application, we recommend updating the configuration to enable type-aware lint rules:

```js
export default defineConfig([
  # CX Triage Frontend

  React + TypeScript + Vite dashboard for submitting customer complaints and visualizing triage output from FastAPI.

  ## Local Run

  Install dependencies:

  ```bash
  npm install
  ```

  Set API base URL:

  ```bash
  cp .env.example .env
  ```

  Run dev server:

  ```bash
  npm run dev
  ```

  Build production bundle:

  ```bash
  npm run build
  ```

  ## Environment Variables

  - `VITE_API_BASE_URL` (default: `http://localhost:8080`)

  ## Deploy Frontend

  Deploy `frontend/` to Vercel or Netlify, then set `VITE_API_BASE_URL` to your Cloud Run backend URL.

  Example:

  ```bash
  VITE_API_BASE_URL=https://cx-triage-backend-xxxxx-uc.a.run.app
  ```
    ],
