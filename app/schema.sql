-- CloudSavvy Database Schema
-- Pure PostgreSQL (no ORM)

-- Create AWS Resources Table
CREATE TABLE IF NOT EXISTS aws_resources (
    id SERIAL PRIMARY KEY,
    account_id VARCHAR(12) NOT NULL,
    resource_type VARCHAR(50) NOT NULL,
    resource_id VARCHAR(255) UNIQUE NOT NULL,
    resource_name VARCHAR(255),
    metadata JSONB,
    current_monthly_cost NUMERIC(10, 2),
    current_annual_cost NUMERIC(10, 2),
    cpu_utilization NUMERIC(5, 2),
    memory_utilization NUMERIC(5, 2),
    storage_gb NUMERIC(10, 2),
    network_gb NUMERIC(10, 2),
    discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_metrics_update TIMESTAMP,
    deleted_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Cost Recommendations Table
CREATE TABLE IF NOT EXISTS cost_recommendations (
    id SERIAL PRIMARY KEY,
    resource_id VARCHAR(255) NOT NULL,
    recommendation_type VARCHAR(100) NOT NULL,
    description TEXT,
    current_monthly_cost NUMERIC(10, 2),
    optimized_monthly_cost NUMERIC(10, 2),
    monthly_savings NUMERIC(10, 2),
    annual_savings NUMERIC(10, 2),
    risk_level VARCHAR(20) DEFAULT 'MEDIUM',
    implementation_effort VARCHAR(20),
    applied BOOLEAN DEFAULT FALSE,
    applied_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Metrics History Table
CREATE TABLE IF NOT EXISTS metrics_history (
    id SERIAL PRIMARY KEY,
    resource_id VARCHAR(255) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    cpu_utilization NUMERIC(5, 2),
    memory_utilization NUMERIC(5, 2),
    storage_gb NUMERIC(10, 2),
    network_gb NUMERIC(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Cost Snapshots Table
CREATE TABLE IF NOT EXISTS cost_snapshots (
    id SERIAL PRIMARY KEY,
    snapshot_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    current_monthly_cost NUMERIC(10, 2) NOT NULL DEFAULT 0,
    optimized_monthly_cost NUMERIC(10, 2) NOT NULL DEFAULT 0,
    monthly_savings NUMERIC(10, 2) NOT NULL DEFAULT 0,
    resource_count INTEGER NOT NULL DEFAULT 0,
    recommendation_count INTEGER NOT NULL DEFAULT 0
);

-- Create AWS Accounts Table
CREATE TABLE IF NOT EXISTS aws_accounts (
    id SERIAL PRIMARY KEY,
    account_id VARCHAR(12) UNIQUE NOT NULL,
    account_name VARCHAR(255),
    access_key_id VARCHAR(255),
    secret_access_key VARCHAR(255),
    last_sync TIMESTAMP,
    sync_status VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for faster queries
CREATE INDEX IF NOT EXISTS idx_resources_type ON aws_resources(resource_type);
CREATE INDEX IF NOT EXISTS idx_resources_account ON aws_resources(account_id);
CREATE INDEX IF NOT EXISTS idx_resources_id ON aws_resources(resource_id);
CREATE INDEX IF NOT EXISTS idx_metrics_resource ON metrics_history(resource_id);
CREATE INDEX IF NOT EXISTS idx_cost_snapshots_time ON cost_snapshots(snapshot_time);