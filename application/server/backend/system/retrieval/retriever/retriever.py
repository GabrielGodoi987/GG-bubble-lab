"""Retrieve corpus passages using the collection's relevance scores."""

from functools import cache

from core.clients.chroma import get_chroma_client
from core.config import get_settings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings

from system.ingestion.chroma_storage import COLLECTION_NAME


@cache
def get_vectorstore() -> Chroma:
    settings = get_settings()
    return Chroma(
        client=get_chroma_client(),
        collection_name=COLLECTION_NAME,
        embedding_function=OllamaEmbeddings(
            model=settings.embedding_model,
            base_url=settings.ollama_base_url,
        ),
        collection_configuration={"hnsw": {"space": "l2"}},
        create_collection_if_not_exists=False,
    )


def vector_search(
    question: str, top_k: int = 3, *, score_threshold: float = 0.6
) -> list[Document]:
    """Return up to top_k passages passing a collection-specific relevance cutoff."""
    if not question.strip():
        raise ValueError("The question cannot be empty")
    if top_k <= 0:
        raise ValueError("The top_k must be greater than zero")
    if not 0 <= score_threshold <= 1:
        raise ValueError("The score threshold must be between zero and one")

    candidates = get_vectorstore().similarity_search_with_relevance_scores(
        question,
        k=top_k,
        score_threshold=score_threshold,
    )

    print(candidates)

    print("======== Candidates ========")
    print(
        "\n".join(
            f"ID: {document.id} | Score: {score:.6f} | Threshold: {score_threshold:.6f}"
            for document, score in candidates
        )
    )

    return [
        document.model_copy(
            update={
                "metadata": {
                    **document.metadata,
                    "relevance_score": score,
                    "score_threshold": score_threshold,
                },
            }
        )
        for document, score in candidates
    ]
