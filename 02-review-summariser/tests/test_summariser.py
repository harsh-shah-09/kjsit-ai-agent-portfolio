from pathlib import Path
from unittest.mock import MagicMock

from src.summariser import ReviewSummariser

REVIEWS_PATH = Path(__file__).resolve().parent.parent / "data" / "reviews_100.json"


def test_load_and_scrub_redacts_all_embedded_pii():
    summariser = ReviewSummariser(client=MagicMock())
    reviews, redactions = summariser.load_and_scrub(REVIEWS_PATH)

    assert len(reviews) == 100
    assert redactions == 10
    for rev in reviews:
        assert "guest.rahul@example.com" not in rev["text"]
        assert "9820112233" not in rev["text"]