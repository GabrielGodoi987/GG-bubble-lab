import os
import re
from collections import Counter, defaultdict
from collections.abc import Callable
from pathlib import Path

from core.clients.embeddings import get_embedding_model
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_core.documents import Document

path = os.path.dirname(
    os.path.abspath(__file__)
)  # Get the directory of the current file

BASE_DIR = Path(__file__).resolve().parent
PDF_DIR = BASE_DIR.parents[4] / "rag-files"


def load_documents() -> list[Document]:
    loader = PyPDFDirectoryLoader(
        path=str(PDF_DIR),
        glob="**/*.pdf",
        recursive=True,
        silent_errors=True,
        mode="page",
    )
    return loader.load()


def get_documents_content(documents: list[Document]) -> list[Document]:
    """Clean pages, removing blank pages and recurring boundary lines per PDF.

    Repeated headers/footers are a heuristic: only the first and last lines
    of multiline pages are considered, across at least three pages and a
    strict majority of the source's nonempty pages. Image-only pages need OCR
    before this step. Original documents and metadata are left untouched.
    """
    page_number = re.compile(
        r"(?:\d+|(?:page|página)\s+\d+(?:\s+(?:of|de)\s+\d+)?|\d+\s*/\s*\d+)",
        re.IGNORECASE,
    )
    pages: list[tuple[Document, list[str]]] = []
    boundaries: dict[str, Counter] = defaultdict(Counter)
    page_counts: Counter = Counter()
    for document in documents:
        lines = [" ".join(line.split()) for line in document.page_content.splitlines()]
        lines = [line for line in lines if line]
        source = document.metadata.get("source")
        pages.append((document, lines))
        if source and lines:
            page_counts[source] += 1
            if len(lines) > 1:
                boundaries[source].update({lines[0], lines[-1]})

    cleaned: list[Document] = []
    for document, lines in pages:
        source = document.metadata.get("source")
        content_lines = []
        for index, line in enumerate(lines):
            if index in (0, len(lines) - 1):
                if page_number.fullmatch(line):
                    continue
                count = boundaries[source][line] if source else 0
                if count >= 3 and count > page_counts[source] / 2:
                    continue
            content_lines.append(line)
        content = "\n".join(content_lines)
        if content:
            cleaned.append(Document(page_content=content, metadata=document.metadata.copy()))
    return cleaned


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
