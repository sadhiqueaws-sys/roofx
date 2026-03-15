from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
import os
import logging
import re
from datetime import datetime
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv
from dataclasses import dataclass
from contextlib import contextmanager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()

app = Flask(__name__)
CORS(app)

# Data classes for better type safety
@dataclass
class DatabaseConfig:
    host: str
    port: str
    database: str
    user: str
    password: str

@dataclass
class ContactSubmission:
    name: str
    email: str
    phone: str
    service: Optional[str] = None
    subject: Optional[str] = None
    message: str = ''

# Database configuration
db_config = DatabaseConfig(
    host=os.getenv('DB_HOST', 'localhost'),
    port=os.getenv('DB_PORT', '5432'),
    database=os.getenv('DB_NAME', 'roofx_db'),
    user=os.getenv('DB_USER', 'postgres'),
    password=os.getenv('DB_PASSWORD', '')
)

DB_CONFIG = {
    'host': db_config.host,
    'port': db_config.port,
    'database': db_config.database,
    'user': db_config.user,
    'password': db_config.password
}

@contextmanager
def get_db_connection():
    """Context manager for database connections with proper resource cleanup"""
    conn = None
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        yield conn
    except psycopg2.Error as e:
        logger.error(f"Database connection error: {e}")
        raise
    finally:
        if conn:
            conn.close()

class DatabaseManager:
    """Handles all database operations with proper error handling and logging"""
    
    @staticmethod
    def initialize_database() -> bool:
        """Initialize database tables with proper error handling"""
        try:
            with get_db_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        CREATE TABLE IF NOT EXISTS contacts (
                            id SERIAL PRIMARY KEY,
                            name VARCHAR(255) NOT NULL,
                            email VARCHAR(255) NOT NULL,
                            phone VARCHAR(50) NOT NULL,
                            service VARCHAR(100),
                            subject TEXT,
                            message TEXT NOT NULL,
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            status VARCHAR(20) DEFAULT 'new'
                        );
                        
                        CREATE INDEX IF NOT EXISTS idx_contacts_created_at ON contacts(created_at);
                        CREATE INDEX IF NOT EXISTS idx_contacts_status ON contacts(status);
                        CREATE INDEX IF NOT EXISTS idx_contacts_email ON contacts(email);
                    """)
                    conn.commit()
                    logger.info("Database initialized successfully")
                    return True
        except Exception as e:
            logger.error(f"Database initialization error: {e}")
            return False
    
    @staticmethod
    def create_contact(contact: ContactSubmission) -> Optional[int]:
        """Create a new contact submission"""
        try:
            with get_db_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        INSERT INTO contacts (name, email, phone, service, subject, message)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        RETURNING id
                    """, (
                        contact.name,
                        contact.email,
                        contact.phone,
                        contact.service,
                        contact.subject,
                        contact.message
                    ))
                    contact_id = cursor.fetchone()[0]
                    conn.commit()
                    logger.info(f"Contact created successfully with ID: {contact_id}")
                    return contact_id
        except Exception as e:
            logger.error(f"Contact creation error: {e}")
            raise
    
    @staticmethod
    def get_all_contacts() -> List[Dict[str, Any]]:
        """Retrieve all contact submissions"""
        try:
            with get_db_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        SELECT id, name, email, phone, service, subject, message, created_at, status
                        FROM contacts
                        ORDER BY created_at DESC
                    """)
                    contacts = cursor.fetchall()
                    return [
                        {
                            'id': contact[0],
                            'name': contact[1],
                            'email': contact[2],
                            'phone': contact[3],
                            'service': contact[4],
                            'subject': contact[5],
                            'message': contact[6],
                            'created_at': contact[7].isoformat(),
                            'status': contact[8]
                        }
                        for contact in contacts
                    ]
        except Exception as e:
            logger.error(f"Get contacts error: {e}")
            raise
    
    @staticmethod
    def update_contact_status(contact_id: int, status: str) -> bool:
        """Update contact status"""
        try:
            with get_db_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        UPDATE contacts
                        SET status = %s
                        WHERE id = %s
                    """, (status, contact_id))
                    conn.commit()
                    logger.info(f"Contact {contact_id} status updated to {status}")
                    return True
        except Exception as e:
            logger.error(f"Update contact status error: {e}")
            raise

def init_database():
    """Legacy function for backward compatibility"""
    return DatabaseManager.initialize_database()

