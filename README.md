# README.md
# =============================
"""
# User Management Microservice

A FastAPI-based CRUD microservice for user management with JWT authentication, deployed on Render with MongoDB Atlas.

## Features
- Clean Architecture (Domain, Repository, Routes, Security layers)
- User registration and authentication
- JWT token-based authorization
- Password hashing with bcrypt
- MongoDB Atlas integration with TLS/SSL
- Docker containerization
- Deployed on Render

## API Endpoints

### Public Endpoints
- `POST /api/users/register` - Register a new user
- `POST /api/users/login` - Login and get JWT token

### Protected Endpoints (Require JWT Token)
- `GET /api/users/me` - Get current user profile
- `GET /api/users` - Get all users
- `GET /api/users/{id}` - Get user by ID
- `PUT /api/users/{id}` - Update user (own profile only)
- `DELETE /api/users/{id}` - Delete user (own account only)

### Health Endpoints
- `GET /health` - Basic health check
- `GET /health/db` - Database connectivity check

## Project Structure
```
user-service/
├── app/
│   ├── domain/          # Business entities and models
│   ├── repository/      # Database operations
│   ├── routes/          # API endpoints
│   ├── security/        # JWT and password handling
│   └── main.py          # FastAPI application
├── Dockerfile
├── requirements.txt
└── README.md
```

## Local Development

### Prerequisites
- Python 3.11+
- MongoDB Atlas account
- Docker (optional)

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/user-service.git
cd user-service
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file (DO NOT COMMIT):
```
MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority
DB_NAME=user_db
JWT_SECRET=your-random-secret-key-here
```

5. Run the application:
```bash
uvicorn app.main:app --reload
```

6. Access API docs: http://localhost:8000/docs

## Docker Deployment

### Build and run locally:
```bash
docker build -t user-service .
docker run -p 8000:8000 \
  -e MONGO_URI="your_mongodb_uri" \
  -e DB_NAME="user_db" \
  -e JWT_SECRET="your_secret" \
  user-service
```

## Render Deployment

### Prerequisites
- GitHub/GitLab repository
- Render account
- MongoDB Atlas M0 cluster

### MongoDB Atlas Setup

1. Create M0 (free) cluster at https://www.mongodb.com/cloud/atlas
2. **Database Access**: Create database user
   - Username: `your_username`
   - Password: Generate secure password
3. **Network Access**: Add IP addresses
   - Click "Add IP Address"
   - Add Render's outbound IPs or `0.0.0.0/0` for testing
   - Wait 2-3 minutes for activation
4. **Connect**: Get connection string
   - Click "Connect" → "Drivers"
   - Copy connection string
   - Replace `<password>` with your actual password

### Render Setup

1. Push code to GitHub
2. Create new **Web Service** on Render
3. Connect your GitHub repository
4. Configure:
   - **Name**: user-management-api
   - **Environment**: Docker
   - **Region**: Choose closest to you
5. **Environment Variables**:
   - `MONGO_URI`: `mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority`
   - `DB_NAME`: `user_db`
   - `JWT_SECRET`: Generate random string (use: `openssl rand -hex 32`)
6. Click "Create Web Service"
7. Wait 5-10 minutes for deployment

### Testing Deployment

1. Check health:
```bash
curl https://your-app.onrender.com/health/db
```

2. Register a user:
```bash
curl -X POST https://your-app.onrender.com/api/users/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","username":"testuser","password":"secret123"}'
```

3. Login:
```bash
curl -X POST https://your-app.onrender.com/api/users/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"secret123"}'
```

4. Use the token from login response:
```bash
curl https://your-app.onrender.com/api/users/me \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## API Usage Examples

### 1. Register User
```bash
curl -X POST https://your-app.onrender.com/api/users/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "username": "john",
    "full_name": "John Doe",
    "phone": "+1234567890",
    "password": "securepass123"
  }'
```

### 2. Login
```bash
curl -X POST https://your-app.onrender.com/api/users/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "securepass123"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. Get Current User (Protected)
```bash
curl https://your-app.onrender.com/api/users/me \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 4. Update User (Protected)
```bash
curl -X PUT https://your-app.onrender.com/api/users/{user_id} \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "full_name": "John Smith",
    "phone": "+9876543210"
  }'
```

### 5. Delete User (Protected)
```bash
curl -X DELETE https://your-app.onrender.com/api/users/{user_id} \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `MONGO_URI` | MongoDB Atlas connection string | Yes |
| `DB_NAME` | Database name | Yes |
| `JWT_SECRET` | Secret key for JWT tokens | Yes |
| `PORT` | Server port (set by Render) | No |

## TLS/SSL Handling

MongoDB Atlas requires TLS/SSL connections. The Dockerfile includes:
```dockerfile
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates openssl && \
    update-ca-certificates
```

This installs system certificates required for secure MongoDB Atlas connections.

## Security Features

- **Password Hashing**: Bcrypt with automatic salting
- **JWT Tokens**: 30-minute expiration, HS256 algorithm
- **Authorization**: Users can only modify/delete their own accounts
- **Input Validation**: Pydantic models with email validation
- **Error Handling**: User-friendly error messages without exposing internals

## Troubleshooting

### MongoDB Connection Failed
- Verify IP whitelist in MongoDB Atlas (0.0.0.0/0 or Render IPs)
- Check connection string format
- Ensure database user credentials are correct
- Wait 2-3 minutes after adding IPs

### 502 Bad Gateway on Render
- Check Render logs for errors
- Verify environment variables are set correctly
- Ensure MongoDB connection is working

### Invalid Token Errors
- Check JWT_SECRET is set
- Tokens expire after 30 minutes - login again
- Use correct format: `Authorization: Bearer TOKEN`

## Author
[Your Name]

## License
MIT
"""

