from fastapi import APIRouter, Depends

from app.schemas.predict import PredictRequest, PredictResponse
from app.services.classifier import ClassifierService, get_classifier

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/predict", response_model=PredictResponse)
def predict(
    request: PredictRequest,
    classifier: ClassifierService = Depends(get_classifier),
):
    return classifier.predict(request.text)
