import os

import pytest
import vcr

from classifier import CATEGORIES, classify_ticket

# Five made-up support tickets to classify
TICKETS = {
    "charged_twice": "I was charged twice for my subscription this month.",
    "export_crash": "The app crashes every time I click the export button.",
    "reset_password": "I can't log in and the password reset email never arrives.",
    "refund": "How do I get a refund for the annual plan?",
    "dark_mode": "Do you have a dark mode?",
}


@pytest.mark.parametrize("name", TICKETS)
def test_returns_known_category(name):
    with vcr.use_cassette(
        f"cassettes/{name}.yaml",
        match_on=["method", "scheme", "host", "port", "path", "query", "body"],  # a changed prompt misses
        filter_headers=["authorization"],  # keep the API key out of the cassette
        record_mode="none" if os.environ.get("CI") else "once",  # never record in CI
    ):
        assert classify_ticket(TICKETS[name]) in CATEGORIES
