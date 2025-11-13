from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.repository.user_repository import Database
from app.routes import users
import os

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    try:
        await Database.connect()
    except Exception as e:
        print(f"❌ Failed to connect to database: {e}")
        raise
    yield
    # Shutdown
    await Database.close()

app = FastAPI(
    title="User Management Microservice",
    description="A FastAPI microservice for managing users with JWT authentication",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(users.router)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "User Management API",
        "docs": "/docs",
        "health": "/health",
        "db_health": "/health/db"
    }

@app.get("/health")
async def health():
    """Basic health check"""
    return {"status": "healthy", "service": "user-management-api"}

@app.get("/health/db")
async def health_db():
    """Database health check - REQUIRED BY ASSIGNMENT"""
    try:
        await Database.client.admin.command('ping')
        db_name = Database.get_db().name
        return {
            "status": "healthy",
            "database": "connected",
            "db_name": db_name,
            "message": "MongoDB Atlas connection successful"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e),
            "message": "MongoDB Atlas connection failed"
        }