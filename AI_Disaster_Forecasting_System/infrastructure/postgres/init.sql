-- =====================================================
-- AI Disaster Forecasting System - Database Schema
-- PostgreSQL 15 + PostGIS 3.3
-- =====================================================

-- Enable PostGIS Extension
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;
CREATE EXTENSION IF NOT EXISTS fuzzystrmatch;
CREATE EXTENSION IF NOT EXISTS postgis_tiger_geocoder;

-- =====================================================
-- USERS & AUTHENTICATION
-- =====================================================

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('admin', 'operator', 'viewer')),
    full_name VARCHAR(100),
    organization VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    CONSTRAINT valid_email CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$')
);

CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_role ON users(role);

-- =====================================================
-- DISASTER TYPES
-- =====================================================

CREATE TABLE IF NOT EXISTS disaster_types (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    icon VARCHAR(50),
    color VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO disaster_types (name, description, icon, color) VALUES
('earthquake', 'Seismic events and ground shaking', 'earthquake', '#FF5252'),
('flood', 'River overflow and coastal flooding', 'water', '#2196F3'),
('hurricane', 'Tropical cyclones and typhoons', 'hurricane', '#9C27B0'),
('wildfire', 'Forest and brush fires', 'fire', '#FF9800'),
('tornado', 'Violent rotating columns of air', 'tornado', '#607D8B'),
('tsunami', 'Ocean waves caused by seismic activity', 'waves', '#00BCD4')
ON CONFLICT (name) DO NOTHING;

-- =====================================================
-- SEISMIC DATA (USGS)
-- =====================================================

CREATE TABLE IF NOT EXISTS seismic_events (
    id VARCHAR(50) PRIMARY KEY,
    magnitude DECIMAL(3,1) NOT NULL,
    depth DECIMAL(6,2),
    location GEOGRAPHY(POINT, 4326) NOT NULL,
    latitude DECIMAL(9,6),
    longitude DECIMAL(9,6),
    place TEXT,
    event_time TIMESTAMP NOT NULL,
    updated_time TIMESTAMP,
    status VARCHAR(20),
    magnitude_type VARCHAR(10),
    felt_reports INTEGER,
    cdi DECIMAL(3,1),  -- Community Decimal Intensity
    mmi DECIMAL(3,1),  -- Modified Mercalli Intensity
    tsunami BOOLEAN DEFAULT FALSE,
    significance INTEGER,
    data_source VARCHAR(50),
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT valid_magnitude CHECK (magnitude >= 0 AND magnitude <= 10),
    CONSTRAINT valid_depth CHECK (depth >= 0)
);

CREATE INDEX idx_seismic_location ON seismic_events USING GIST(location);
CREATE INDEX idx_seismic_time ON seismic_events(event_time);
CREATE INDEX idx_seismic_magnitude ON seismic_events(magnitude);

-- =====================================================
-- METEOROLOGICAL DATA (NOAA)
-- =====================================================

CREATE TABLE IF NOT EXISTS meteorological_data (
    id SERIAL PRIMARY KEY,
    station_id VARCHAR(50),
    location GEOGRAPHY(POINT, 4326),
    latitude DECIMAL(9,6),
    longitude DECIMAL(9,6),
    observation_time TIMESTAMP NOT NULL,
    temperature DECIMAL(5,2),  -- Celsius
    precipitation DECIMAL(6,2),  -- mm
    wind_speed DECIMAL(5,2),  -- m/s
    wind_direction DECIMAL(5,2),  -- degrees
    humidity DECIMAL(5,2),  -- percentage
    pressure DECIMAL(7,2),  -- hPa
    cloud_cover VARCHAR(50),
    weather_condition VARCHAR(100),
    data_source VARCHAR(50),
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_meteor_location ON meteorological_data USING GIST(location);
CREATE INDEX idx_meteor_time ON meteorological_data(observation_time);
CREATE INDEX idx_meteor_station ON meteorological_data(station_id);

-- =====================================================
-- SATELLITE IMAGERY (NASA MODIS)
-- =====================================================

CREATE TABLE IF NOT EXISTS satellite_imagery (
    id SERIAL PRIMARY KEY,
    image_id VARCHAR(100) UNIQUE NOT NULL,
    acquisition_time TIMESTAMP NOT NULL,
    satellite VARCHAR(50),
    sensor VARCHAR(50),
    bounds GEOGRAPHY(POLYGON, 4326),
    center_point GEOGRAPHY(POINT, 4326),
    resolution DECIMAL(10,2),  -- meters
    cloud_cover DECIMAL(5,2),  -- percentage
    file_path TEXT,
    file_size BIGINT,  -- bytes
    bands JSONB,  -- Array of available bands
    metadata JSONB,
    processing_level VARCHAR(20),
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_satellite_time ON satellite_imagery(acquisition_time);
CREATE INDEX idx_satellite_bounds ON satellite_imagery USING GIST(bounds);

-- =====================================================
-- HISTORICAL DISASTERS (EM-DAT)
-- =====================================================

CREATE TABLE IF NOT EXISTS historical_disasters (
    id SERIAL PRIMARY KEY,
    disaster_type VARCHAR(50) REFERENCES disaster_types(name),
    disaster_subtype VARCHAR(50),
    country VARCHAR(100),
    location GEOGRAPHY(POINT, 4326),
    latitude DECIMAL(9,6),
    longitude DECIMAL(9,6),
    start_date DATE,
    end_date DATE,
    deaths INTEGER,
    injured INTEGER,
    affected INTEGER,
    homeless INTEGER,
    total_affected INTEGER,
    total_damage_usd DECIMAL(15,2),
    insured_damage_usd DECIMAL(15,2),
    reconstruction_cost_usd DECIMAL(15,2),
    event_name TEXT,
    data_source VARCHAR(50) DEFAULT 'EM-DAT',
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT valid_dates CHECK (end_date IS NULL OR end_date >= start_date)
);

CREATE INDEX idx_hist_disaster_type ON historical_disasters(disaster_type);
CREATE INDEX idx_hist_location ON historical_disasters USING GIST(location);
CREATE INDEX idx_hist_dates ON historical_disasters(start_date, end_date);

-- =====================================================
-- AI PREDICTIONS
-- =====================================================

CREATE TABLE IF NOT EXISTS predictions (
    id VARCHAR(50) PRIMARY KEY,
    disaster_type VARCHAR(50) REFERENCES disaster_types(name),
    location GEOGRAPHY(POINT, 4326) NOT NULL,
    latitude DECIMAL(9,6),
    longitude DECIMAL(9,6),
    prediction_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    forecast_time TIMESTAMP,  -- When the disaster is predicted to occur
    time_window_days INTEGER,  -- Prediction window
    probability DECIMAL(5,4) NOT NULL CHECK (probability >= 0 AND probability <= 1),
    severity_score DECIMAL(5,4) CHECK (severity_score >= 0 AND severity_score <= 1),
    severity_class VARCHAR(20) CHECK (severity_class IN ('low', 'medium', 'high', 'extreme')),
    magnitude_estimate DECIMAL(5,2),
    confidence_lower DECIMAL(5,2),
    confidence_upper DECIMAL(5,2),
    affected_radius_km DECIMAL(8,2),
    model_version VARCHAR(20),
    features_used JSONB,
    shap_values JSONB,
    uncertainty_score DECIMAL(5,4),
    is_alerted BOOLEAN DEFAULT FALSE,
    alert_sent_at TIMESTAMP,
    created_by INTEGER REFERENCES users(id),
    CONSTRAINT valid_time_window CHECK (time_window_days > 0)
);

CREATE INDEX idx_pred_type ON predictions(disaster_type);
CREATE INDEX idx_pred_location ON predictions USING GIST(location);
CREATE INDEX idx_pred_time ON predictions(prediction_time);
CREATE INDEX idx_pred_probability ON predictions(probability);
CREATE INDEX idx_pred_severity ON predictions(severity_score);

-- =====================================================
-- RESOURCE DEPOTS
-- =====================================================

CREATE TABLE IF NOT EXISTS resource_depots (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    location GEOGRAPHY(POINT, 4326) NOT NULL,
    latitude DECIMAL(9,6),
    longitude DECIMAL(9,6),
    address TEXT,
    depot_type VARCHAR(50),
    capacity_medical INTEGER DEFAULT 0,
    capacity_food INTEGER DEFAULT 0,
    capacity_water INTEGER DEFAULT 0,
    capacity_shelter INTEGER DEFAULT 0,
    capacity_personnel INTEGER DEFAULT 0,
    current_medical INTEGER DEFAULT 0,
    current_food INTEGER DEFAULT 0,
    current_water INTEGER DEFAULT 0,
    current_shelter INTEGER DEFAULT 0,
    current_personnel INTEGER DEFAULT 0,
    operational_status VARCHAR(20) DEFAULT 'active' CHECK (operational_status IN ('active', 'inactive', 'maintenance')),
    contact_person VARCHAR(100),
    contact_phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_depot_location ON resource_depots USING GIST(location);
CREATE INDEX idx_depot_status ON resource_depots(operational_status);

-- =====================================================
-- RESOURCE ALLOCATIONS
-- =====================================================

CREATE TABLE IF NOT EXISTS resource_allocations (
    id VARCHAR(50) PRIMARY KEY,
    prediction_id VARCHAR(50) REFERENCES predictions(id) ON DELETE CASCADE,
    depot_id INTEGER REFERENCES resource_depots(id),
    allocation_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    medical_allocated INTEGER DEFAULT 0,
    food_allocated INTEGER DEFAULT 0,
    water_allocated INTEGER DEFAULT 0,
    shelter_allocated INTEGER DEFAULT 0,
    personnel_allocated INTEGER DEFAULT 0,
    total_cost DECIMAL(12,2),
    transport_cost DECIMAL(12,2),
    estimated_arrival_time TIMESTAMP,
    route_geometry GEOGRAPHY(LINESTRING, 4326),
    route_distance_km DECIMAL(8,2),
    optimization_method VARCHAR(50),
    solve_time_seconds DECIMAL(6,2),
    status VARCHAR(20) DEFAULT 'planned' CHECK (status IN ('planned', 'in_progress', 'completed', 'cancelled')),
    created_by INTEGER REFERENCES users(id)
);

CREATE INDEX idx_alloc_prediction ON resource_allocations(prediction_id);
CREATE INDEX idx_alloc_depot ON resource_allocations(depot_id);
CREATE INDEX idx_alloc_time ON resource_allocations(allocation_time);
CREATE INDEX idx_alloc_status ON resource_allocations(status);

-- =====================================================
-- MODEL EVALUATIONS
-- =====================================================

CREATE TABLE IF NOT EXISTS model_evaluations (
    id SERIAL PRIMARY KEY,
    model_name VARCHAR(100) NOT NULL,
    model_version VARCHAR(20),
    evaluation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    dataset_size INTEGER,
    train_size INTEGER,
    test_size INTEGER,
    precision_score DECIMAL(5,4),
    recall_score DECIMAL(5,4),
    f1_score DECIMAL(5,4),
    roc_auc_score DECIMAL(5,4),
    accuracy DECIMAL(5,4),
    confusion_matrix JSONB,
    class_metrics JSONB,
    training_time_seconds INTEGER,
    hyperparameters JSONB,
    feature_importance JSONB,
    notes TEXT
);

CREATE INDEX idx_eval_model ON model_evaluations(model_name);
CREATE INDEX idx_eval_date ON model_evaluations(evaluation_date);

-- =====================================================
-- SYSTEM LOGS & AUDIT TRAIL
-- =====================================================

CREATE TABLE IF NOT EXISTS system_logs (
    id SERIAL PRIMARY KEY,
    log_level VARCHAR(20),
    service_name VARCHAR(50),
    message TEXT,
    details JSONB,
    user_id INTEGER REFERENCES users(id),
    ip_address INET,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_logs_timestamp ON system_logs(timestamp);
CREATE INDEX idx_logs_level ON system_logs(log_level);
CREATE INDEX idx_logs_service ON system_logs(service_name);

-- =====================================================
-- ALERTS & NOTIFICATIONS
-- =====================================================

CREATE TABLE IF NOT EXISTS alerts (
    id SERIAL PRIMARY KEY,
    prediction_id VARCHAR(50) REFERENCES predictions(id),
    alert_type VARCHAR(50),
    severity VARCHAR(20) CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    title VARCHAR(200),
    message TEXT,
    affected_area GEOGRAPHY(POLYGON, 4326),
    population_affected INTEGER,
    recommended_actions TEXT,
    issued_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    acknowledged_by INTEGER REFERENCES users(id),
    acknowledged_at TIMESTAMP
);

CREATE INDEX idx_alerts_prediction ON alerts(prediction_id);
CREATE INDEX idx_alerts_issued ON alerts(issued_at);
CREATE INDEX idx_alerts_active ON alerts(is_active);

-- =====================================================
-- PREPROCESSED FEATURES
-- =====================================================

CREATE TABLE IF NOT EXISTS preprocessed_features (
    id SERIAL PRIMARY KEY,
    record_type VARCHAR(50),  -- 'seismic', 'meteorological', 'satellite'
    record_id VARCHAR(100),
    location GEOGRAPHY(POINT, 4326),
    timestamp TIMESTAMP,
    features JSONB,  -- All extracted features
    scaled_features JSONB,  -- After scaling
    is_training_data BOOLEAN DEFAULT FALSE,
    label VARCHAR(50),  -- For training data
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_preproc_type ON preprocessed_features(record_type);
CREATE INDEX idx_preproc_timestamp ON preprocessed_features(timestamp);
CREATE INDEX idx_preproc_training ON preprocessed_features(is_training_data);

-- =====================================================
-- VIEWS FOR ANALYTICS
-- =====================================================

-- Active high-risk predictions
CREATE OR REPLACE VIEW active_high_risk_predictions AS
SELECT 
    p.id,
    p.disaster_type,
    p.latitude,
    p.longitude,
    p.probability,
    p.severity_score,
    p.severity_class,
    p.prediction_time,
    p.forecast_time,
    dt.color,
    dt.icon
FROM predictions p
JOIN disaster_types dt ON p.disaster_type = dt.name
WHERE 
    p.probability >= 0.7 
    AND p.forecast_time > CURRENT_TIMESTAMP
    AND p.forecast_time <= CURRENT_TIMESTAMP + INTERVAL '30 days'
ORDER BY p.probability DESC;

-- Recent seismic activity summary
CREATE OR REPLACE VIEW recent_seismic_summary AS
SELECT 
    DATE(event_time) as event_date,
    COUNT(*) as event_count,
    AVG(magnitude) as avg_magnitude,
    MAX(magnitude) as max_magnitude,
    COUNT(CASE WHEN magnitude >= 6.0 THEN 1 END) as major_earthquakes
FROM seismic_events
WHERE event_time >= CURRENT_TIMESTAMP - INTERVAL '30 days'
GROUP BY DATE(event_time)
ORDER BY event_date DESC;

-- Depot resource availability
CREATE OR REPLACE VIEW depot_availability AS
SELECT 
    id,
    name,
    latitude,
    longitude,
    (capacity_medical - current_medical) as available_medical,
    (capacity_food - current_food) as available_food,
    (capacity_water - current_water) as available_water,
    (capacity_shelter - current_shelter) as available_shelter,
    (capacity_personnel - current_personnel) as available_personnel,
    ROUND(
        ((current_medical::DECIMAL / NULLIF(capacity_medical, 0)) +
         (current_food::DECIMAL / NULLIF(capacity_food, 0)) +
         (current_water::DECIMAL / NULLIF(capacity_water, 0)) +
         (current_shelter::DECIMAL / NULLIF(capacity_shelter, 0)) +
         (current_personnel::DECIMAL / NULLIF(capacity_personnel, 0))) / 5 * 100
    , 2) as utilization_percent
FROM resource_depots
WHERE operational_status = 'active';

-- =====================================================
-- FUNCTIONS
-- =====================================================

-- Calculate distance between two points
CREATE OR REPLACE FUNCTION calculate_distance(
    lat1 DECIMAL, lon1 DECIMAL,
    lat2 DECIMAL, lon2 DECIMAL
)
RETURNS DECIMAL AS $$
BEGIN
    RETURN ST_Distance(
        ST_MakePoint(lon1, lat1)::geography,
        ST_MakePoint(lon2, lat2)::geography
    ) / 1000;  -- Convert to kilometers
END;
$$ LANGUAGE plpgsql;

-- Update depot inventory after allocation
CREATE OR REPLACE FUNCTION update_depot_inventory()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        UPDATE resource_depots
        SET 
            current_medical = current_medical - NEW.medical_allocated,
            current_food = current_food - NEW.food_allocated,
            current_water = current_water - NEW.water_allocated,
            current_shelter = current_shelter - NEW.shelter_allocated,
            current_personnel = current_personnel - NEW.personnel_allocated,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = NEW.depot_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_depot_inventory
AFTER INSERT ON resource_allocations
FOR EACH ROW EXECUTE FUNCTION update_depot_inventory();

-- =====================================================
-- SEED DATA
-- =====================================================

-- Create default admin user (password: admin123)
INSERT INTO users (username, email, password_hash, role, full_name, organization)
VALUES 
    ('admin', 'admin@disaster-system.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYKVDXvXYpa', 'admin', 'System Administrator', 'Disaster Management HQ'),
    ('operator', 'operator@disaster-system.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYKVDXvXYpa', 'operator', 'Emergency Operator', 'Response Team'),
    ('viewer', 'viewer@disaster-system.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYKVDXvXYpa', 'viewer', 'Public Viewer', 'General Public')
ON CONFLICT (username) DO NOTHING;

-- Sample resource depots
INSERT INTO resource_depots (name, latitude, longitude, location, capacity_medical, capacity_food, capacity_water, capacity_shelter, capacity_personnel)
VALUES 
    ('Central Emergency Depot', 37.7749, -122.4194, ST_SetSRID(ST_MakePoint(-122.4194, 37.7749), 4326)::geography, 1000, 5000, 10000, 500, 100),
    ('Northern Relief Center', 40.7128, -74.0060, ST_SetSRID(ST_MakePoint(-74.0060, 40.7128), 4326)::geography, 800, 4000, 8000, 400, 80),
    ('Pacific Response Hub', 34.0522, -118.2437, ST_SetSRID(ST_MakePoint(-118.2437, 34.0522), 4326)::geography, 1200, 6000, 12000, 600, 120)
ON CONFLICT DO NOTHING;

-- =====================================================
-- GRANT PERMISSIONS
-- =====================================================

GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO disaster_admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO disaster_admin;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO disaster_admin;

-- =====================================================
-- END OF INITIALIZATION
-- =====================================================
