"""
RoofX Construction Backend - SQLite Version
This version uses SQLite instead of PostgreSQL for easier setup
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os
from datetime import datetime
from dotenv import load_dotenv
import bcrypt
import json

load_dotenv()

app = Flask(__name__)
CORS(app)

# Database configuration
DB_NAME = 'roofx_construction.db'

def get_db_connection():
    """Get database connection with context manager"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Initialize database with tables and sample data"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create materials table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS materials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT,
            description TEXT,
            specifications TEXT,
            pricing_info TEXT,
            availability_status TEXT DEFAULT 'in_stock',
            unit_of_measure TEXT DEFAULT 'tons',
            minimum_order_quantity REAL DEFAULT 1.0,
            images TEXT DEFAULT '[]',
            technical_specs TEXT DEFAULT '{}',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT 1
        )
    ''')
    
    # Create enhanced contacts table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            company_name TEXT,
            service TEXT,
            subject TEXT,
            message TEXT NOT NULL,
            material_interests TEXT DEFAULT '[]',
            project_type TEXT,
            estimated_budget REAL,
            timeline TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'new',
            priority TEXT DEFAULT 'medium'
        )
    ''')
    
    # Create material quotes table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS material_quotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            contact_id INTEGER,
            material_id INTEGER,
            quantity REAL NOT NULL,
            unit_price REAL,
            total_price REAL,
            quote_status TEXT DEFAULT 'pending',
            valid_until TIMESTAMP,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (contact_id) REFERENCES contacts (id),
            FOREIGN KEY (material_id) REFERENCES materials (id)
        )
    ''')
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT DEFAULT 'sales',
            is_active BOOLEAN DEFAULT 1,
            last_login TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create material categories table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS material_categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT,
            parent_id INTEGER,
            sort_order INTEGER DEFAULT 0,
            is_active BOOLEAN DEFAULT 1,
            FOREIGN KEY (parent_id) REFERENCES material_categories (id)
        )
    ''')
    
    # Insert sample data if tables are empty
    cursor.execute("SELECT COUNT(*) FROM materials")
    if cursor.fetchone()[0] == 0:
        # Insert material categories
        categories = [
            ('TMT Iron', 'Thermomechanically treated iron bars for construction', 1),
            ('TMT Steel', 'Thermomechanically treated steel bars for construction', 2),
            ('Granite', 'Natural granite stones for construction and decoration', 3),
            ('Black Stone', 'Black stones for various construction applications', 4),
            ('Stone Dust', 'Crushed stone dust for construction materials', 5)
        ]
        
        cursor.executemany('''
            INSERT INTO material_categories (name, description, sort_order) 
            VALUES (?, ?, ?)
        ''', categories)
        
        # Insert sample materials
        materials = [
            ('TMT Iron Bar 12mm', 'TMT Iron', 'Bars', 
             'High-quality TMT iron bars for structural reinforcement',
             '{"grade": "Fe500", "length": "12m", "diameter": "12mm", "tensile_strength": "500 N/mm2"}',
             '{"price_per_ton": 45000, "min_order": 1, "currency": "INR"}',
             'in_stock'),
            ('TMT Steel Bar 16mm', 'TMT Steel', 'Bars',
             'Premium TMT steel bars for heavy construction',
             '{"grade": "Fe550", "length": "12m", "diameter": "16mm", "tensile_strength": "550 N/mm2"}',
             '{"price_per_ton": 52000, "min_order": 2, "currency": "INR"}',
             'in_stock'),
            ('Black Granite Slab', 'Granite', 'Slabs',
             'Premium black granite for flooring and countertops',
             '{"thickness": "20mm", "finish": "polished", "origin": "Indian", "density": "2.75 g/cm3"}',
             '{"price_per_sqft": 250, "min_order": 100, "currency": "INR"}',
             'limited'),
            ('Crushed Stone Dust', 'Stone Dust', 'Fine Aggregate',
             'Fine stone dust for concrete and mortar',
             '{"particle_size": "<2mm", "bulk_density": "1.6 t/m3", "moisture_content": "<2%"}',
             '{"price_per_ton": 800, "min_order": 5, "currency": "INR"}',
             'in_stock')
        ]
        
        cursor.executemany('''
            INSERT INTO materials (name, category, subcategory, description, specifications, pricing_info, availability_status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', materials)
        
        # Insert admin user
        password_hash = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, full_name, role)
            VALUES (?, ?, ?, ?, ?)
        ''', ('admin', 'admin@roofx.com', password_hash, 'Administrator', 'admin'))
        
        # Insert sample contacts
        contacts = [
            ('John Contractor', 'john@construction.com', '+91-9876543210', 'John Builders', 
             'materials', 'TMT Steel Quote Request', 'Need TMT steel bars for residential project',
             '["TMT Steel"]', 'residential', 500000.00, '2 months'),
            ('Jane Developer', 'jane@realestate.com', '+91-9876543211', 'Jane Properties',
             'materials', 'Granite Supply', 'Looking for premium granite for luxury apartments',
             '["Granite"]', 'commercial', 2000000.00, '6 months'),
            ('Bob Engineer', 'bob@engineering.com', '+91-9876543212', 'Bob Engineering',
             'materials', 'Stone Dust Bulk Order', 'Large quantity stone dust for infrastructure project',
             '["Stone Dust"]', 'infrastructure', 1000000.00, '3 months')
        ]
        
        cursor.executemany('''
            INSERT INTO contacts (name, email, phone, company_name, service, subject, message, material_interests, project_type, estimated_budget, timeline)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', contacts)
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully")

# Initialize database on startup
init_database()

# API Routes
@app.route('/api/contact', methods=['POST'])
def submit_contact():
    """Handle contact form submission"""
    try:
        data = request.get_json()
        
        # Basic validation
        required_fields = ['name', 'email', 'phone', 'message']
        for field in required_fields:
            if not data.get(field) or not str(data[field]).strip():
                return jsonify({
                    'success': False,
                    'message': f'{field.replace("_", " ").title()} is required'
                }), 400
        
        # Basic email validation
        email = data['email'].strip()
        if '@' not in email or '.' not in email:
            return jsonify({
                'success': False,
                'message': 'Invalid email format'
            }), 400
        
        # Create contact record
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO contacts (name, email, phone, company_name, service, subject, message, material_interests, project_type, estimated_budget, timeline)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['name'].strip(),
            email.lower(),
            data['phone'].strip(),
            data.get('company_name', '').strip(),
            data.get('service', '').strip(),
            data.get('subject', '').strip(),
            data['message'].strip(),
            json.dumps(data.get('material_interests', [])),
            data.get('project_type', '').strip(),
            data.get('estimated_budget'),
            data.get('timeline', '').strip()
        ))
        
        contact_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        print(f"New contact submitted: {data['name']} - {email}")
        
        return jsonify({
            'success': True,
            'message': 'Contact form submitted successfully',
            'contact_id': contact_id
        }), 200
        
    except Exception as e:
        print(f"Contact submission error: {e}")
        return jsonify({
            'success': False,
            'message': 'Internal server error'
        }), 500

@app.route('/api/contacts', methods=['GET'])
def get_contacts():
    """Get all contact submissions"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM contacts 
            ORDER BY created_at DESC
        ''')
        
        contacts = []
        for row in cursor.fetchall():
            contact = dict(row)
            contact['material_interests'] = json.loads(contact['material_interests'])
            contacts.append(contact)
        
        conn.close()
        
        return jsonify({
            'success': True,
            'contacts': contacts
        }), 200
        
    except Exception as e:
        print(f"Get contacts error: {e}")
        return jsonify({
            'success': False,
            'message': 'Internal server error'
        }), 500

