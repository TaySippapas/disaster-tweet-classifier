from typing import Literal

from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    text: str = Field(min_length=1)


class PredictResponse(BaseModel):
    text: str
    is_disaster: bool
    label: Literal["disaster", "not disaster"]
