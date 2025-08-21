# AI Meeting Intelligence Platform - Backend

A FastAPI-based backend service that processes meeting recordings using Google Gemini AI to extract transcripts, summaries, action items, and key decisions.

## 🚀 Features

- **User Authentication**: JWT-based secure authentication system
- **File Upload**: Secure audio/video file upload with validation
- **AI Processing**: Automated transcription and analysis using Google Gemini
- **Meeting Management**: Full CRUD operations for meeting analyses
- **Real-time Status**: Background processing with status tracking
- **Security**: Rate limiting, CORS, input validation, and structured logging

## 🏗️ Architecture

### Tech Stack
- **Framework**: FastAPI (Python 3.8+)
- **Database**: MongoDB with Beanie ODM
- **AI Service**: Google Gemini API
- **Authentication**: JWT with bcrypt password hashing
- **File Storage**: Local filesystem (configurable)
- **Background Tasks**: FastAPI BackgroundTasks
- **Logging**: Structured logging with structlog

### Project Structure
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration settings
│   ├── database.py          # MongoDB connection management
│   ├── api/                 # API endpoints
│   │   ├── auth.py          # Authentication endpoints
│   │   ├── upload.py        # File upload endpoint
│   │   ├── meetings.py      # Meeting management endpoints
│   │   └── health.py        # Health check endpoints
│   ├── core/                # Core functionality
│   │   ├── security.py      # JWT and password utilities
│   │   └── deps.py          # FastAPI dependencies
│   ├── models/              # Database models
│   │   ├── user.py          # User model and schemas
│   │   └── analysis.py      # Analysis model and schemas
│   ├── services/            # Business logic services
│   │   ├── file_service.py  # File handling service
│   │   └── gemini_service.py # AI processing service
│   ├── middleware/          # Custom middleware
│   │   ├── cors.py          # CORS configuration
│   │   ├── logging.py       # Request logging
│   │   └── rate_limiting.py # Rate limiting
│   └── utils/               # Utility functions
│       └── validators.py    # Input validation utilities
├── requirements.txt         # Python dependencies
├── env.example             # Environment variables template
└── README.md               # This file
```

## 📋 API Endpoints

### Authentication
- `POST /api/auth/signup` - User registration
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user info
- `POST /api/auth/verify-token` - Verify JWT token

### File Upload
- `POST /api/upload/` - Upload meeting file for analysis
- `GET /api/upload/status` - Get upload configuration

### Meeting Management
- `GET /api/meetings/` - Get user's meeting analyses (paginated)
- `GET /api/meetings/status/{analysis_id}` - Get analysis status
- `GET /api/meetings/results/{analysis_id}` - Get analysis results
- `DELETE /api/meetings/{analysis_id}` - Delete analysis
- `GET /api/meetings/stats` - Get user statistics

### Health Checks
- `GET /api/health/` - Basic health check
- `GET /api/health/detailed` - Detailed health with dependencies
- `GET /api/health/ready` - Readiness check for orchestration
- `GET /api/health/live` - Liveness check for orchestration

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.8 or higher
- MongoDB (local or cloud)
- Google Gemini API key
- Redis (optional, for advanced background tasks)

### 1. Clone and Setup
```bash
cd backend
python -m venv venv

# Windows
venv\\Scripts\\activate

# Linux/Mac
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration
```bash
# Copy environment template
cp env.example .env

# Edit .env file with your configuration
```

### 3. Environment Variables
Create a `.env` file with the following variables:

```env
# Database Configuration
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=ai_meetings

# JWT Configuration
SECRET_KEY=your-super-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Google Gemini API
GEMINI_API_KEY=your-gemini-api-key-here

# File Upload Configuration
MAX_FILE_SIZE=104857600  # 100MB
UPLOAD_DIR=./uploads
ALLOWED_EXTENSIONS=mp3,wav,aac,mp4,mov,avi

# CORS Configuration
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173

# Application Configuration
DEBUG=True
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO
```

### 4. Start MongoDB
```bash
# Local MongoDB
mongod

# Or use MongoDB Atlas (cloud)
# Update MONGODB_URL in .env
```

### 5. Run the Application
```bash
# Development mode
python -m app.main

# Or using uvicorn directly
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## 🔐 Security Features

### Authentication & Authorization
- JWT tokens with configurable expiration
- Bcrypt password hashing
- Protected routes with user ownership verification
- Token validation on every protected request

### Rate Limiting
- Configurable rate limits per endpoint
- IP-based client identification
- Sliding window algorithm
- Custom limits for sensitive endpoints (signup, login, upload)

### Input Validation
- Pydantic models for request/response validation
- File type and size validation
- Email format validation
- Password strength requirements

### CORS Configuration
- Configurable allowed origins
- Credential support for authenticated requests
- Proper headers for cross-origin requests

## 🤖 AI Processing Flow

1. **File Upload**: User uploads audio/video file
2. **Validation**: File type, size, and format validation
3. **Storage**: Secure file storage with unique naming
4. **Background Processing**: Asynchronous AI analysis
5. **Transcription**: Google Gemini converts audio to text
6. **Analysis**: Extract summary, action items, and decisions
7. **Storage**: Save results to database
8. **Notification**: Update status for client polling

## 🔍 Monitoring & Logging

### Structured Logging
- JSON-formatted logs for easy parsing
- Request/response logging with timing
- Error tracking with stack traces
- Configurable log levels

### Health Checks
- Basic application health
- Database connectivity
- AI service configuration
- File storage accessibility

### Error Handling
- Comprehensive exception handling
- User-friendly error messages
- Detailed logging for debugging
- Graceful degradation

## 🧪 Testing

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest

# Run with coverage
pytest --cov=app
```

## 📈 Performance Considerations

### File Processing
- Asynchronous file operations
- Background task processing
- File size limits to prevent resource exhaustion
- Automatic cleanup of processed files

### Database Operations
- Indexed queries for fast lookups
- Connection pooling
- Async database operations
- Efficient pagination

### Caching Strategy
- In-memory rate limiting cache
- Consider Redis for production scaling
- File metadata caching

## 🚀 Deployment

### Production Setup
1. Set `DEBUG=False` in environment
2. Use strong `SECRET_KEY`
3. Configure MongoDB with authentication
4. Set up reverse proxy (nginx)
5. Use HTTPS
6. Configure log aggregation
7. Set up monitoring and alerts

### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app/ ./app/
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🔧 Configuration

### File Upload Limits
- Maximum file size: 100MB (configurable)
- Supported formats: mp3, wav, aac, mp4, mov, avi
- User-specific directories for file organization

### Rate Limiting Rules
- Signup: 5 requests per 5 minutes
- Login: 10 requests per 5 minutes  
- Upload: 10 requests per hour
- General API: 100 requests per hour

### Database Collections
- **users**: User accounts and authentication
- **analyses**: Meeting analysis results and metadata

## 🤝 Contributing

1. Follow PEP 8 style guidelines
2. Add type hints to all functions
3. Write comprehensive docstrings
4. Include unit tests for new features
5. Update documentation for API changes

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.
