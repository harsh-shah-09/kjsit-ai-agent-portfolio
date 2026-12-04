import json
from datetime import UTC, datetime
from pathlib import Path

from .summariser import ReviewSummariser


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    reviews_path = base_dir / "data" / "reviews_100.json"
    audit_path = base_dir / "data" / "approved_responses.json"

    summariser = ReviewSummariser()
    reviews, redactions = summariser.load_and_scrub(reviews_path)
    print(f"Loaded {len(reviews)} reviews. Scrubbed {redactions} PII entities before API call.")
    print("Grouping reviews into themes and drafting responses via Gemini...\n")

    report = summariser.summarize(reviews)
    audit_log = {
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "total_reviews_analyzed": report.total_reviews_analyzed,
        "pii_redactions_before_llm": redactions,
        "decisions": [],
    }

    for idx, theme in enumerate(report.themes, start=1):
        print("=" * 60)
        print(f"THEME {idx}: {theme.theme_name} ({theme.review_count} reviews)")
        print(
            f"Sentiment: +{theme.positive_count} / -{theme.negative_count} / ~{theme.neutral_or_mixed_count}"
        )
        print(f"Sample IDs: {', '.join(theme.sample_review_ids)}")
        print("Key Takeaways:")
        for point in theme.key_takeaways:
            print(f"  - {point}")
        print(f"\nAI Draft Response:\n  {theme.draft_response}\n")

        while True:
            choice = input("Action — [A]pprove, [E]dit, [R]eject: ").strip().lower()
            if choice in {"a", "e", "r"}:
                break
            print("Invalid choice. Enter A, E, or R.")

        if choice == "a":
            status = "approved"
            final_text = theme.draft_response
        elif choice == "e":
            status = "edited_and_approved"
            final_text = input("Enter your edited response: ").strip() or theme.draft_response
        else:
            status = "rejected"
            final_text = ""

        audit_log["decisions"].append(
            {
                "theme": theme.theme_name,
                "status": status,
                "ready_to_publish": status in {"approved", "edited_and_approved"},
                "original_draft": theme.draft_response,
                "final_response": final_text,
                "reviewed_at_utc": datetime.now(UTC).isoformat(),
            }
        )

    audit_path.write_text(json.dumps(audit_log, indent=2), encoding="utf-8")
    print(f"\nHuman-in-the-loop review complete. Audit log saved to {audit_path}")


if __name__ == "__main__":
    main()