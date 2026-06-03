from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class ScanRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=4000, description="Prompt to analyze")


class ThreatHit(BaseModel):
    id: str
    label: str
    severity: str


class AIResult(BaseModel):
    risk_score: int
    classification: str
    attack_vectors: List[str]
    explanation: str
    recommendation: str


class ScanResponse(BaseModel):
    scan_id: str
    blocked: bool
    overall_severity: str
    firewall_hits: List[ThreatHit]
    ai_result: AIResult
    timestamp: str


class StatsResponse(BaseModel):
    total: int
    blocked: int
    passed: int
    pass_rate: float
    severity_breakdown: dict
    top_attack_vectors: List[dict]
