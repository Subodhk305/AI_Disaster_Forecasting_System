"""
Linear Programming Optimization Service
Minimizes cost and response time for resource allocation

Based on research paper constraints:
- Σ xij ≤ Supply_i (supply constraint)
- Σ xij ≥ Demand_j (demand constraint)
- Minimize: α * Cost + β * Time
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict
import pulp
import numpy as np
from datetime import datetime
import time as time_module

from cost_matrix import calculate_cost_matrix, calculate_distance_matrix
from route_planner import plan_route

app = FastAPI(title="Optimization Service")

class ResourceRequirement(BaseModel):
    medical: int
    food: int
    water: int
    shelter: int
    personnel: int

class AffectedArea(BaseModel):
    latitude: float
    longitude: float
    population: int
    severity: float
    requirements: ResourceRequirement

class Depot(BaseModel):
    id: int
    name: str
    latitude: float
    longitude: float
    capacity_medical: int
    capacity_food: int
    capacity_water: int
    capacity_shelter: int
    capacity_personnel: int
    current_medical: int
    current_food: int
    current_water: int
    current_shelter: int
    current_personnel: int

class OptimizationRequest(BaseModel):
    optimization_id: str
    prediction_id: str
    affected_areas: List[AffectedArea]
    depots: List[Dict]
    cost_weight: float = 0.6
    time_weight: float = 0.4

@app.post("/optimize")
async def optimize_allocation(request: OptimizationRequest):
    """
    Solve resource allocation problem using Linear Programming
    
    Objective: Minimize α * TotalCost + β * TotalTime
    Subject to:
        - Supply constraints: allocation ≤ available inventory
        - Demand constraints: allocation ≥ required resources
    """
    start_time = time_module.time()
    
    try:
        # Parse depots
        depots = [Depot(**d) for d in request.depots]
        
        # Calculate distance and cost matrices
        distance_matrix = calculate_distance_matrix(depots, request.affected_areas)
        cost_matrix = calculate_cost_matrix(distance_matrix)
        
        # Resource types
        resource_types = ['medical', 'food', 'water', 'shelter', 'personnel']
        
        # Create LP problem
        prob = pulp.LpProblem("Resource_Allocation", pulp.LpMinimize)
        
        # Decision variables: x[i,j,r] = amount of resource r from depot i to area j
        x = {}
        for i, depot in enumerate(depots):
            for j, area in enumerate(request.affected_areas):
                for r in resource_types:
                    x[i, j, r] = pulp.LpVariable(f"x_{i}_{j}_{r}", lowBound=0, cat='Integer')
        
        # Objective function: Minimize weighted cost + time
        total_cost = pulp.lpSum([
            x[i, j, r] * cost_matrix[i][j]
            for i in range(len(depots))
            for j in range(len(request.affected_areas))
            for r in resource_types
        ])
        
        total_time = pulp.lpSum([
            x[i, j, r] * distance_matrix[i][j] / 60  # Assume 60 km/h average speed
            for i in range(len(depots))
            for j in range(len(request.affected_areas))
            for r in resource_types
        ])
        
        prob += request.cost_weight * total_cost + request.time_weight * total_time
        
        # Supply constraints
        for i, depot in enumerate(depots):
            for r in resource_types:
                available = getattr(depot, f"capacity_{r}") - getattr(depot, f"current_{r}")
                prob += pulp.lpSum([x[i, j, r] for j in range(len(request.affected_areas))]) <= available
        
        # Demand constraints
        for j, area in enumerate(request.affected_areas):
            for r in resource_types:
                required = getattr(area.requirements, r)
                prob += pulp.lpSum([x[i, j, r] for i in range(len(depots))]) >= required
        
        # Solve
        solver = pulp.PULP_CBC_CMD(msg=False, timeLimit=20)
        prob.solve(solver)
        
        solve_time = time_module.time() - start_time
        
        if prob.status != pulp.LpStatusOptimal:
            raise HTTPException(status_code=500, detail="Optimization failed to find solution")
        
        # Extract solution
        allocations = []
        total_cost_value = 0
        total_time_value = 0
        
        for i, depot in enumerate(depots):
            for j, area in enumerate(request.affected_areas):
                allocation_resources = {}
                has_allocation = False
                
                for r in resource_types:
                    amount = int(x[i, j, r].varValue or 0)
                    allocation_resources[r] = amount
                    if amount > 0:
                        has_allocation = True
                
                if has_allocation:
                    cost = sum(allocation_resources.values()) * cost_matrix[i][j]
                    distance = distance_matrix[i][j]
                    time_hours = distance / 60
                    
                    # Plan route
                    route = plan_route(
                        depot.latitude, depot.longitude,
                        area.latitude, area.longitude
                    )
                    
                    allocations.append({
                        "depot_id": depot.id,
                        "depot_name": depot.name,
                        "area_index": j,
                        "resources": allocation_resources,
                        "cost": cost,
                        "distance_km": distance,
                        "estimated_time_hours": time_hours,
                        "route_coordinates": route
                    })
                    
                    total_cost_value += cost
                    total_time_value += time_hours
        
        # Calculate demand satisfaction rate
        total_demand = sum([
            sum([getattr(area.requirements, r) for r in resource_types])
            for area in request.affected_areas
        ])
        
        total_allocated = sum([
            sum([alloc['resources'][r] for r in resource_types])
            for alloc in allocations
        ])
        
        demand_satisfaction = total_allocated / total_demand if total_demand > 0 else 0
        
        return {
            "optimization_id": request.optimization_id,
            "prediction_id": request.prediction_id,
            "total_cost": total_cost_value,
            "total_time_hours": total_time_value,
            "allocations": allocations,
            "demand_satisfaction_rate": demand_satisfaction,
            "solve_time_seconds": solve_time,
            "method": "Linear Programming (PuLP/CBC)",
            "created_at": datetime.now().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "healthy"}
