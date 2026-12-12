# Backend communication

`client.ts` centralizes fetch, timeouts, and HTTP errors. `health.ts` contains the real health calls for the API, ChromaDB, and Redis. During development, Vite forwards `/api` to `http://127.0.0.1:8000`.

The chat still uses local state and examples from `src/data/`. Once a chat endpoint exists, add `chat.ts` here and use it in the components. Do not put HTTP calls directly in components.

For future deployment, configure the server proxy to forward `/api` to FastAPI and serve `dist/`. `vite preview` is for checking the build, not a production server.
