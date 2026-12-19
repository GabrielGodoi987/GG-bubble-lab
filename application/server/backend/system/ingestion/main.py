"""Run the complete document ingestion pipeline."""

from system.ingestion.chroma_storage import (
    document_is_stored,
    document_key,
    get_collection,
    store_embeddings,
)
from system.ingestion.data_ingestion_pipeline import (
    document_chunking,
    embbed_chunks,
    get_documents_content,
    load_documents,
)


def main() -> None:
    print("Loading documents...", flush=True)
    documents = load_documents()
    if not documents:
        raise SystemExit("No documents were loaded. Check the errors above.")

    documents = get_documents_content(documents)
    if not documents:
        raise SystemExit("No text remains after cleaning. Image-only PDFs require OCR.")

    collection = get_collection()
    for document in documents:
        key = document_key(document)
        chunks = document_chunking([document])
        if not chunks:
            print(f"Skipping empty document: {key}", flush=True)
            continue
        if document_is_stored(collection, key, len(chunks)):
            print(f"Document already stored: {key}", flush=True)
            continue

        print(f"Processing document {key}: {len(chunks)} chunks.", flush=True)
        embedded_chunks = embbed_chunks(
            chunks,
            on_progress=lambda done, total: print(
                f"Embeddings generated: {done}/{total}", flush=True
            ),
        )
        store_embeddings(collection, key, embedded_chunks)
        print(f"Document stored: {key}", flush=True)


if __name__ == "__main__":
    main()
