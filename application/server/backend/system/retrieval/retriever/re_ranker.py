from functools import cache

import torch
from langchain_core.documents import Document
from sentence_transformers import CrossEncoder

@cache
def get_reranker() -> CrossEncoder:
    """Load model weights only when reranking is needed."""
    return CrossEncoder(
        "cross-encoder/ms-marco-MiniLM-L-6-v2",
        device="cuda" if torch.cuda.is_available() else "cpu",
    )


def rerank(
    question: str, candidates: list[Document], top_k: int = 8
) -> list[tuple[Document, float]]:
    """
    Rerank the candidates based on their relevance to the question.

    Args:
        question (str): The input question.
        candidates (list[Document]): The candidate documents.
        top_k (int): The number of top candidates to return.

    Returns:
        list[tuple[Document, float]]: The top_k documents and their scores.
    """
    if not candidates:
        return []

    # Prepare the input for the reranker
    inputs: list[list[str]] = [[question, candidate.page_content] for candidate in candidates]

    # Get the scores from the reranker
    scores = get_reranker().predict(inputs)

    # Combine candidates with their scores
    scored_candidates: list[tuple[Document, float]] = [
        (candidate, float(score)) for candidate, score in zip(candidates, scores)
    ]

    # Sort candidates by score in descending order
    scored_candidates.sort(key=lambda x: x[1], reverse=True)

    # Return the top_k candidates
    return scored_candidates[:top_k]
