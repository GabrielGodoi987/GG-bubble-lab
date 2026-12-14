from collections.abc import Callable

from core.clients.embeddings import get_embedding_model
from langchain_community.document_loaders import WikipediaLoader
from langchain_core.documents import Document


# load documents from a data-source which is Wikipedia in this case. The topics are the search queries to be used to retrieve the documents.
def load_documents(topics: list[str]) -> list[Document]:
    documents: list[Document] = []
    for topic in topics:
        try:
            document = WikipediaLoader(
                query=topic,
                lang="en",
                load_max_docs=2,
                doc_content_chars_max=1_000_000,
            ).load()
            documents.extend(document)
        except Exception as e:
            print(f"Error loading '{topic}': {e}")

    return documents


# Split the document into smaller pieces of text, while preserving the metadata of the original document.
def document_chunking(documents: list[Document]) -> list[Document]:
    """Split each document into character chunks while preserving its metadata."""
    chunk_size = 500
    overlap = 250
    chunks: list[Document] = []

    for document in documents:
        content = document.page_content
        for start in range(0, len(content), chunk_size - overlap):
            chunks.append(
                Document(
                    page_content=content[start : start + chunk_size],
                    metadata=document.metadata.copy(),
                )
            )
            if start + chunk_size >= len(content):
                break

    return chunks


# Turn each chunk into a vector representation using the embedding model.
# Embedding model used in this case: bge-m3:latest
def embbed_chunks(
    chunks: list[Document],
    *,
    batch_size: int = 8,
    on_progress: Callable[[int, int], None] | None = None,
) -> list[tuple[Document, list[float]]]:
    """Return each chunk paired with its embedding, in the original order."""

    if batch_size <= 0:
        raise ValueError("batch_size must be greater than zero")
    if not chunks:
        return []

    model = get_embedding_model()

    result: list[tuple[Document, list[float]]] = []

    for start in range(0, len(chunks), batch_size):
        batch = chunks[start : start + batch_size]
        vectors = model.embed_documents([chunk.page_content for chunk in batch])
        if len(vectors) != len(batch):
            raise ValueError(
                "The embedding model returned an unexpected number of vectors"
            )
        result.extend(zip(batch, vectors))
        if on_progress:
            on_progress(len(result), len(chunks))
    return result
