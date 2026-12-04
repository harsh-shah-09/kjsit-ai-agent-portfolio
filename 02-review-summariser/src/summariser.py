import json
from pathlib import Path

from pydantic import BaseModel, Field

from shared.gemini_client import GeminiClient
from shared.pii_scrubber import scrub_pii

SYSTEM_INSTRUCTION = """You are a Senior Hospitality Operations Analyst.
Your task is to analyze public hotel/restaurant reviews, group them into clear themes, and draft polite public responses.
Rules:
1. Group all reviews into distinct, non-overlapping themes (e.g., Room Cleanliness, Staff & Service, Food & Dining, Wi-Fi & Connectivity, Check-in & Billing).
2. Accurately count positive, negative, and neutral/mixed mentions per theme based ONLY on the provided reviews.
3. For each theme, list at least 3 representative review_ids (e.g., "REV-001").
4. Draft one polite, empathetic, brand-safe public response per theme:
   - Thank guests for their feedback.
   - Acknowledge specific issues raised in that theme.
   - NEVER promise unauthorized refunds, free nights, or discounts.
   - NEVER include any personal data (names, emails, phone numbers).
"""


class ThemeCluster(BaseModel):
    theme_name: str = Field(description="Clear theme title.")
    review_count: int = Field(description="Approximate number of reviews in this theme.")
    positive_count: int = Field(description="Count of positive reviews in this theme.")
    negative_count: int = Field(description="Count of negative reviews in this theme.")
    neutral_or_mixed_count: int = Field(description="Count of neutral or mixed reviews.")
    sample_review_ids: list[str] = Field(description="Representative review IDs from the input.")
    key_takeaways: list[str] = Field(description="2-3 concise bullet takeaways for management.")
    draft_response: str = Field(description="Polite, brand-safe response awaiting human approval.")


class ReviewSummaryReport(BaseModel):
    total_reviews_analyzed: int
    themes: list[ThemeCluster]


class ReviewSummariser:
    def __init__(self, client: GeminiClient | None = None):
        self.client = client or GeminiClient()

    def load_and_scrub(self, reviews_path: str | Path) -> tuple[list[dict], int]:
        raw_reviews = json.loads(Path(reviews_path).read_text(encoding="utf-8"))
        scrubbed_reviews = []
        total_redactions = 0

        for rev in raw_reviews:
            clean_text, count = scrub_pii(rev["text"])
            total_redactions += count
            scrubbed_reviews.append(
                {
                    "review_id": rev["review_id"],
                    "rating": rev["rating"],
                    "text": clean_text,
                }
            )
        return scrubbed_reviews, total_redactions

    def summarize(self, reviews: list[dict]) -> ReviewSummaryReport:
        formatted = "\n".join(
            f"[{r['review_id']} | {r['rating']}★] {r['text']}" for r in reviews
        )
        prompt = (
            f"Analyze these {len(reviews)} public reviews, group them into themes, "
            f"and draft polite responses for human approval:\n\n{formatted}"
        )

        return self.client.generate(
            prompt=prompt,
            system_instruction=SYSTEM_INSTRUCTION,
            response_schema=ReviewSummaryReport,
            temperature=0.2,
            scrub_input=False,  # Already scrubbed in load_and_scrub
        )