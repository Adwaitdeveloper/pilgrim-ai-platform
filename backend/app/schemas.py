from pydantic import BaseModel, Field
from typing import List, Optional

class TicketRequest(BaseModel):
    text: str = Field(min_length=5, max_length=5000)
    product_ids: List[str] = []

class BundleRequest(BaseModel):
    concern: str = "hydration"
    budget_inr: float = Field(default=1500, ge=0, le=100000)
    target_margin_pct: float = Field(default=55, ge=0, le=95)
    discount_pct: float = Field(default=5, ge=0, le=50)
    product_ids: List[str] = []

class PipelineRequest(BaseModel):
    dataset: str = "catalog"

class SearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=1000)
    limit: int = Field(default=5, ge=1, le=20)

class EvaluationRequest(BaseModel):
    dataset_version: str = "demo-v1"

class RoiRequest(BaseModel):
    monthly_tickets: int = Field(default=1000, ge=0, le=10000000)
    automation_rate_pct: float = Field(default=35, ge=0, le=100)
    minutes_per_ticket: float = Field(default=6, ge=0, le=240)
    hourly_cost_inr: float = Field(default=250, ge=0, le=100000)
    monthly_ai_cost_inr: float = Field(default=1200, ge=0, le=10000000)
    incremental_contribution_inr: float = Field(default=0, ge=0, le=100000000)
