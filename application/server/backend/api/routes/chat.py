import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator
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
