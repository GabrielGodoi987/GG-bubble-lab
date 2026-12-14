"""Interactive entry point for testing grounded answers."""

from system.retrieval.answer import answer_question


def main() -> None:
    try:
        question = input("Enter your question: ").strip()
        print("Generating answer...", flush=True)
        answer = answer_question(question)
    except (EOFError, KeyboardInterrupt):
        print("\nGeneration cancelled.")
        return
    except Exception as error:
        raise SystemExit(f"Answer generation failed: {error}") from error
    print(f"\n{answer}")


if __name__ == "__main__":
    main()
