import json
from pathlib import Path

TEMPLATES = [
    # Theme 1: Room Cleanliness (20 reviews)
    ("cleanliness", "negative", "The bathroom floor was sticky and the bedsheets had stains."),
    ("cleanliness", "positive", "Spotless room! Housekeeping did an amazing job every morning."),
    ("cleanliness", "negative", "Found dust on the AC vents and hair in the shower drain."),
    ("cleanliness", "neutral", "Room was reasonably clean, though the carpet looked a bit worn."),
    # Theme 2: Staff & Service (20 reviews)
    ("service", "positive", "The front desk staff was warm, polite, and helped us book a cab."),
    ("service", "negative", "Room service took 55 minutes and the waiter seemed annoyed."),
    ("service", "positive", "Concierge went above and beyond for our anniversary dinner."),
    ("service", "negative", "Called reception twice for towels; nobody answered. Call me at +91 9820112233."),
    # Theme 3: Food & Dining (20 reviews)
    ("food", "positive", "The breakfast buffet had fresh dosa, fruit, and great filter coffee."),
    ("food", "negative", "Dinner curry was overly salty and arrived lukewarm."),
    ("food", "mixed", "Desserts were fantastic, but the main course portions were tiny."),
    ("food", "negative", "Vegetarian options were very limited at the rooftop restaurant."),
    # Theme 4: Wi-Fi & Connectivity (20 reviews)
    ("wifi", "negative", "Wi-Fi kept disconnecting every 10 minutes during my Zoom calls."),
    ("wifi", "positive", "Fast, reliable Wi-Fi throughout the lobby and 4th-floor rooms."),
    ("wifi", "negative", "Zero signal in Room 308. Email me at guest.rahul@example.com for details."),
    ("wifi", "neutral", "Wi-Fi is fine for browsing, but too slow for video streaming."),
    # Theme 5: Check-in & Billing (20 reviews)
    ("billing", "negative", "Check-in took 40 minutes even though we pre-booked online."),
    ("billing", "positive", "Smooth, contactless check-in and accurate invoice at checkout."),
    ("billing", "negative", "They added a mini-bar charge we never used and argued at checkout."),
    ("billing", "neutral", "Check-in was average; took about 15 minutes during peak hours."),
]


def generate() -> None:
    reviews = []
    for i in range(100):
        theme, sentiment, text = TEMPLATES[i % len(TEMPLATES)]
        batch_num = (i // len(TEMPLATES)) + 1
        reviews.append(
            {
                "review_id": f"REV-{i + 1:03d}",
                "rating": 5 if sentiment == "positive" else (3 if sentiment in {"neutral", "mixed"} else 2),
                "source": "public_hotel_reviews",
                "text": f"{text} (Stay #{batch_num})",
                "ground_truth_theme": theme,
            }
        )

    out_path = Path(__file__).resolve().parent / "reviews_100.json"
    out_path.write_text(json.dumps(reviews, indent=2), encoding="utf-8")
    print(f"Generated {len(reviews)} reviews at {out_path}")


if __name__ == "__main__":
    generate()