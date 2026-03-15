# Backend Setup Instructions - RoofX Construction

This guide will help you set up the Python backend with PostgreSQL database for storing contact form submissions.

## Prerequisites

1. **Python 3.8+** installed on your system
2. **PostgreSQL** installed and running
3. **Git** (optional, for version control)

## Step 1: Database Setup

### Option A: Using pgAdmin (GUI)
1. Open pgAdmin and connect to your PostgreSQL server
2. Right-click on "Databases" and select "Create" > "Database"
3. Name it `roofx_db` and click "Save"
4. Run the SQL script from `database_setup.sql` in the Query Tool

### Option B: Using Command Line
```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE roofx_db;

# Connect to the new database
\c roofx_db

# Create tables (copy and paste the content from database_setup.sql)
```

## Step 2: Backend Setup

### 1. Install Python Dependencies
```bash
# Navigate to your project directory
cd c:/Users/sadhi/OneDrive/Desktop/roofx

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables
1. Open the `.env` file in the project root
2. Update the database configuration:
   ```env
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=roofx_db
   DB_USER=postgres
   DB_PASSWORD=your_actual_password
   ```
3. Update the SECRET_KEY with a random string
4. (Optional) Configure email settings for notifications

### 3. Start the Backend Server
```bash
# Make sure your virtual environment is activated
python app.py
```

The server should start on `http://localhost:5000`

## Step 3: Test the Backend

### Health Check
Open your browser and go to:
```
http://localhost:5000/api/health
```

You should see a JSON response like:
```json
{
  "success": true,
  "message": "Server is running",
  "timestamp": "2024-03-14T12:00:00.000000"
}
```

### Test Contact Form Submission
You can test the API using curl or Postman:
```bash
curl -X POST http://localhost:5000/api/contact \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test User",
    "email": "test@example.com",
    "phone": "+1-555-123-4567",
    "service": "roofing",
    "subject": "Test Inquiry",
    "message": "This is a test message"
  }'
```

## Step 4: Frontend Integration

The frontend is already configured to connect to the backend. However, make sure:

1. The backend server is running on `http://localhost:5000`
2. Open your website in the browser (use the local server)
3. Test the contact form on the contact page

### Starting the Frontend Server
```bash
# Option 1: Use the provided batch file
start-server.bat

# Option 2: Use Python
python -m http.server 8080

# Option 3: Use Node.js (if installed)
npx http-server
```

Then visit `http://localhost:8080` in your browser.

## Step 5: Admin Panel

Access the admin panel to view contact submissions:
```
http://localhost:8080/admin.html
```

### Admin Panel Features:
- View all contact submissions
- Filter by status (New, Read, Responded)
- Update contact status
- View detailed contact information
- Real-time statistics

## API Endpoints

### Contact Form
- `POST /api/contact` - Submit contact form
- `GET /api/contacts` - Get all contacts (admin)
- `PUT /api/contacts/{id}/status` - Update contact status (admin)
- `GET /api/health` - Health check

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Check if PostgreSQL is running
   - Verify database credentials in `.env`
   - Ensure the database `roofx_db` exists

2. **CORS Error**
   - Make sure the backend server is running
   - Check that the frontend is making requests to `http://localhost:5000`

3. **Module Import Errors**
   - Ensure you're in the correct directory
   - Activate the virtual environment
   - Run `pip install -r requirements.txt`

4. **Permission Denied**
   - On Windows, you may need to run Command Prompt as Administrator
   - Check if port 5000 is being used by another application

### Database Reset
If you need to reset the database:
```sql
-- Drop and recreate the table
DROP TABLE IF EXISTS contacts;

-- Then run the CREATE TABLE statement from database_setup.sql
```

## Security Considerations

1. **Change Default Passwords**: Update the database password in `.env`
2. **Environment Variables**: Never commit `.env` to version control
3. **HTTPS**: Use HTTPS in production
4. **Input Validation**: The backend includes basic validation
5. **Rate Limiting**: Consider adding rate limiting for production

## Production Deployment

For production deployment, consider:

1. **Web Server**: Use Gunicorn or uWSGI instead of Flask's built-in server
2. **Reverse Proxy**: Use Nginx or Apache as a reverse proxy
3. **Database**: Use a managed PostgreSQL service
4. **Environment**: Use environment-specific configuration
5. **Logging**: Implement proper logging and monitoring

## Support

If you encounter any issues:
1. Check the terminal output for error messages
2. Verify all configuration files
3. Ensure all prerequisites are installed
4. Test each component individually

The backend is now ready to store and manage contact form submissions from your RoofX Construction website!
