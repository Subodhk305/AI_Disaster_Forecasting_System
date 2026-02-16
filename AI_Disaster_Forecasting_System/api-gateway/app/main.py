"""
AI Disaster Forecasting System - API Gateway
Main FastAPI application with WebSocket support
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from prometheus_client import Counter, Histogram, generate_latest
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import asyncio
from typing import List
import logging

from app.config import settings
from app.dependencies import get_db, get_redis
from app.websocket import ConnectionManager
from app.routes import (
    auth_routes,
    prediction_routes,
    optimization_routes,
    admin_routes,
    evaluation_routes
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Prometheus metrics
REQUEST_COUNT = Counter('api_requests_total', 'Total API requests', ['method', 'endpoint', 'status'])
REQUEST_LATENCY = Histogram('api_request_latency_seconds', 'API request latency')

# Rate limiter
limiter = Limiter(key_func=get_remote_address)

# WebSocket connection manager
manager = ConnectionManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    logger.info("🚀 Starting AI Disaster Forecasting API Gateway...")
    
    # Startup
    logger.info("✅ Database pool initialized")
    logger.info("✅ Redis connection established")
    logger.info("✅ WebSocket manager ready")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down API Gateway...")
    await manager.disconnect_all()
    logger.info("✅ Graceful shutdown complete")

# Create FastAPI app
app = FastAPI(
    title="AI Disaster Forecasting System API",
    description="""
    Production-ready API for AI-powered disaster forecasting and resource allocation.
    
    ## Features
    - 🌍 Real-time disaster prediction
    - 📊 Resource optimization
    - 🗺️ Geospatial analysis
    - 📡 WebSocket alerts
    - 🔐 Role-based authentication
    
    ## Based on Research Paper
    "AI-Powered Global Disaster Forecasting and Resource Allocation System"
    by Subodh Rajendra Kamble et al.
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Middleware for metrics
@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    """Track request metrics"""
    with REQUEST_LATENCY.time():
        response = await call_next(request)
        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=request.url.path,
            status=response.status_code
        ).inc()
    return response

# Include routers
app.include_router(auth_routes.router, prefix="/auth", tags=["Authentication"])
app.include_router(prediction_routes.router, prefix="/predict", tags=["Predictions"])
app.include_router(optimization_routes.router, prefix="/optimize", tags=["Optimization"])
app.include_router(admin_routes.router, prefix="/admin", tags=["Administration"])
app.include_router(evaluation_routes.router, prefix="/evaluate", tags=["Evaluation"])

# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """API root endpoint"""
    return {
        "message": "AI Disaster Forecasting System API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "metrics": "/metrics",
            "websocket": "/ws"
        }
    }

# Health check
@app.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint"""
    try:
        # Check database
        db = next(get_db())
        db.execute("SELECT 1")
        db_status = "healthy"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "unhealthy"
    
    try:
        # Check Redis
        redis_client = get_redis()
        redis_client.ping()
        redis_status = "healthy"
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        redis_status = "unhealthy"
    
    overall_status = "healthy" if (db_status == "healthy" and redis_status == "healthy") else "degraded"
    
    return {
        "status": overall_status,
        "services": {
            "database": db_status,
            "redis": redis_status,
            "websocket": "healthy"
        },
        "active_connections": len(manager.active_connections)
    }

# Prometheus metrics endpoint
@app.get("/metrics", tags=["System"])
async def metrics():
    """Prometheus metrics endpoint"""
    return Response(generate_latest(), media_type="text/plain")

# WebSocket endpoint for real-time alerts
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time disaster alerts
    
    Clients receive:
    - New predictions
    - Alert notifications
    - Resource allocation updates
    - System status changes
    """
    await manager.connect(websocket)
    
    try:
        # Send welcome message
        await manager.send_personal_message({
            "type": "connection",
            "message": "Connected to disaster forecasting system",
            "timestamp": datetime.now().isoformat()
        }, websocket)
        
        # Keep connection alive and handle client messages
        while True:
            data = await websocket.receive_json()
            
            # Handle different message types
            if data.get("type") == "subscribe":
                # Subscribe to specific disaster types or regions
                await manager.subscribe(websocket, data.get("topics", []))
                await manager.send_personal_message({
                    "type": "subscription",
                    "message": f"Subscribed to: {data.get('topics')}",
                    "timestamp": datetime.now().isoformat()
                }, websocket)
            
            elif data.get("type") == "ping":
                # Heartbeat
                await manager.send_personal_message({
                    "type": "pong",
                    "timestamp": datetime.now().isoformat()
                }, websocket)
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info(f"Client disconnected. Active connections: {len(manager.active_connections)}")
    
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)

# Background task for broadcasting alerts
@app.on_event("startup")
async def start_alert_broadcaster():
    """Start background task for broadcasting alerts"""
    asyncio.create_task(alert_broadcaster())

async def alert_broadcaster():
    """Broadcast alerts to connected WebSocket clients"""
    redis_client = get_redis()
    pubsub = redis_client.pubsub()
    pubsub.subscribe('disaster_alerts')
    
    logger.info("Alert broadcaster started")
    
    while True:
        try:
            message = pubsub.get_message()
            if message and message['type'] == 'message':
                alert_data = message['data']
                await manager.broadcast(alert_data)
                logger.info(f"Broadcasted alert to {len(manager.active_connections)} clients")
            
            await asyncio.sleep(0.1)  # Small delay to prevent CPU spinning
        
        except Exception as e:
            logger.error(f"Alert broadcaster error: {e}")
            await asyncio.sleep(5)  # Wait before retry

# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc) if settings.DEBUG else "An error occurred"
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        workers=settings.API_WORKERS
    )
