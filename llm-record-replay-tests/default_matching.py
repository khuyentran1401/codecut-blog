"""What VCR.py does with default settings: replays the old answer and saves the key."""

from pathlib import Path

import vcr

import classifier
from classifier import classify_ticket

cassette = Path("demo_cassettes/default.yaml")
cassette.unlink(missing_ok=True)
ticket = "I was charged twice for my subscription this month."

with vcr.use_cassette(str(cassette)):
    print("Recorded:", classify_ticket(ticket))

classifier.PROMPT += " Answer in French."
with vcr.use_cassette(str(cassette)):
    print("Changed prompt:", classify_ticket(ticket))

print("API key in cassette:", "sk-demo-SECRET-key" in cassette.read_text())
