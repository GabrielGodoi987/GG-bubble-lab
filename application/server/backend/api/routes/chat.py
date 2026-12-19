import asyncio
import json
import logging
from threading import Event

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, field_validator
from starlette.concurrency import run_in_threadpool
from system.retrieval.answer import answer_question

logger = logging.getLogger(__name__)

router = APIRouter(tags=["chat"])


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)

    @field_validator("question")
    @classmethod
    def question_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("question must not be blank")
        return value


class ChatResponse(BaseModel):
    answer: str


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """Answer using the retrieved corpus and the configured language model."""
    try:
        return ChatResponse(answer=answer_question(request.question))
    except Exception as exc:
        logger.exception("Chat request failed while answering the question")
        raise HTTPException(
            status_code=503, detail="The answer service is unavailable"
        ) from exc


@router.post("/chat/stream")
async def stream_chat(request: ChatRequest) -> StreamingResponse:
    """Stream generated tokens, followed by the complete answer and sources."""
    async def events():
        loop = asyncio.get_running_loop()
        queue: asyncio.Queue[dict[str, str]] = asyncio.Queue()
        stopped = Event()

        def emit(event: dict[str, str]) -> None:
            if stopped.is_set():
                raise InterruptedError("The chat stream was closed")
            loop.call_soon_threadsafe(queue.put_nowait, event)

        def generate() -> None:
            try:
                answer = answer_question(
                    request.question,
                    on_token=lambda text: emit({"type": "token", "text": text}),
                )
                emit({"type": "done", "answer": answer})
            except Exception:
                if not stopped.is_set():
                    logger.exception("Streaming chat request failed")
                    emit({"type": "error", "message": "The answer service is unavailable"})

        worker = asyncio.create_task(run_in_threadpool(generate))
        try:
            while True:
                try:
                    event = await asyncio.wait_for(queue.get(), timeout=15)
                except TimeoutError:
                    # Keep the connection alive during retrieval and model loading.
                    event = {"type": "ping"}
                yield json.dumps(event, ensure_ascii=False) + "\n"
                if event["type"] in ("done", "error"):
                    break
        finally:
            stopped.set()
            # Running model calls stop at the next token callback on disconnect.
            worker.cancel()

    return StreamingResponse(
        events(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
