"""
Production-ready FastAPI application with enhanced features
"""
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import uvicorn
import asyncio
import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import httpx
from pydantic import BaseModel, ConfigDict, Field
import redis
import os
import logging
from contextlib import asynccontextmanager
from gemini_service import get_gemini_service
from voice_service import get_voice_service, get_web_voice_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/app.log') if os.path.exists('logs') else logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configuration
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",") if os.getenv("ALLOWED_ORIGINS") else ["*"]

# Rate limiting
limiter = Limiter(key_func=get_remote_address)

# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info(f"Starting AI Avatar API in {ENVIRONMENT} mode")
    logger.info("Initializing Gemini AI service...")
    try:
        get_gemini_service()
        logger.info("✓ Gemini AI service initialized")
    except Exception as e:
        logger.error(f"Failed to initialize Gemini AI: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI Avatar API")

# Create FastAPI app
app = FastAPI(
    title="AI Avatar API",
    description="Production-ready AI Companion Video Call & Chat Platform",
    version="1.0.0",
    docs_url="/docs" if ENVIRONMENT != "production" else None,
    redoc_url="/redoc" if ENVIRONMENT != "production" else None,
    lifespan=lifespan
)

# Add rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1000)

if ENVIRONMENT == "production":
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=os.getenv("ALLOWED_HOSTS", "*").split(",")
    )

# Redis connection with fallback
try:
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
    redis_client = redis.from_url(redis_url, decode_responses=True)
    redis_client.ping()
    logger.info("✓ Redis connected")
except Exception as e:
    logger.warning(f"Redis not available: {e}. Using in-memory storage")
    redis_client = None

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.room_connections: Dict[str, List[str]] = {}

    async def connect(self, websocket: WebSocket, room_id: str, user_id: str):
        await websocket.accept()
        connection_id = f"{room_id}_{user_id}"
        self.active_connections[connection_id] = websocket
        
        if room_id not in self.room_connections:
            self.room_connections[room_id] = []
        self.room_connections[room_id].append(connection_id)
        logger.info(f"WebSocket connected: {connection_id}")

    def disconnect(self, room_id: str, user_id: str):
        connection_id = f"{room_id}_{user_id}"
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]
        
        if room_id in self.room_connections:
            if connection_id in self.room_connections[room_id]:
                self.room_connections[room_id].remove(connection_id)
        logger.info(f"WebSocket disconnected: {connection_id}")

    async def send_personal_message(self, message: dict, room_id: str, user_id: str):
        connection_id = f"{room_id}_{user_id}"
        if connection_id in self.active_connections:
            try:
                await self.active_connections[connection_id].send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Error sending message to {connection_id}: {e}")

    async def broadcast_to_room(self, message: dict, room_id: str, exclude_user: str = None):
        if room_id in self.room_connections:
            for connection_id in self.room_connections[room_id]:
                if exclude_user and connection_id.endswith(f"_{exclude_user}"):
                    continue
                if connection_id in self.active_connections:
                    try:
                        await self.active_connections[connection_id].send_text(json.dumps(message))
                    except Exception as e:
                        logger.error(f"Error broadcasting to {connection_id}: {e}")

manager = ConnectionManager()

# Pydantic models with validation
class CreateRoomRequest(BaseModel):
    companion_id: str = Field(..., min_length=1, max_length=10)
    user_id: str = Field(..., min_length=1, max_length=100)

class RoomResponse(BaseModel):
    room_id: str
    companion_id: str
    user_id: str
    expires_at: str
    status: str = "active"

class WebRTCConfig(BaseModel):
    ice_servers: List[dict]

class Companion(BaseModel):
    id: str
    name: str
    avatar_url: str
    voice_id: str
    description: str

class ChatMessage(BaseModel):
    room_id: str = Field(..., min_length=1)
    from_user: str = Field(..., min_length=1)
    text: str = Field(..., min_length=1, max_length=2000)
    timestamp: str
    companion_id: Optional[str] = None

class VoiceRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=500)
    companion_id: str
    voice_enabled: bool = True

class HealthCheck(BaseModel):
    status: str
    environment: str
    timestamp: str
    services: Dict[str, bool]

# In-memory storage (use database in production)
rooms: Dict[str, dict] = {}

