# Backend communication

`client.ts` centralizes the `/api/v1` base path, fetch, timeouts, and HTTP errors. `health.ts` contains the health calls for the API, ChromaDB, and Redis. `chat.ts` contains `sendChatMessage`, which sends `POST /chat` with a question and returns the answer. During development, Vite forwards `/api` to `http://127.0.0.1:8000`.

The chat keeps conversations in local state, but messages are answered by the API using retrieval and the configured Ollama model. The chat request has a longer timeout to accommodate local model inference. Do not put HTTP calls directly in components.

For future deployment, configure the server proxy to forward `/api` to FastAPI and serve `dist/`. `vite preview` is for checking the build, not a production server.
