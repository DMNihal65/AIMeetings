# AI Meetings - Video Analysis Platform

A comprehensive platform for analyzing meeting videos using AI to extract insights, transcribe conversations, and provide meeting summaries.

## 🚀 Features

- **Video Upload & Processing**: Support for various video formats
- **AI-Powered Analysis**: Transcription, sentiment analysis, and key insights extraction
- **User Authentication**: Secure user management system
- **Meeting Management**: Organize and track meeting history
- **Real-time Processing**: Live status updates during video analysis
- **Responsive UI**: Modern, mobile-friendly interface

## 🏗️ Architecture

- **Frontend**: React.js with Vite, Zustand for state management, Tailwind CSS
- **Backend**: FastAPI (Python), MongoDB with Beanie ODM
- **AI Services**: Google Gemini for content analysis
- **File Storage**: Local file system with organized user uploads
- **Authentication**: JWT-based authentication system

## 📋 Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **MongoDB** (local or cloud instance)
- **Google Gemini API Key**

## 🛠️ Installation & Setup

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd AIMeetings
```

### 2. Backend Setup

#### Install Python Dependencies

```bash
cd backend
python -m venv venv

# Activate virtual environment
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### Environment Configuration

Create a `.env` file in the `backend` directory:

```bash
cp env.example .env
```

Edit `.env` with your configuration:

```env
# Database
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=ai_meetings

# Security
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Google Gemini API
GEMINI_API_KEY=your-gemini-api-key

# Server
HOST=0.0.0.0
PORT=8000
DEBUG=True

# CORS
ALLOWED_ORIGINS=["http://localhost:3000", "http://localhost:5173"]
```

#### Start MongoDB

```bash
# Start MongoDB service (Windows)
net start MongoDB

# macOS (with Homebrew)
brew services start mongodb-community

# Linux
sudo systemctl start mongod
```

#### Run Backend Server

```bash
# Development mode
python run.py

# Or using uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend will be available at `http://localhost:8000`

### 3. Frontend Setup

#### Install Node.js Dependencies

```bash
cd frontend
npm install
```

#### Environment Configuration

Create a `.env` file in the `frontend` directory:

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_NAME=AI Meetings
```

#### Run Frontend Development Server

```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

## 🚀 Running the Application

### Development Mode

1. **Start Backend**: 
   ```bash
   cd backend
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   python run.py
   ```

2. **Start Frontend** (in a new terminal):
   ```bash
   cd frontend
   npm run dev
   ```

3. **Access the Application**:
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Production Mode

#### Backend

```bash
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

#### Frontend

```bash
cd frontend
npm run build
npm run preview
```

## 📁 Project Structure

```
AIMeetings/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── core/           # Core functionality
│   │   ├── models/         # Database models
│   │   ├── services/       # Business logic
│   │   └── utils/          # Utility functions
│   ├── uploads/            # User file uploads
│   ├── requirements.txt    # Python dependencies
│   └── run.py             # Server entry point
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── stores/         # Zustand state management
│   │   └── lib/            # Utility libraries
│   ├── package.json        # Node.js dependencies
│   └── vite.config.js      # Vite configuration
├── Guide.md                # Development guide
├── MVP.md                  # Minimum viable product specs
└── README.md               # This file
```

## 🔧 API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/refresh` - Refresh access token

### Meetings
- `GET /api/meetings/` - List user meetings
- `POST /api/meetings/` - Create new meeting
- `GET /api/meetings/{id}` - Get meeting details
- `DELETE /api/meetings/{id}` - Delete meeting

### File Upload
- `POST /api/upload/` - Upload video file
- `GET /api/upload/{filename}` - Download file

### Health Check
- `GET /api/health` - API health status

## 🧪 Testing

### Backend Tests

```bash
cd backend
pytest
```

### Frontend Tests

```bash
cd frontend
npm test
```

## 🚀 Deployment

### Backend Deployment

1. **Docker** (recommended):
   ```bash
   docker build -t ai-meetings-backend .
   docker run -p 8000:8000 ai-meetings-backend
   ```

2. **Cloud Platforms**:
   - **Heroku**: Use the `Procfile` and deploy to Heroku
   - **AWS**: Deploy to EC2 or use AWS Lambda
   - **Google Cloud**: Deploy to Cloud Run or App Engine

### Frontend Deployment

1. **Build the application**:
   ```bash
   npm run build
   ```

2. **Deploy to**:
   - **Vercel**: Connect your GitHub repository
   - **Netlify**: Drag and drop the `dist` folder
   - **AWS S3**: Upload the `dist` folder to S3

## 🔒 Security Features

- JWT-based authentication
- CORS protection
- Rate limiting
- Input validation
- Secure file upload handling
- Environment variable protection

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

If you encounter any issues:

1. Check the [Issues](https://github.com/yourusername/AIMeetings/issues) page
2. Create a new issue with detailed information
3. Contact the development team

## 🔄 Updates & Maintenance

- **Regular Updates**: Check for dependency updates monthly
- **Security Patches**: Monitor security advisories
- **Performance Monitoring**: Use built-in logging and monitoring
- **Backup Strategy**: Regular database and file backups

---

**Happy Coding! 🎉**
