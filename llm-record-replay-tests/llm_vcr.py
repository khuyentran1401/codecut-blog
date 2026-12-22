"""VCR.py settings for LLM calls: match on what the model sees, hide the key."""

import json
import os

import vcr


def llm_request(r1, r2):
    """Match two requests on the fields that change the model's answer."""

    def answer_fields(request):
        body = json.loads(request.body)
        return {key: body.get(key) for key in ("model", "messages", "temperature", "max_tokens")}

    assert answer_fields(r1) == answer_fields(r2)


llm_vcr = vcr.VCR(
    cassette_library_dir="cassettes",
    filter_headers=["authorization", "x-api-key"],
    record_mode="none" if os.environ.get("CI") else "once",
    match_on=["method", "host", "path", "llm_request"],
)
llm_vcr.register_matcher("llm_request", llm_request)
