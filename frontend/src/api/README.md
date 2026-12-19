# Backend communication

`client.ts` centralizes the `/api/v1` base path, fetch, timeouts, and HTTP errors. `health.ts` contains the health calls for the API, ChromaDB, and Redis. `chat.ts` contains `sendChatMessage`, which sends `POST /chat` with a question and returns the answer. During development, Vite forwards `/api` to `http://127.0.0.1:8000`.

The chat keeps conversations in local state, but messages are answered by the API using retrieval and the configured Ollama model. The UI uses `streamChatMessage` with `POST /chat/stream`, consuming newline-delimited JSON events as they arrive. Token events append generated text, the final event supplies the complete answer including sources, and error events preserve partial text while displaying an error. A stream that ends without a final answer is treated as interrupted. The existing `sendChatMessage` JSON endpoint remains available.

The chat request has a five-minute timeout to accommodate local model inference. Stream parsing preserves UTF-8 characters and handles events split across network chunks. The message component reveals incoming text progressively and respects reduced-motion preferences. Do not put HTTP calls directly in components.

For future deployment, configure the server proxy to forward `/api` to FastAPI and serve `dist/`. `vite preview` is for checking the build, not a production server.