class ContactValidator:
    """Validates contact form submissions"""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format using regex"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Validate phone number format"""
        # Remove all non-digit characters for validation
        digits_only = re.sub(r'\D', '', phone)
        return len(digits_only) >= 10 and len(digits_only) <= 15
    
    @staticmethod
    def validate_submission(data: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """Validate complete contact submission"""
        required_fields = ['name', 'email', 'phone', 'message']
        
        # Check required fields
        for field in required_fields:
            if not data.get(field) or not str(data[field]).strip():
                return False, f'{field.replace("_", " ").title()} is required'
        
        # Validate email
        if not ContactValidator.validate_email(data['email']):
            return False, 'Invalid email format'
        
        # Validate phone
        if not ContactValidator.validate_phone(data['phone']):
            return False, 'Invalid phone number format'
        
        # Validate name length
        if len(data['name'].strip()) < 2:
            return False, 'Name must be at least 2 characters long'
        
        # Validate message length
        if len(data['message'].strip()) < 10:
            return False, 'Message must be at least 10 characters long'
        
        return True, None

@app.route('/api/contact', methods=['POST'])
def submit_contact():
    """Handle contact form submission with improved validation and error handling"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                'success': False,
                'message': 'Invalid JSON data'
            }), 400
        
        # Validate submission
        is_valid, error_message = ContactValidator.validate_submission(data)
        if not is_valid:
            return jsonify({
                'success': False,
                'message': error_message
            }), 400
        
        # Create contact submission object
        contact = ContactSubmission(
            name=data['name'].strip(),
            email=data['email'].strip().lower(),
            phone=data['phone'].strip(),
            service=data.get('service', '').strip() if data.get('service') else None,
            subject=data.get('subject', '').strip() if data.get('subject') else None,
            message=data['message'].strip()
        )
        
        # Save to database
        contact_id = DatabaseManager.create_contact(contact)
        
        logger.info(f"Contact form submitted successfully: {contact.email}")
        return jsonify({
            'success': True,
            'message': 'Contact form submitted successfully',
            'contact_id': contact_id
        }), 200
        
    except Exception as e:
        logger.error(f"Contact submission error: {e}")
        return jsonify({
            'success': False,
            'message': 'Internal server error'
        }), 500

@app.route('/api/contacts', methods=['GET'])
def get_contacts():
    """Get all contact submissions with pagination support"""
    try:
        # Get pagination parameters
        page = int(request.args.get('page', 1))
        per_page = min(int(request.args.get('per_page', 50)), 100)  # Max 100 per page
        status_filter = request.args.get('status', '')
        
        contacts = DatabaseManager.get_all_contacts()
        
        # Apply status filter if provided
        if status_filter:
            contacts = [c for c in contacts if c['status'] == status_filter]
        
        # Apply pagination
        total = len(contacts)
        start = (page - 1) * per_page
        end = start + per_page
        paginated_contacts = contacts[start:end]
        
        return jsonify({
            'success': True,
            'contacts': paginated_contacts,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': total,
                'pages': (total + per_page - 1) // per_page
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Get contacts error: {e}")
        return jsonify({
            'success': False,
            'message': 'Internal server error'
        }), 500

@app.route('/api/contacts/<int:contact_id>/status', methods=['PUT'])
def update_contact_status(contact_id):
    """Update contact status with enhanced validation"""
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
        
        success = DatabaseManager.update_contact_status(contact_id, new_status)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Contact status updated successfully'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to update contact status'
            }), 500
        
    except Exception as e:
        logger.error(f"Update contact status error: {e}")
        return jsonify({
            'success': False,
            'message': 'Internal server error'
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Enhanced health check with database connectivity"""
    try:
        # Test database connection
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1")
                db_status = "connected"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "disconnected"
    
    return jsonify({
        'success': True,
        'message': 'Server is running',
        'timestamp': datetime.now().isoformat(),
        'database': db_status,
        'version': '2.0.0'
    }), 200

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
    logger.error(f"Internal server error: {error}")
    return jsonify({
        'success': False,
        'message': 'Internal server error'
    }), 500

@app.errorhandler(400)
def bad_request(error):
    """Handle 400 errors"""
    return jsonify({
        'success': False,
        'message': 'Bad request'
    }), 400

if __name__ == '__main__':
    # Initialize database
    if init_database():
        print("Starting Flask server...")
        app.run(debug=True, host='0.0.0.0', port=5000)
    else:
        print("Failed to initialize database")
