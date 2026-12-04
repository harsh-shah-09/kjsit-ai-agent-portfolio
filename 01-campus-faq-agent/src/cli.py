from pathlib import Path

from .agent import CampusFAQAgent


def main() -> None:
    docs_dir = Path(__file__).resolve().parent.parent / "data" / "docs"
    agent = CampusFAQAgent(docs_dir=docs_dir)

    print("Campus FAQ Agent Ready (type 'exit' to quit)\n")
    while True:
        question = input("Ask a question: ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue

        result = agent.ask(question)
        print(f"\nAnswer: {result.answer}")
        if result.citations:
            print(f"Sources: {', '.join(result.citations)}")
        print("-" * 50)


if __name__ == "__main__":
    main()