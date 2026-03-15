-- PostgreSQL Database Setup for RoofX Construction
-- Enhanced schema for heavy industrial construction materials
-- Supports TMT iron, TMT steel, granite, black stone, and stone dust

-- Create database (run as postgres user)
-- CREATE DATABASE roofx_db;

-- Create user (optional - you can use existing postgres user)
-- CREATE USER roofx_user WITH PASSWORD 'your_secure_password';

-- Grant privileges (if using custom user)
-- GRANT ALL PRIVILEGES ON DATABASE roofx_db TO roofx_user;

-- Connect to the database and create tables
-- \c roofx_db

-- Materials table for industrial construction materials
CREATE TABLE IF NOT EXISTS materials (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    subcategory VARCHAR(100),
    description TEXT,
    specifications JSONB,
    pricing_info JSONB,
    availability_status VARCHAR(20) DEFAULT 'in_stock',
    unit_of_measure VARCHAR(50) DEFAULT 'tons',
    minimum_order_quantity DECIMAL(10,2) DEFAULT 1.0,
    images JSONB DEFAULT '[]'::jsonb,
    technical_specs JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

-- Enhanced contacts table with material interest tracking
CREATE TABLE IF NOT EXISTS contacts (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(50) NOT NULL,
    company_name VARCHAR(255),
    service VARCHAR(100),
    subject TEXT,
    message TEXT NOT NULL,
    material_interests JSONB DEFAULT '[]'::jsonb,
    project_type VARCHAR(100),
    estimated_budget DECIMAL(12,2),
    timeline VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'new',
    assigned_to INTEGER REFERENCES users(id),
    priority VARCHAR(20) DEFAULT 'medium'
);

-- Material quotes table
CREATE TABLE IF NOT EXISTS material_quotes (
    id SERIAL PRIMARY KEY,
    contact_id INTEGER REFERENCES contacts(id) ON DELETE CASCADE,
    material_id INTEGER REFERENCES materials(id) ON DELETE CASCADE,
    quantity DECIMAL(10,2) NOT NULL,
    unit_price DECIMAL(10,2),
    total_price DECIMAL(12,2),
    quote_status VARCHAR(20) DEFAULT 'pending',
    valid_until TIMESTAMP,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Users table for admin access
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role VARCHAR(50) DEFAULT 'sales',
    is_active BOOLEAN DEFAULT true,
    last_login TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Material categories table
CREATE TABLE IF NOT EXISTS material_categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    parent_id INTEGER REFERENCES material_categories(id),
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT true
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_contacts_created_at ON contacts(created_at);
CREATE INDEX IF NOT EXISTS idx_contacts_status ON contacts(status);
CREATE INDEX IF NOT EXISTS idx_contacts_email ON contacts(email);
CREATE INDEX IF NOT EXISTS idx_materials_category ON materials(category);
CREATE INDEX IF NOT EXISTS idx_materials_active ON materials(is_active);
CREATE INDEX IF NOT EXISTS idx_material_quotes_contact ON material_quotes(contact_id);
CREATE INDEX IF NOT EXISTS idx_material_quotes_status ON material_quotes(quote_status);

-- Create trigger for updating updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_materials_updated_at BEFORE UPDATE ON materials
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_material_quotes_updated_at BEFORE UPDATE ON material_quotes
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert default material categories
INSERT INTO material_categories (name, description, sort_order) VALUES
('TMT Iron', 'Thermomechanically treated iron bars for construction', 1),
('TMT Steel', 'Thermomechanically treated steel bars for construction', 2),
('Granite', 'Natural granite stones for construction and decoration', 3),
('Black Stone', 'Black stones for various construction applications', 4),
('Stone Dust', 'Crushed stone dust for construction materials', 5)
ON CONFLICT (name) DO NOTHING;

-- Insert sample materials
INSERT INTO materials (name, category, subcategory, description, specifications, pricing_info, availability_status) VALUES
('TMT Iron Bar 12mm', 'TMT Iron', 'Bars', 'High-quality TMT iron bars for structural reinforcement', 
 '{"grade": "Fe500", "length": "12m", "diameter": "12mm", "tensile_strength": "500 N/mm2"}',
 '{"price_per_ton": 45000, "min_order": 1, "currency": "INR"}', 'in_stock'),
('TMT Steel Bar 16mm', 'TMT Steel', 'Bars', 'Premium TMT steel bars for heavy construction',
 '{"grade": "Fe550", "length": "12m", "diameter": "16mm", "tensile_strength": "550 N/mm2"}',
 '{"price_per_ton": 52000, "min_order": 2, "currency": "INR"}', 'in_stock'),
('Black Granite Slab', 'Granite', 'Slabs', 'Premium black granite for flooring and countertops',
 '{"thickness": "20mm", "finish": "polished", "origin": "Indian", "density": "2.75 g/cm3"}',
 '{"price_per_sqft": 250, "min_order": 100, "currency": "INR"}', 'limited'),
('Crushed Stone Dust', 'Stone Dust', 'Fine Aggregate', 'Fine stone dust for concrete and mortar',
 '{"particle_size": "<2mm", "bulk_density": "1.6 t/m3", "moisture_content": "<2%"}',
 '{"price_per_ton": 800, "min_order": 5, "currency": "INR"}', 'in_stock')
ON CONFLICT DO NOTHING;

-- Insert sample admin user (password: admin123)
INSERT INTO users (username, email, password_hash, full_name, role) VALUES
('admin', 'admin@roofx.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6ukx.LrUpm', 'Administrator', 'admin')
ON CONFLICT (username) DO NOTHING;

-- Insert sample contact data
INSERT INTO contacts (name, email, phone, company_name, service, subject, message, material_interests, project_type, estimated_budget, timeline) VALUES
('John Contractor', 'john@construction.com', '+91-9876543210', 'John Builders', 'materials', 'TMT Steel Quote Request', 'Need TMT steel bars for residential project', '["TMT Steel"]', 'residential', 500000.00, '2 months'),
('Jane Developer', 'jane@realestate.com', '+91-9876543211', 'Jane Properties', 'materials', 'Granite Supply', 'Looking for premium granite for luxury apartments', '["Granite"]', 'commercial', 2000000.00, '6 months'),
('Bob Engineer', 'bob@engineering.com', '+91-9876543212', 'Bob Engineering', 'materials', 'Stone Dust Bulk Order', 'Large quantity stone dust for infrastructure project', '["Stone Dust"]', 'infrastructure', 1000000.00, '3 months')
ON CONFLICT DO NOTHING;

-- Grant permissions to user (if using custom user)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO roofx_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO roofx_user;
-- GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO roofx_user;
