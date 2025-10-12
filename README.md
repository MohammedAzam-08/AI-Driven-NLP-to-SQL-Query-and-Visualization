# 🚀 AI-Driven NLP to SQL Query and Visualization

> **Transform natural language into SQL queries with AI-powered database interactions**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![React](https://img.shields.io/badge/React-18.0+-61DAFB.svg)](https://reactjs.org)
[![Flask](https://img.shields.io/badge/Flask-2.0+-green.svg)](https://flask.palletsprojects.com)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)](https://docker.com)

An intelligent web application that converts natural language queries into SQL statements using Google Gemini AI, executes them against MySQL databases, and presents results through interactive visualizations.

## 🌟 Key Features

- 🤖 **AI-Powered**: Google Gemini AI converts natural language to SQL
- 🗄️ **Multi-Database Support**: Connect to any MySQL server
- 📊 **Interactive Visualizations**: Dynamic charts and tables
- 🎯 **Smart Schema Detection**: Automatic database structure recognition  
- 🔐 **Admin Dashboard**: User management and system monitoring
- 🐳 **Docker Ready**: One-command deployment
- 🔒 **Secure**: Session management and input validation
- 📱 **Responsive**: Modern React frontend

## 🏗️ Architecture

```
AI-Driven-NLP-to-SQL-Query-and-visualization/
├── 🖥️  backend/                 # Flask API Backend
│   ├── 🛣️  api/                # REST API endpoints
│   ├── ⚙️  core/               # Business logic & AI integration
│   ├── 📊 models/              # Data models & schemas
│   ├── 🔧 utils/               # Utilities & helpers
│   ├── 🎨 templates/           # Jinja2 templates  
│   ├── 📁 static/              # Static assets
│   └── 🧪 tests/               # Backend tests
├── 🌐 frontend/                # React Frontend
│   ├── 🎯 components/          # Reusable UI components
│   ├── 📄 pages/               # Page-level components
│   ├── 🔗 services/            # API communication layer
│   ├── 🎣 hooks/               # Custom React hooks
│   └── 🌍 context/             # Global state management
├── 🗃️  database/               # SQL files & migrations
├── 🔧 scripts/                 # Setup & utility scripts
└── 🐳 docker/                  # Container configurations
```

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.8+** - [Download Python](https://python.org)
- **Node.js 16+** - [Download Node.js](https://nodejs.org) 
- **MySQL Server** - [Download MySQL](https://dev.mysql.com/downloads/) or use XAMPP
- **Google Gemini API Key** - [Get API Key](https://makersuite.google.com/app/apikey)

## 🚀 Quick Start

### Option 1: 🐳 Docker (Recommended)

```bash
# 1. Clone the repository
git clone https://github.com/MohammedAzam-08/AI-Driven-NLP-to-SQL-Query-and-Visualization.git
cd AI-Driven-NLP-to-SQL-Query-and-Visualization

# 2. Configure environment
cp .env.example .env
# Edit .env with your MySQL credentials and Gemini API key

# 3. Start with Docker Compose
docker-compose up -d

# 🎉 Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:5000
# PhpMyAdmin: http://localhost:8080
```

### Option 2: 🔧 Manual Setup

```bash
# 1. Clone and navigate
git clone https://github.com/MohammedAzam-08/AI-Driven-NLP-to-SQL-Query-and-Visualization.git
cd AI-Driven-NLP-to-SQL-Query-and-Visualization

# 2. Backend Setup
cd backend
python -m venv venv

# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt

# 3. Frontend Setup (new terminal)
cd frontend
npm install

# 4. Environment Configuration
cp .env.example .env
# Edit .env file with your settings

# 5. Start Backend (Terminal 1)
cd backend
python main.py

# 6. Start Frontend (Terminal 2) 
cd frontend
npm start
```

### Option 3: 🤖 Automated Setup

```bash
# Run the setup script
python scripts/setup_env.py
```

## ⚙️ Configuration

### 📝 Environment Variables

Create a `.env` file from the template:

```bash
cp .env.example .env
```

Configure the following variables:

```env
# 🗄️ Database Configuration
DB_HOST=localhost
DB_PORT=3306
DB_USERNAME=root
DB_PASSWORD=your_mysql_password

# 🤖 Google Gemini AI
GEMINI_API_KEY=your_gemini_api_key_here

# 🔐 Flask Security
SECRET_KEY=your_secret_key_here
FLASK_ENV=development

# 🌐 CORS Settings
CORS_ORIGINS=http://localhost:3000

# ⏱️ Session Settings  
SESSION_TIMEOUT=3600
```

### 🔑 Getting Your Gemini API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the generated API key
5. Add it to your `.env` file or use the app's "Set API Key" page

## 📖 How to Use

### 1️⃣ Initial Setup
1. **Open the application**: http://localhost:3000
2. **Configure Gemini API**: Go to Settings → Set API Key
3. **Connect Database**: Enter MySQL connection details
4. **Select Database**: Choose from available databases

### 2️⃣ Database Connection Flow
```
📝 Connect Database → 🗄️ Select Database → 💬 Ask Questions
```

1. **Connect Database** (`/connect-db`):
   - Enter MySQL server credentials
   - Host, port, username, password

2. **Select Database** (`/select-db`):
   - Choose from detected databases
   - System auto-detects schema

3. **Query Interface** (`/query`):
   - Ask questions in natural language
   - View SQL translation
   - See results in tables/charts

### 3️⃣ Sample Queries to Try

| 💭 Natural Language | 🔍 What it finds |
|---------------------|------------------|
| "Show me all students" | Lists all student records |
| "How many courses are there?" | Count of total courses |
| "Find students with grades above 85" | High-performing students |
| "List professors by department" | Faculty organization |
| "Show enrollment statistics" | Course enrollment data |
| "Which courses have no students?" | Empty courses |
| "Average age by department" | Demographic analysis |

### 4️⃣ Advanced Queries

| 🧠 Complex Questions | 📊 Advanced Analysis |
|---------------------|---------------------|
| "Department with highest average student age" | Statistical comparison |
| "Courses with more than 5 students enrolled" | Enrollment filtering |
| "Students enrolled in all department courses" | Comprehensive enrollment |
| "Female students with average grade 'A'" | Demographic performance |
| "Student enrollment trends by year" | Time-based analysis |

## 🌐 Application URLs

| Service | URL | Purpose |
|---------|-----|---------|
| 🌐 **Frontend** | http://localhost:3000 | Main application interface |
| 🔗 **Backend API** | http://localhost:5000 | REST API endpoints |
| 🗄️ **phpMyAdmin** | http://localhost:8080 | Database administration |
| 👑 **Admin Panel** | http://localhost:3000/admin | System management |

## 🔐 Admin Access

### Default Credentials
```
👤 Username: admin
🔑 Password: admin123
```

> **⚠️ Note**: Currently supports database table management. Additional admin features in development.

## 🛠️ API Endpoints

### 🔧 Configuration
```http
POST /api/config/gemini-key    # Set Gemini API key
GET  /api/config/status        # Get configuration status
```

### 🗄️ Database Operations  
```http
POST /api/database/test-connection  # Test database connection
POST /api/database/connect          # Connect to database  
GET  /api/database/schema           # Get database schema
POST /api/database/execute          # Execute SQL query
```

### 🧠 Query Processing
```http
POST /api/query/nlp-to-sql     # Convert NLP to SQL
POST /api/query/execute-nlp    # Execute NLP query
GET  /api/query/suggestions    # Get query suggestions
GET  /api/query/history        # Get query history
```

## 🗄️ Database Setup

### Using XAMPP (Recommended for Development)
1. **Install XAMPP** - Includes Apache, MySQL, PHP
2. **Start MySQL** service
3. **Default Connection**:
   - Host: `localhost`
   - Port: `3306` 
   - Username: `root`
   - Password: *(leave empty)*

### Using Standard MySQL
```python
# Update database configuration
db_config = {
    'host': 'localhost',
    'user': 'root', 
    'password': 'your_mysql_password',
    'database': 'your_database_name'
}
```

### Sample Database
Import the provided college database:
```bash
mysql -u root -p < database/college.sql
```

## 🚨 Troubleshooting

### Common Issues

**🔴 Backend fails to start**
```bash
# Check Python version
python --version

# Verify virtual environment
which python  # Should point to venv

# Reinstall dependencies
pip install -r backend/requirements.txt
```

**🔴 Frontend fails to start**
```bash
# Clear cache and reinstall
npm cache clean --force
rm -rf node_modules
npm install
```

**🔴 Database connection fails**
```bash
# Test MySQL connection
mysql -h localhost -u root -p

# Check MySQL service (Windows)
services.msc

# Check MySQL service (Linux)
sudo systemctl status mysql
```

**🔴 Gemini API errors**
- ✅ Verify API key is correct
- ✅ Check API quotas and billing
- ✅ Ensure internet connection
- ✅ Test with simple query first

## 📊 Performance Tips

### 🗄️ Database Optimization
- Add indexes on frequently queried columns
- Use connection pooling for production
- Monitor query performance

### 🌐 Frontend Optimization  
- Enable React production build: `npm run build`
- Implement code splitting for large apps
- Use caching for API responses

### 🔒 Security Best Practices
- Use environment variables for all secrets
- Implement rate limiting in production
- Validate all user inputs
- Use HTTPS in production deployment

## 🚀 Deployment

### 🐳 Production with Docker
```bash
# Build and deploy
docker-compose -f docker-compose.prod.yml up -d
```

### 🔧 Manual Production Deployment
```bash
# Backend with Gunicorn
cd backend
gunicorn -w 4 -b 0.0.0.0:5000 main:app

# Frontend build and serve
cd frontend  
npm run build
serve -s build -l 3000
```

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests  
cd frontend
npm test

# Integration tests
python scripts/test_connections.py
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -m 'Add feature'`
4. Push to branch: `git push origin feature-name`  
5. Submit a Pull Request

## 📄 License

This project is developed for **educational and hackathon purposes**.

## 🆘 Support

- 📚 **Documentation**: Check project files
- 🐛 **Issues**: Create GitHub issues
- 💬 **Discussions**: Use GitHub discussions

---

**Made with ❤️ for the AI community** | **Happy Coding! 🚀**
