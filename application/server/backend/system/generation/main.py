"""Interactive entry point for testing grounded answers."""

from system.retrieval.answer import answer_question


def main() -> None:
    try:
        question = input("Enter your question: ").strip()
        print("Generating answer...", flush=True)
        received_tokens = False

        def show_token(token: str) -> None:
            nonlocal received_tokens
            received_tokens = True
            print(token, end="", flush=True)

        answer = answer_question(question, on_token=show_token)
    except (EOFError, KeyboardInterrupt):
        print("\nGeneration cancelled.")
        return
    except Exception as error:
        raise SystemExit(f"Answer generation failed: {error}") from error
    if received_tokens:
        _, separator, sources = answer.rpartition("\n\nRetrieved sources:\n")
        print(f"{separator}{sources}" if separator else "")
    else:
        print(f"\n{answer}")


if __name__ == "__main__":
    main()
