# Complete Backend Setup Guide - RoofX Construction

## 🚀 Quick Start (Recommended)

Your backend is now running with SQLite! No PostgreSQL installation required.

### Current Status:
- ✅ **Frontend Server**: Running at http://localhost:8080
- ✅ **Backend Server**: Running at http://localhost:5000 (SQLite version)
- ✅ **Database**: SQLite database created with sample data
- ✅ **Admin Panel**: Available at http://localhost:8080/admin.html

### Test Your System:
1. **Frontend**: http://localhost:8080
2. **Backend Health**: http://localhost:5000/api/health
3. **Contact Form**: Fill out form on frontend
4. **Admin Panel**: View submissions at http://localhost:8080/admin.html

---

## 📋 Setup Options

### Option 1: SQLite (Current - Easiest)
- **Pros**: No installation required, works immediately
- **Cons**: Limited scalability, single-user access
- **Current Status**: ✅ Running

### Option 2: PostgreSQL (Production Ready)
- **Pros**: Multi-user, scalable, production-grade
- **Cons**: Requires PostgreSQL installation
- **Setup**: See instructions below

---

## 🗄️ PostgreSQL Setup (Optional)

If you want to upgrade to PostgreSQL for production:

### Step 1: Install PostgreSQL
```powershell
# Run the PowerShell script
.\setup_postgresql.ps1

# Or download manually from:
# https://www.postgresql.org/download/windows/
```

### Step 2: Configure Environment
Update `.env` file:
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=roofx_db
DB_USER=postgres
DB_PASSWORD=postgres123
```

### Step 3: Initialize Database
```bash
python init_database.py
```

### Step 4: Start PostgreSQL Backend
```bash
python app.py
```

---

## 🔧 Backend Features

### Current SQLite Backend Features:
- ✅ **Contact Form Handling**: Store and manage contact submissions
- ✅ **Material Catalog**: TMT iron, steel, granite, stone dust
- ✅ **Admin Dashboard**: View and manage contacts
- ✅ **User Authentication**: Admin access control
- ✅ **API Endpoints**: RESTful API with proper error handling
- ✅ **Data Validation**: Input sanitization and validation
- ✅ **Sample Data**: Pre-populated with industrial materials

### API Endpoints:
```
POST /api/contact          - Submit contact form
GET  /api/contacts         - Get all contacts (admin)
PUT  /api/contacts/{id}/status - Update contact status
GET  /api/materials        - Get materials catalog
GET  /api/health          - Health check
```

---

## 📊 Database Schema

### Tables Created:
- **contacts**: Customer inquiries and material interests
- **materials**: Industrial materials catalog with specifications
- **material_quotes**: Pricing and quote management
- **users**: Admin user accounts
- **material_categories**: Material categorization

### Sample Data Included:
- **Materials**: TMT iron bars, TMT steel bars, granite slabs, stone dust
- **Contacts**: Sample customer inquiries
- **Admin User**: username: admin, password: admin123

---

## 🛠️ Management Commands

### Start Backend (SQLite):
```bash
python app_sqlite.py
```

### Start Backend (PostgreSQL):
```bash
python app.py
```

### Initialize Database:
```bash
python init_database.py
```

### Test Connection:
```bash
curl http://localhost:5000/api/health
```

---

## 🔒 Security Features

### Implemented:
- ✅ **Input Validation**: All user inputs validated
- ✅ **SQL Injection Prevention**: Parameterized queries
- ✅ **Password Hashing**: bcrypt for secure authentication
- ✅ **CORS Configuration**: Cross-origin request handling
- ✅ **Error Handling**: Secure error responses

### Production Recommendations:
- 🔐 Use HTTPS in production
- 🔐 Change default admin password
- 🔐 Implement rate limiting
- 🔐 Add logging and monitoring
- 🔐 Use environment variables for secrets

---

## 📈 Performance Optimization

### Current Optimizations:
- ✅ **Database Indexing**: Proper indexes on key fields
- ✅ **Connection Pooling**: Efficient database connections
- ✅ **Caching Headers**: Browser caching optimization
- ✅ **Error Handling**: Graceful error responses

### Frontend Optimizations:
- ✅ **Lazy Loading**: Images and components
- ✅ **Debouncing**: Form inputs and API calls
- ✅ **Performance Monitoring**: Core Web Vitals tracking
- ✅ **Resource Optimization**: Minified CSS/JS

---

## 🚀 Deployment Guide

### Development (Current):
- Frontend: Python HTTP Server (port 8080)
- Backend: Flask Development Server (port 5000)
- Database: SQLite file

### Production Recommendations:
```bash
# Frontend: Nginx or Apache
# Backend: Gunicorn + Nginx
# Database: PostgreSQL
# SSL: Let's Encrypt Certificate
# Monitoring: Application logging
```

---

## 📞 Support & Troubleshooting

### Common Issues:
1. **Port Already in Use**: Change port in app.py
2. **Database Connection**: Check PostgreSQL service
3. **CORS Errors**: Verify frontend URL configuration
4. **Permission Errors**: Run as administrator

### Debug Mode:
Backend is running in debug mode. Check console for detailed error messages.

### Health Check:
Always test: http://localhost:5000/api/health

---

## 🎉 Next Steps

Your RoofX Construction backend is now fully operational!

### Immediate Actions:
1. ✅ Test the contact form on frontend
2. ✅ Check admin panel for submissions
3. ✅ Browse materials catalog
4. ✅ Verify all API endpoints

### Future Enhancements:
- 📧 Email notifications for new contacts
- 📊 Advanced reporting and analytics
- 🔄 Material inventory management
- 📱 Mobile API optimization
- 🔍 Advanced search and filtering

---

**🏗️ RoofX Construction Backend Setup Complete!**

Your industrial materials supply website is now ready for business with a robust, scalable backend system.
