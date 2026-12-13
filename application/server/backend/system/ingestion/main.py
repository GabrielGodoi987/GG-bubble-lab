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
    load_documents,
)

TOPICS = ["Economic bubble", "Tulip mania", "Dot-com bubble"]


def main() -> None:
    print("Carregando documentos...", flush=True)
    documents = load_documents(TOPICS)
    if not documents:
        raise SystemExit("Nenhum documento foi carregado. Verifique os erros acima.")

    collection = get_collection()
    for document in documents:
        key = document_key(document)
        chunks = document_chunking([document])
        if not chunks:
            print(f"Documento vazio ignorado: {key}", flush=True)
            continue
        if document_is_stored(collection, key, len(chunks)):
            print(f"Documento já armazenado: {key}", flush=True)
            continue

        print(f"Processando documento {key}: {len(chunks)} chunks.", flush=True)
        embedded_chunks = embbed_chunks(
            chunks,
            on_progress=lambda done, total: print(
                f"Embeddings gerados: {done}/{total}", flush=True
            ),
        )
        store_embeddings(collection, key, embedded_chunks)
        print(f"Documento armazenado: {key}", flush=True)


if __name__ == "__main__":
    main()
