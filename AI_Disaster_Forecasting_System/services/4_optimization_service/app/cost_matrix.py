"""Calculate cost and distance matrices"""
import numpy as np

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance in km"""
    R = 6371
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    delta_phi = np.radians(lat2 - lat1)
    delta_lambda = np.radians(lon2 - lon1)
    
    a = np.sin(delta_phi/2)**2 + np.cos(phi1) * np.cos(phi2) * np.sin(delta_lambda/2)**2
    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1-a))
    
    return R * c

def calculate_distance_matrix(depots, areas):
    """Calculate distance matrix"""
    matrix = []
    for depot in depots:
        row = []
        for area in areas:
            dist = haversine_distance(
                depot.latitude, depot.longitude,
                area.latitude, area.longitude
            )
            row.append(dist)
        matrix.append(row)
    return matrix

def calculate_cost_matrix(distance_matrix, cost_per_km=2.5):
    """Calculate cost matrix from distance"""
    return [[d * cost_per_km for d in row] for row in distance_matrix]
