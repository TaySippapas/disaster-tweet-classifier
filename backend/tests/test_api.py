import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.predict import PredictResponse
from app.services.classifier import get_classifier


class FakeClassifier:
    def predict(self, text: str) -> PredictResponse:
        is_disaster = "fire" in text.lower()
        return PredictResponse(
            text=text,
            is_disaster=is_disaster,
            label="disaster" if is_disaster else "not disaster",
            score=0.93 if is_disaster else 0.07,
        )


@pytest.fixture
def client():
    app.dependency_overrides[get_classifier] = lambda: FakeClassifier()
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_health_returns_200(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_predict_returns_200_on_valid_input(client):
    response = client.post("/predict", json={"text": "There is a huge fire downtown"})
    assert response.status_code == 200
    body = response.json()
    assert body["is_disaster"] is True
    assert body["label"] == "disaster"
    assert body["score"] == 0.93


def test_predict_returns_422_on_empty_text(client):
    response = client.post("/predict", json={"text": ""})
    assert response.status_code == 422
