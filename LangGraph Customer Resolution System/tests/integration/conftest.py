import pytest

import customer_resolution.nodes as nodes_module
from customer_resolution.llm_schemas import ResolutionDecision, TriageDecision


class _FakeResponse:
    def __init__(self, output_parsed):
        self.output_parsed = output_parsed


@pytest.fixture
def mock_llm(monkeypatch):
    """Stubs the OpenAI boundary so graph tests are deterministic and offline.

    Mutate the returned dict before invoking the graph to control what the
    triage and resolution nodes "decide".
    """
    settings = {
        "category": "billing",
        "recommended_action": "refund_duplicate_charge",
        "explanation": "Confirmed duplicate charge.",
    }

    def fake_parse(*, model, input, text_format):
        if text_format is TriageDecision:
            return _FakeResponse(TriageDecision(category=settings["category"]))

        if text_format is ResolutionDecision:
            return _FakeResponse(
                ResolutionDecision(
                    recommended_action=settings["recommended_action"],
                    explanation=settings["explanation"],
                )
            )

        raise AssertionError(f"Unexpected text_format: {text_format}")

    monkeypatch.setattr(nodes_module.client.responses, "parse", fake_parse)

    return settings