# ========================================
# DEPLOYMENT INSTRUCTIONS
# ========================================
"""
STEP-BY-STEP DEPLOYMENT TO RENDER:

1. CREATE PROJECT STRUCTURE:
   mkdir -p user-service/app/{domain,repository,routes,security}
   touch user-service/app/{domain,repository,routes,security}/__init__.py

2. COPY ALL FILES to their respective locations

3. SETUP MONGODB ATLAS:
   - Go to mongodb.com/cloud/atlas
   - Create free M0 cluster
   - Database Access → Add user (save password!)
   - Network Access → Add IP: 0.0.0.0/0 (or Render IPs)
   - Connect → Drivers → Copy connection string

4. PUSH TO GITHUB:
   cd user-service
   git init
   git add .
   git commit -m "Initial commit - User Management API"
   git branch -M main
   git remote add origin https://github.com/yourusername/user-service.git
   git push -u origin main

5. DEPLOY TO RENDER:
   - Go to render.com → New → Web Service
   - Connect your GitHub repo
   - Name: user-management-api
   - Environment: Docker
   - Add Environment Variables:
     * MONGO_URI = mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority
     * DB_NAME = user_db
     * JWT_SECRET = (generate with: openssl rand -hex 32)
   - Click "Create Web Service"
   - Wait 5-10 minutes for deployment

6. TEST YOUR API:
   # Health check
   curl https://your-app.onrender.com/health/db
   
   # Register user
   curl -X POST https://your-app.onrender.com/api/users/register \
     -H "Content-Type: application/json" \
     -d '{"email":"test@test.com","username":"test","password":"test123"}'
   
   # Login
   curl -X POST https://your-app.onrender.com/api/users/login \
     -H "Content-Type: application/json" \
     -d '{"email":"test@test.com","password":"test123"}'
   
   # Use token from response
   curl https://your-app.onrender.com/api/users/me \
     -H "Authorization: Bearer YOUR_TOKEN"

7. INTERACTIVE TESTING:
   Visit: https://your-app.onrender.com/docs
   Click "Authorize" and enter: Bearer YOUR_TOKEN

8. SUBMISSION:
   - Create SurnameName.txt with:
     * GitHub URL
     * Render URL
   - Submit via course portal
   - Ensure app is live and accessible