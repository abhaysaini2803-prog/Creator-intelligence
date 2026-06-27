from pydantic import BaseModel, Field
from typing import List


class AnalyzeRequest(BaseModel):
    script: str = Field(
        ...,
        min_length=10,
        description="Content to analyze"
    )


class ScoresModel(BaseModel):
    hook_score: int = Field(..., ge=1, le=10)
    curiosity_score: int = Field(..., ge=1, le=10)
    emotional_impact_score: int = Field(..., ge=1, le=10)
    retention_score: int = Field(..., ge=1, le=10)
    virality_score: int = Field(..., ge=1, le=10)


class AnalysisResponse(BaseModel):
    scores: ScoresModel
    hook_suggestions: List[str]
    weakness_explanation: str