from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Simple in-memory storage for testing
contacts = []

@app.route('/api/contact', methods=['POST'])
def submit_contact():
    """Handle contact form submission - simplified version"""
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
        contact = {
            'id': len(contacts) + 1,
            'name': data['name'].strip(),
            'email': email.lower(),
            'phone': data['phone'].strip(),
            'service': data.get('service', '').strip(),
            'subject': data.get('subject', '').strip(),
            'message': data['message'].strip(),
            'created_at': datetime.now().isoformat(),
            'status': 'new'
        }
        
        contacts.append(contact)
        
        print(f"New contact submitted: {contact['name']} - {contact['email']}")
        
        return jsonify({
            'success': True,
            'message': 'Contact form submitted successfully',
            'contact_id': contact['id']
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
        # Return contacts sorted by creation time (newest first)
        sorted_contacts = sorted(contacts, key=lambda x: x['created_at'], reverse=True)
        
        return jsonify({
            'success': True,
            'contacts': sorted_contacts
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
        
        # Find and update contact
        for contact in contacts:
            if contact['id'] == contact_id:
                contact['status'] = new_status
                print(f"Contact {contact_id} status updated to {new_status}")
                return jsonify({
                    'success': True,
                    'message': 'Contact status updated successfully'
                }), 200
        
        return jsonify({
            'success': False,
            'message': 'Contact not found'
        }), 404
        
    except Exception as e:
        print(f"Update contact status error: {e}")
        return jsonify({
            'success': False,
            'message': 'Internal server error'
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'success': True,
        'message': 'Server is running',
        'timestamp': datetime.now().isoformat(),
        'database': 'in-memory',
        'version': '2.0.0-simple'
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
    print(f"Internal server error: {error}")
    return jsonify({
        'success': False,
        'message': 'Internal server error'
    }), 500

if __name__ == '__main__':
    print("Starting simplified Flask server...")
    print("Frontend should be available at: http://localhost:8080")
    print("Backend API is available at: http://localhost:5000")
    print("Admin panel: http://localhost:8080/admin.html")
    print("\nPress Ctrl+C to stop the server")
    app.run(debug=True, host='0.0.0.0', port=5000)
