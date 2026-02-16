"""
Resource Optimization Schemas
"""
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime

class ResourceRequirement(BaseModel):
    medical: int = 0
    food: int = 0
    water: int = 0
    shelter: int = 0
    personnel: int = 0

class AffectedArea(BaseModel):
    latitude: float
    longitude: float
    population: int
    severity: float
    requirements: ResourceRequirement

class DepotInfo(BaseModel):
    depot_id: int
    name: str
    latitude: float
    longitude: float

class OptimizationRequest(BaseModel):
    prediction_id: str
    affected_areas: List[AffectedArea]
    available_depots: Optional[List[int]] = None  # If None, use all
    cost_weight: float = 0.6
    time_weight: float = 0.4

class AllocationDetail(BaseModel):
    depot_id: int
    depot_name: str
    area_index: int
    resources: ResourceRequirement
    cost: float
    distance_km: float
    estimated_time_hours: float
    route_coordinates: List[List[float]]

class OptimizationResponse(BaseModel):
    optimization_id: str
    prediction_id: str
    total_cost: float
    total_time_hours: float
    allocations: List[AllocationDetail]
    demand_satisfaction_rate: float
    solve_time_seconds: float
    method: str
    created_at: datetime