# Health check endpoint
@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Health check endpoint for monitoring"""
    services = {
        "redis": redis_client is not None,
        "gemini_ai": True  # Add actual check
    }
    
    return HealthCheck(
        status="healthy" if all(services.values()) else "degraded",
        environment=ENVIRONMENT,
        timestamp=datetime.now().isoformat(),
        services=services
    )

@app.get("/")
@limiter.limit("100/minute")
async def root(request: Request):
    """API root endpoint"""
    return {
        "name": "AI Avatar API",
        "version": "1.0.0",
        "status": "running",
        "environment": ENVIRONMENT,
        "docs": "/docs" if ENVIRONMENT != "production" else "disabled"
    }

@app.get("/api/status")
@limiter.limit("60/minute")
async def get_status(request: Request):
    """Get API status and statistics"""
    return {
        "status": "operational",
        "active_rooms": len(rooms),
        "active_connections": len(manager.active_connections),
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/video/rooms", response_model=RoomResponse)
@limiter.limit("20/minute")
async def create_room(request: Request, room_request: CreateRoomRequest):
    """Create a new video call room"""
    try:
        room_id = str(uuid.uuid4())
        expires_at = datetime.now() + timedelta(hours=1)
        
        room_data = {
            "room_id": room_id,
            "companion_id": room_request.companion_id,
            "user_id": room_request.user_id,
            "expires_at": expires_at.isoformat(),
            "status": "active",
            "created_at": datetime.now().isoformat()
        }
        
        rooms[room_id] = room_data
        if redis_client:
            try:
                redis_client.setex(f"room:{room_id}", 3600, json.dumps(room_data))
            except Exception as e:
                logger.error(f"Redis error: {e}")
        
        logger.info(f"Room created: {room_id}")
        return RoomResponse(**room_data)
    except Exception as e:
        logger.error(f"Error creating room: {e}")
        raise HTTPException(status_code=500, detail="Failed to create room")

@app.get("/api/video/rooms/{room_id}")
@limiter.limit("60/minute")
async def get_room(request: Request, room_id: str):
    """Get room information"""
    if room_id not in rooms:
        raise HTTPException(status_code=404, detail="Room not found")
    
    room_data = rooms[room_id]
    return {
        "room_id": room_id,
        "status": room_data["status"],
        "created_at": room_data.get("created_at")
    }

@app.get("/api/webrtc/config", response_model=WebRTCConfig)
@limiter.limit("100/minute")
async def get_webrtc_config(request: Request):
    """Get WebRTC configuration"""
    return WebRTCConfig(
        ice_servers=[
            {"urls": ["stun:stun.l.google.com:19302"]},
            {"urls": ["stun:stun1.l.google.com:19302"]}
        ]
    )

@app.get("/api/companions")
@limiter.limit("100/minute")
async def get_companions(request: Request):
    """Get list of AI companions"""
    try:
        companions = [
            {
                "id": "1",
                "name": "Suheb",
                "avatar_url": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&crop=face",
                "voice_id": "pNInz6obpgDQGcFmaJgB",
                "description": "Friendly AI companion, tech enthusiast who loves to help and chat!"
            },
            {
                "id": "2", 
                "name": "Rohit",
                "avatar_url": "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=150&h=150&fit=crop&crop=face",
                "voice_id": "EXAVITQu4vr4xnSDxMaL",
                "description": "Professional AI assistant with deep expertise in technology"
            },
            {
                "id": "3",
                "name": "Arif",
                "avatar_url": "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=150&h=150&fit=crop&crop=face",
                "voice_id": "JBFqnCBsd6RMkjVDRZzb",
                "description": "Tech-savvy innovator, passionate about AI and innovation"
            }
        ]
        logger.info(f"Companions fetched: {len(companions)}")
        return companions
    except Exception as e:
        logger.error(f"Error fetching companions: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch companions")

@app.post("/api/chat/messages")
@limiter.limit("30/minute")
async def send_chat_message(request: Request, message: ChatMessage):
    """Send chat message and get AI response"""
    try:
        # Store user message
        message_data = {
            "room_id": message.room_id,
            "from": message.from_user,
            "text": message.text,
            "timestamp": message.timestamp
        }
        if redis_client:
            try:
                redis_client.lpush(f"chat:{message.room_id}", json.dumps(message_data))
                redis_client.expire(f"chat:{message.room_id}", 3600)
            except Exception as e:
                logger.error(f"Redis error: {e}")
        
        # Generate AI response
        ai_response = None
        if message.companion_id:
            try:
                gemini_service = get_gemini_service()
                room_context = f"Chat with {message.companion_id}"
                
                ai_response = await gemini_service.generate_chat_response(
                    message.text, 
                    message.companion_id, 
                    room_context
                )
                
                # Store AI response
                ai_message_data = {
                    "room_id": message.room_id,
                    "from": "ai_companion",
                    "text": ai_response,
                    "timestamp": datetime.now().isoformat()
                }
                if redis_client:
                    try:
                        redis_client.lpush(f"chat:{message.room_id}", json.dumps(ai_message_data))
                    except Exception as e:
                        logger.error(f"Redis error: {e}")
                
                logger.info(f"AI response generated for companion {message.companion_id}")
            except Exception as e:
                logger.error(f"Error generating AI response: {e}")
                ai_response = "I'm having trouble processing that right now. Could you try again?"
        
        return {
            "status": "success", 
            "message": "Message sent",
            "ai_response": ai_response
        }
    except Exception as e:
        logger.error(f"Error in send_chat_message: {e}")
        raise HTTPException(status_code=500, detail="Failed to send message")

@app.get("/api/chat/messages/{room_id}")
@limiter.limit("60/minute")
async def get_chat_messages(request: Request, room_id: str):
    """Get chat message history"""
    if redis_client:
        try:
            messages = redis_client.lrange(f"chat:{room_id}", 0, -1)
            return [json.loads(msg) for msg in reversed(messages)]
        except Exception as e:
            logger.error(f"Redis error: {e}")
    return []

@app.post("/api/ai/video-response")
@limiter.limit("30/minute")
async def get_video_ai_response(request: Request, message: ChatMessage):
    """Generate AI response for video call interactions"""
    try:
        if not message.companion_id:
            raise HTTPException(status_code=400, detail="companion_id is required")
        
        gemini_service = get_gemini_service()
        room_context = f"Video call in room {message.room_id}"
        
        ai_response = await gemini_service.generate_video_call_response(
            message.text,
            message.companion_id,
            room_context
        )
        
        return ai_response
    except Exception as e:
        logger.error(f"Error generating video AI response: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate response")

@app.get("/api/ai/greeting/{companion_id}")
@limiter.limit("60/minute")
async def get_ai_greeting(request: Request, companion_id: str, call_type: str = "chat"):
    """Get personalized greeting from AI companion"""
    try:
        gemini_service = get_gemini_service()
        greeting = await gemini_service.generate_greeting(companion_id, call_type)
        
        return {
            "greeting": greeting,
            "companion_id": companion_id,
            "call_type": call_type
        }
    except Exception as e:
        logger.error(f"Error generating greeting: {e}")
        return {
            "greeting": "Hello! I'm excited to chat with you today!",
            "companion_id": companion_id,
            "call_type": call_type
        }

@app.post("/api/voice/speak")
@limiter.limit("30/minute")
async def speak_text(request: Request, voice_request: VoiceRequest):
    """Generate speech for AI companion responses"""
    try:
        if not voice_request.voice_enabled:
            return {"status": "disabled", "message": "Voice disabled"}
        
        web_voice_service = get_web_voice_service()
        speech_script = web_voice_service.generate_speech_script(
            voice_request.text, 
            voice_request.companion_id
        )
        
        return {
            "status": "success",
            "speech_script": speech_script,
            "text": voice_request.text,
            "companion_id": voice_request.companion_id
        }
    except Exception as e:
        logger.error(f"Error generating speech: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate speech")

@app.get("/api/voice/available")
@limiter.limit("60/minute")
async def get_available_voices(request: Request):
    """Get available voices"""
    try:
        voice_service = get_voice_service()
        voices = voice_service.get_available_voices()
        return {"status": "success", "voices": voices}
    except Exception as e:
        logger.error(f"Error getting voices: {e}")
        return {"status": "error", "message": "Failed to get voices"}

@app.websocket("/signal")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for WebRTC signaling"""
    room_id = None
    user_id = None
    
    try:
        await websocket.accept()
        
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            event_type = message.get("type")
            room_id = message.get("roomId")
            user_id = message.get("userId")
            
            if event_type == "join":
                await manager.connect(websocket, room_id, user_id)
                await manager.broadcast_to_room({
                    "type": "user_joined",
                    "userId": user_id,
                    "roomId": room_id
                }, room_id, user_id)
                
            elif event_type == "offer":
                await manager.broadcast_to_room({
                    "type": "offer",
                    "sdp": message.get("sdp"),
                    "from": user_id
                }, room_id, user_id)
                
            elif event_type == "answer":
                await manager.broadcast_to_room({
                    "type": "answer", 
                    "sdp": message.get("sdp"),
                    "from": user_id
                }, room_id, user_id)
                
            elif event_type == "candidate":
                await manager.broadcast_to_room({
                    "type": "candidate",
                    "candidate": message.get("candidate"),
                    "from": user_id
                }, room_id, user_id)
                
            elif event_type == "leave":
                await manager.broadcast_to_room({
                    "type": "user_left",
                    "userId": user_id,
                    "roomId": room_id
                }, room_id, user_id)
                manager.disconnect(room_id, user_id)
                
            elif event_type == "end":
                await manager.broadcast_to_room({
                    "type": "call_ended",
                    "roomId": room_id
                }, room_id)
                
            elif event_type == "chat_message":
                chat_text = message.get("text", "")
                companion_id = message.get("companionId", "")
                
                if companion_id and chat_text:
                    try:
                        gemini_service = get_gemini_service()
                        ai_response = await gemini_service.generate_video_call_response(
                            chat_text,
                            companion_id,
                            f"Live video call in room {room_id}"
                        )
                        
                        await manager.broadcast_to_room({
                            "type": "ai_message",
                            "text": ai_response["text"],
                            "companion": ai_response["companion"],
                            "timestamp": datetime.now().isoformat()
                        }, room_id)
                    except Exception as e:
                        logger.error(f"Error generating AI chat response: {e}")
                
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        if room_id and user_id:
            manager.disconnect(room_id, user_id)

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        status_code=404,
        content={"detail": "Endpoint not found", "path": str(request.url)}
    )

@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    logger.error(f"Internal server error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8001"))
    host = os.getenv("HOST", "127.0.0.1")
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info",
        access_log=True
    )
