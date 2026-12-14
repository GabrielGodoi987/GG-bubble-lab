"""Interactive entry point for testing retrieval."""

from system.retrieval.retriever.retriever import vector_search


def main() -> None:
    try:
        query = input("Enter your question: ").strip()
        results = vector_search(query)
    except (EOFError, KeyboardInterrupt):
        print("\nSearch cancelled.")
        return
    except Exception as error:
        raise SystemExit(f"Search failed: {error}") from error
    if not results:
        print("No passages met the relevance threshold.")
        return
    for index, result in enumerate(results, 1):
        print(f"\n{index}. ID: {result.id}")
        print(
            f"Relevance score: {result.metadata['relevance_score']:.6f} | Threshold: {result.metadata['score_threshold']:.6f}"
        )
        print(f"Source: {result.metadata.get('source', 'not provided')}")
        print(result.page_content)


if __name__ == "__main__":
    main()
