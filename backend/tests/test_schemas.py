import pytest
from pydantic import ValidationError

from app.schemas.predict import PredictRequest, PredictResponse


def test_predict_request_accepts_valid_text():
    req = PredictRequest(text="Wildfire spreading fast near the highway")
    assert req.text == "Wildfire spreading fast near the highway"


def test_predict_request_rejects_empty_text():
    with pytest.raises(ValidationError):
        PredictRequest(text="")


def test_predict_response_label_matches_is_disaster():
    resp = PredictResponse(text="x", is_disaster=True, label="disaster", score=0.87)
    assert resp.is_disaster is True
    assert resp.label == "disaster"
    assert resp.score == 0.87


def test_predict_response_rejects_score_out_of_range():
    with pytest.raises(ValidationError):
        PredictResponse(text="x", is_disaster=True, label="disaster", score=1.5)
