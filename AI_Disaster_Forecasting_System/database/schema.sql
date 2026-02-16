-- Main database schema (see infrastructure/postgres/init.sql for full schema)
-- This file documents the schema structure

CREATE TABLE predictions (
    id VARCHAR(50) PRIMARY KEY,
    disaster_type VARCHAR(50),
    latitude DECIMAL,
    longitude DECIMAL,
    probability DECIMAL,
    severity_score DECIMAL,
    created_at TIMESTAMP
);