@app.route('/api/contacts/<int:contact_id>/status', methods=['PUT'])
def update_contact_status(contact_id):
    """Update contact status"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                'success': False,
                'message': 'Invalid JSON data'
            }), 400
        
        new_status = data.get('status')
        valid_statuses = ['new', 'read', 'responded', 'archived']
        
        if new_status not in valid_statuses:
            return jsonify({
                'success': False,
                'message': f'Invalid status. Must be one of: {", ".join(valid_statuses)}'
            }), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE contacts 
            SET status = ? 
            WHERE id = ?
        ''', (new_status, contact_id))
        
        if cursor.rowcount == 0:
            conn.close()
            return jsonify({
                'success': False,
                'message': 'Contact not found'
            }), 404
        
        conn.commit()
        conn.close()
        
        print(f"Contact {contact_id} status updated to {new_status}")
        
        return jsonify({
            'success': True,
            'message': 'Contact status updated successfully'
        }), 200
        
    except Exception as e:
        print(f"Update contact status error: {e}")
        return jsonify({
            'success': False,
            'message': 'Internal server error'
        }), 500

@app.route('/api/materials', methods=['GET'])
def get_materials():
    """Get all materials"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM materials 
            WHERE is_active = 1
            ORDER BY category, name
        ''')
        
        materials = []
        for row in cursor.fetchall():
            material = dict(row)
            material['specifications'] = json.loads(material['specifications'])
            material['pricing_info'] = json.loads(material['pricing_info'])
            material['images'] = json.loads(material['images'])
            material['technical_specs'] = json.loads(material['technical_specs'])
            materials.append(material)
        
        conn.close()
        
        return jsonify({
            'success': True,
            'materials': materials
        }), 200
        
    except Exception as e:
        print(f"Get materials error: {e}")
        return jsonify({
            'success': False,
            'message': 'Internal server error'
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM contacts")
        contact_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM materials")
        material_count = cursor.fetchone()[0]
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Server is running',
            'timestamp': datetime.now().isoformat(),
            'database': 'SQLite',
            'version': '2.0.0-sqlite',
            'stats': {
                'contacts': contact_count,
                'materials': material_count
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Database connection failed',
            'error': str(e)
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'success': False,
        'message': 'Endpoint not found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    print(f"Internal server error: {error}")
    return jsonify({
        'success': False,
        'message': 'Internal server error'
    }), 500

if __name__ == '__main__':
    print("🏗️ RoofX Construction - Backend Server (SQLite)")
    print("================================================")
    print("Frontend: http://localhost:8080")
    print("Backend API: http://localhost:5000")
    print("Admin Panel: http://localhost:8080/admin.html")
    print("Health Check: http://localhost:5000/api/health")
    print("")
    print("Database: SQLite (roofx_construction.db)")
    print("Press Ctrl+C to stop the server")
    print("")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
