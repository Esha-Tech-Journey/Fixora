# folder structure

```
frontend/src/
  api/          # axios client + endpoint wrappers
  components/   # shared UI pieces
  hooks/        # custom hooks (auth, data fetching)
  pages/        # route-level pages
  router/       # central route definitions
  types/        # TS models for auth/issue/comment/user
  utils/        # helpers (storage, formatting)
  App.tsx       # protected landing placeholder
  main.tsx      # app entry
  index.css     # global styles
  App.css       # app-level styles
```

## Auth flow (current)

- Public routes: `/login`, `/register`
- Protected route: `/` guarded by `ProtectedRoute`
- Tokens stored in `localStorage` (`access`, `refresh`)
- Axios interceptor retries once after refresh on `401`

## Environment
<<<<<<< Updated upstream

- `VITE_API_BASE_URL` (defaults to `http://localhost:8000`)

=======
- `VITE_API_BASE_URL` (recommended format: full backend API root, e.g. `http://localhost:8000/api`)

## AWS frontend integration

For a frontend hosted on S3 + CloudFront and a backend hosted on Elastic Beanstalk:

1. Set `VITE_API_BASE_URL` to your Elastic Beanstalk API root:
  - `https://fixora-backend-prod.eba-mmirwbbc.ap-south-1.elasticbeanstalk.com/api`
2. Rebuild the frontend:
  - `npm run build`
3. Upload the new `dist/` contents to your S3 bucket.
4. Create a CloudFront invalidation for `/*`.
5. In Elastic Beanstalk environment variables, make sure these include your CloudFront frontend origin:
  - `CORS_ALLOWED_ORIGINS=https://<your-cloudfront-domain>`
  - `CSRF_TRUSTED_ORIGINS=https://<your-cloudfront-domain>`
  - `ALLOWED_HOSTS=.elasticbeanstalk.com`
6. Keep frontend requests on HTTPS and send the JWT access token in the `Authorization: Bearer <token>` header.

If you also use a custom frontend domain, add both the CloudFront domain and the custom domain to the backend environment variables.
>>>>>>> Stashed changes
# React + TypeScript + Vite

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Babel](https://babeljs.io/) (or [oxc](https://oxc.rs) when used in [rolldown-vite](https://vite.dev/guide/rolldown)) for Fast Refresh
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/) for Fast Refresh

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the ESLint configuration

If you are developing a production application, we recommend updating the configuration to enable type-aware lint rules:

```js
export default defineConfig([
  globalIgnores(["dist"]),
  {
    files: ["**/*.{ts,tsx}"],
    extends: [
      // Other configs...

      // Remove tseslint.configs.recommended and replace with this
      tseslint.configs.recommendedTypeChecked,
      // Alternatively, use this for stricter rules
      tseslint.configs.strictTypeChecked,
      // Optionally, add this for stylistic rules
      tseslint.configs.stylisticTypeChecked,

      // Other configs...
    ],
    languageOptions: {
      parserOptions: {
        project: ["./tsconfig.node.json", "./tsconfig.app.json"],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
]);
```

You can also install [eslint-plugin-react-x](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-x) and [eslint-plugin-react-dom](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-dom) for React-specific lint rules:

```js
// eslint.config.js
import reactX from "eslint-plugin-react-x";
import reactDom from "eslint-plugin-react-dom";

export default defineConfig([
  globalIgnores(["dist"]),
  {
    files: ["**/*.{ts,tsx}"],
    extends: [
      // Other configs...
      // Enable lint rules for React
      reactX.configs["recommended-typescript"],
      // Enable lint rules for React DOM
      reactDom.configs.recommended,
    ],
    languageOptions: {
      parserOptions: {
        project: ["./tsconfig.node.json", "./tsconfig.app.json"],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
]);
```
