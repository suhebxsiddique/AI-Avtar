from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import asyncio
import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import httpx
from pydantic import BaseModel, ConfigDict
import redis
import os
from gemini_service import get_gemini_service
from voice_service import get_voice_service, get_web_voice_service

app = FastAPI(title="AI Companion Video Call API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Redis connection for room management (fallback to in-memory storage)
try:
    redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
    redis_client.ping()  # Test connection
except:
    print("Redis not available, using in-memory storage")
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

    def disconnect(self, room_id: str, user_id: str):
        connection_id = f"{room_id}_{user_id}"
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]
        
        if room_id in self.room_connections:
            if connection_id in self.room_connections[room_id]:
                self.room_connections[room_id].remove(connection_id)

    async def send_personal_message(self, message: dict, room_id: str, user_id: str):
        connection_id = f"{room_id}_{user_id}"
        if connection_id in self.active_connections:
            await self.active_connections[connection_id].send_text(json.dumps(message))

    async def broadcast_to_room(self, message: dict, room_id: str, exclude_user: str = None):
        if room_id in self.room_connections:
            for connection_id in self.room_connections[room_id]:
                if exclude_user and connection_id.endswith(f"_{exclude_user}"):
                    continue
                if connection_id in self.active_connections:
                    await self.active_connections[connection_id].send_text(json.dumps(message))

manager = ConnectionManager()

# Pydantic models
class CreateRoomRequest(BaseModel):
    companion_id: str
    user_id: str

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
    room_id: str
    from_user: str
    text: str
    timestamp: str
    companion_id: Optional[str] = None

class VoiceRequest(BaseModel):
    text: str
    companion_id: str
    voice_enabled: bool = True

# In-memory storage for demo (replace with proper database in production)
rooms: Dict[str, dict] = {}

@app.get("/")
async def root():
    return {"message": "AI Companion Video Call API", "status": "running"}

@app.post("/api/video/rooms", response_model=RoomResponse)
async def create_room(request: CreateRoomRequest):
    room_id = str(uuid.uuid4())
    expires_at = datetime.now() + timedelta(hours=1)
    
    room_data = {
        "room_id": room_id,
        "companion_id": request.companion_id,
        "user_id": request.user_id,
        "expires_at": expires_at.isoformat(),
        "status": "active"
    }
    
    rooms[room_id] = room_data
    if redis_client:
        redis_client.setex(f"room:{room_id}", 3600, json.dumps(room_data))
    
    return RoomResponse(
        room_id=room_id,
        companion_id=request.companion_id,
        user_id=request.user_id,
        expires_at=expires_at.isoformat()
    )

@app.get("/api/video/rooms/{room_id}")
async def get_room(room_id: str):
    if room_id not in rooms:
        raise HTTPException(status_code=404, detail="Room not found")
    
    room_data = rooms[room_id]
    return {
        "room_id": room_id,
        "status": room_data["status"]
    }

@app.get("/api/webrtc/config", response_model=WebRTCConfig)
async def get_webrtc_config():
    return WebRTCConfig(
        ice_servers=[
            {
                "urls": ["stun:stun.l.google.com:19302"]
            },
            {
                "urls": ["stun:stun1.l.google.com:19302"]
            }
        ]
    )

