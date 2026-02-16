"""Route Planning Module"""
import numpy as np

def plan_route(lat1, lon1, lat2, lon2):
    """Plan route coordinates (simplified straight line)"""
    # In production: use actual routing API (OSRM, Google Routes, etc.)
    num_points = 10
    lats = np.linspace(lat1, lat2, num_points)
    lons = np.linspace(lon1, lon2, num_points)
    return [[lon, lat] for lon, lat in zip(lons, lats)]
