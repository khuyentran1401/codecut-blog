import pytest
from vcr.errors import CannotOverwriteExistingCassetteException

import classifier
from classifier import CATEGORIES, classify_ticket
from llm_vcr import llm_vcr

TICKETS = {
    "charged_twice": "I was charged twice for my subscription this month.",
    "export_crash": "The app crashes every time I click the export button.",
    "reset_password": "I can't log in and the password reset email never arrives.",
    "refund": "How do I get a refund for the annual plan?",
    "dark_mode": "Do you have a dark mode?",
}


@pytest.mark.parametrize("name", TICKETS)
def test_returns_known_category(name):
    with llm_vcr.use_cassette(f"{name}.yaml"):
        assert classify_ticket(TICKETS[name]) in CATEGORIES


def test_billing_ticket():
    with llm_vcr.use_cassette("charged_twice.yaml"):
        assert classify_ticket(TICKETS["charged_twice"]) == "billing"


def test_changed_prompt_misses_the_recording(monkeypatch):
    monkeypatch.setattr(classifier, "PROMPT", classifier.PROMPT + " Answer in French.")
    with llm_vcr.use_cassette("charged_twice.yaml", record_mode="none"):
        with pytest.raises(CannotOverwriteExistingCassetteException):
            classify_ticket(TICKETS["charged_twice"])
