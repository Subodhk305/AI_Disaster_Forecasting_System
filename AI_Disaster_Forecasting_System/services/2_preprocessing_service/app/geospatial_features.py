"""
Geospatial Feature Engineering
"""
import numpy as np

def calculate_distance(lat1, lon1, lat2, lon2):
    """Haversine distance in km"""
    R = 6371  # Earth radius in km
    
    phi1 = np.radians(lat1)
    phi2 = np.radians(lat2)
    delta_phi = np.radians(lat2 - lat1)
    delta_lambda = np.radians(lon2 - lon1)
    
    a = np.sin(delta_phi/2)**2 + np.cos(phi1) * np.cos(phi2) * np.sin(delta_lambda/2)**2
    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1-a))
    
    return R * c

def extract_geospatial_features(lat, lon):
    """Extract geospatial features"""
    features = {
        'latitude': lat,
        'longitude': lon,
        'is_coastal': is_near_coast(lat, lon),
        'elevation': get_elevation(lat, lon),
        # Add more features
    }
    return features

def is_near_coast(lat, lon, threshold_km=50):
    """Check if location is near coast"""
    # Simplified - in production use actual coastline data
    return False

def get_elevation(lat, lon):
    """Get elevation for location"""
    # In production, use DEM data
    return 0.0
