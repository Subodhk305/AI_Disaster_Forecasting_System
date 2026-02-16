"""Evaluate optimization performance"""

def calculate_metrics(optimization_result, baseline_cost, baseline_time):
    """Calculate performance metrics"""
    cost_reduction = (baseline_cost - optimization_result['total_cost']) / baseline_cost
    time_improvement = (baseline_time - optimization_result['total_time_hours']) / baseline_time
    
    return {
        "cost_reduction_percent": cost_reduction * 100,
        "time_improvement_percent": time_improvement * 100,
        "demand_satisfaction": optimization_result['demand_satisfaction_rate'],
        "solve_time": optimization_result['solve_time_seconds']
    }