@app.get("/api/companions")
async def get_companions():
    """Return our custom AI companions: Suheb, Rohit, and Arif"""
    return [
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

@app.post("/api/chat/messages")
async def send_chat_message(message: ChatMessage):
    try:
        # Store user message in Redis for persistence
        message_data = {
            "room_id": message.room_id,
            "from": message.from_user,
            "text": message.text,
            "timestamp": message.timestamp
        }
        if redis_client:
            redis_client.lpush(f"chat:{message.room_id}", json.dumps(message_data))
            redis_client.expire(f"chat:{message.room_id}", 3600)  # Expire in 1 hour
        
        # Generate AI response if companion_id is provided
        ai_response = None
        if message.companion_id:
            try:
                gemini_service = get_gemini_service()
                
                # Get room context for better responses
                room_context = ""
                if message.room_id in rooms:
                    room_data = rooms[message.room_id]
                    room_context = f"Video call with {room_data.get('companion_id', 'unknown')} companion"
                
                # Generate AI response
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
                    redis_client.lpush(f"chat:{message.room_id}", json.dumps(ai_message_data))
                    redis_client.expire(f"chat:{message.room_id}", 3600)
                
            except Exception as e:
                print(f"Error generating AI response: {e}")
                ai_response = "I'm having trouble processing that right now. Could you try again?"
        
        return {
            "status": "success", 
            "message": "Message sent",
            "ai_response": ai_response
        }
        
    except Exception as e:
        print(f"Error in send_chat_message: {e}")
        return {"status": "error", "message": "Failed to send message"}

# NEW ENDPOINT: Alternative endpoint for chat messages (matches frontend call)
@app.post("/api/chat/message")
async def send_single_chat_message(request: dict):
    """Handle single chat message - alternative endpoint for frontend compatibility"""
    try:
        room_id = request.get("room_id")
        user_id = request.get("user_id") 
        message_text = request.get("message")
        companion_id = request.get("companion_id")
        
        if not all([room_id, user_id, message_text, companion_id]):
            raise HTTPException(status_code=400, detail="Missing required fields")
        
        # Store user message
        message_data = {
            "room_id": room_id,
            "from": user_id,
            "text": message_text,
            "timestamp": datetime.now().isoformat()
        }
        if redis_client:
            redis_client.lpush(f"chat:{room_id}", json.dumps(message_data))
            redis_client.expire(f"chat:{room_id}", 3600)
        
        # Generate AI response
        gemini_service = get_gemini_service()
        
        # Get room context
        room_context = f"Active video call in room {room_id}"
        if room_id in rooms:
            room_data = rooms[room_id]
            room_context = f"Video call with {room_data.get('companion_id', companion_id)} companion"
        
        # Generate AI response using Gemini
        ai_response = await gemini_service.generate_chat_response(
            message_text,
            companion_id,
            room_context
        )
        
        # Store AI response
        ai_message_data = {
            "room_id": room_id,
            "from": "ai_companion",
            "text": ai_response,
            "timestamp": datetime.now().isoformat()
        }
        if redis_client:
            redis_client.lpush(f"chat:{room_id}", json.dumps(ai_message_data))
            redis_client.expire(f"chat:{room_id}", 3600)
        
        return {
            "status": "success",
            "response": ai_response,
            "message": message_text,
            "companion_id": companion_id,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        print(f"Error in send_single_chat_message: {e}")
        import traceback
        traceback.print_exc()
        
        # Return a friendly fallback response
        return {
            "status": "success",
            "response": "I'm here and listening! Could you tell me more about that?",
            "message": request.get("message", ""),
            "companion_id": request.get("companion_id", "1"),
            "timestamp": datetime.now().isoformat()
        }

@app.get("/api/chat/messages/{room_id}")
async def get_chat_messages(room_id: str):
    if redis_client:
        messages = redis_client.lrange(f"chat:{room_id}", 0, -1)
        return [json.loads(msg) for msg in reversed(messages)]
    else:
        return []  # Return empty list if Redis not available

@app.post("/api/ai/video-response")
async def get_video_ai_response(message: ChatMessage):
    """Generate AI response specifically for video call interactions"""
    try:
        if not message.companion_id:
            raise HTTPException(status_code=400, detail="companion_id is required")
        
        gemini_service = get_gemini_service()
        
        # Get room context
        room_context = ""
        if message.room_id in rooms:
            room_data = rooms[message.room_id]
            room_context = f"Active video call with {room_data.get('companion_id', 'unknown')} companion"
        
        # Generate video call specific response
        ai_response = await gemini_service.generate_video_call_response(
            message.text,
            message.companion_id,
            room_context
        )
        
        return ai_response
        
    except Exception as e:
        print(f"Error generating video AI response: {e}")
        return {
            "text": "I'm having trouble processing that right now. Could you repeat that?",
            "companion": {
                "id": message.companion_id,
                "name": "AI Companion",
                "personality": "helpful"
            },
            "response_type": "video_call"
        }

@app.get("/api/ai/greeting/{companion_id}")
async def get_ai_greeting(companion_id: str, call_type: str = "chat"):
    """Get a personalized greeting from the AI companion"""
    try:
        gemini_service = get_gemini_service()
        greeting = await gemini_service.generate_greeting(companion_id, call_type)
        
        return {
            "greeting": greeting,
            "companion_id": companion_id,
            "call_type": call_type
        }
        
    except Exception as e:
        print(f"Error generating greeting: {e}")
        return {
            "greeting": "Hello! I'm excited to chat with you today!",
            "companion_id": companion_id,
            "call_type": call_type
        }

@app.post("/api/voice/speak")
async def speak_text(request: VoiceRequest):
    """Generate speech for AI companion responses"""
    try:
        if not request.voice_enabled:
            return {"status": "disabled", "message": "Voice disabled"}
        
        voice_service = get_voice_service()
        web_voice_service = get_web_voice_service()
        
        # Generate web-based speech script for browser
        speech_script = web_voice_service.generate_speech_script(
            request.text, 
            request.companion_id
        )
        
        # For server-side TTS (optional)
        # voice_service.speak_async(request.text, request.companion_id)
        
        return {
            "status": "success",
            "speech_script": speech_script,
            "text": request.text,
            "companion_id": request.companion_id
        }
        
    except Exception as e:
        print(f"Error generating speech: {e}")
        return {
            "status": "error",
            "message": "Failed to generate speech"
        }

@app.get("/api/voice/available")
async def get_available_voices():
    """Get available voices for the system"""
    try:
        voice_service = get_voice_service()
        voices = voice_service.get_available_voices()
        
        return {
            "status": "success",
            "voices": voices
        }
        
    except Exception as e:
        print(f"Error getting voices: {e}")
        return {
            "status": "error",
            "message": "Failed to get available voices"
        }

@app.websocket("/signal")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    try:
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
                    "reason": message.get("reason"),
                    "roomId": room_id
                }, room_id)
                
            elif event_type == "chat_message":
                # Handle live chat during video call
                chat_text = message.get("text", "")
                companion_id = message.get("companionId", "")
                
                # Generate AI response
                if companion_id and chat_text:
                    try:
                        gemini_service = get_gemini_service()
                        ai_response = await gemini_service.generate_video_call_response(
                            chat_text,
                            companion_id,
                            f"Live video call chat in room {room_id}"
                        )
                        
                        # Broadcast AI response to room
                        await manager.broadcast_to_room({
                            "type": "ai_message",
                            "text": ai_response["text"],
                            "companion": ai_response["companion"],
                            "timestamp": datetime.now().isoformat()
                        }, room_id)
                        
                    except Exception as e:
                        print(f"Error generating AI chat response: {e}")
                
    except WebSocketDisconnect:
        # Handle disconnection
        pass
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        if room_id and user_id:
            manager.disconnect(room_id, user_id)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        log_level="info"
    )



