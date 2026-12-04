from shared.pii_scrubber import scrub_pii


def test_scrub_pii_redacts_email_and_phone():
    raw = "Contact Rahul at rahul.sharma@kjsit.edu.in or +91 9876543210."
    cleaned, count = scrub_pii(raw)
    assert "[REDACTED_EMAIL]" in cleaned
    assert "[REDACTED_PHONE]" in cleaned
    assert "rahul.sharma@kjsit.edu.in" not in cleaned
    assert count == 2


def test_scrub_pii_clean_text_unchanged():
    raw = "What are the library timings for the IT department?"
    cleaned, count = scrub_pii(raw)
    assert cleaned == raw
    assert count == 0