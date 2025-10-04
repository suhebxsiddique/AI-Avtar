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
from pydantic import BaseModel
import redis
import os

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
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("https://persona-fetcher-api.up.railway.app/personas")
            if response.status_code == 200:
                companions_data = response.json()
                # Transform the data to match our expected format
                companions = []
                for companion in companions_data:
                    companions.append({
                        "id": companion.get("id", ""),
                        "name": companion.get("name", ""),
                        "avatar_url": companion.get("avatar_url", ""),
                        "voice_id": companion.get("voice_id", ""),
                        "description": companion.get("description", "")
                    })
                return companions
            else:
                # Fallback data for demo
                return [
                    {
                        "id": "1",
                        "name": "Alex",
                        "avatar_url": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&crop=face",
                        "voice_id": "pNInz6obpgDQGcFmaJgB",
                        "description": "Friendly AI companion"
                    },
                    {
                        "id": "2", 
                        "name": "Sarah",
                        "avatar_url": "https://images.unsplash.com/photo-1494790108755-2616b612b786?w=150&h=150&fit=crop&crop=face",
                        "voice_id": "EXAVITQu4vr4xnSDxMaL",
                        "description": "Professional AI assistant"
                    }
                ]
    except Exception as e:
        # Fallback data for demo
        return [
            {
                "id": "1",
                "name": "Alex",
                "avatar_url": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&crop=face",
                "voice_id": "pNInz6obpgDQGcFmaJgB",
                "description": "Friendly AI companion"
            },
            {
                "id": "2", 
                "name": "Sarah",
                "avatar_url": "https://images.unsplash.com/photo-1494790108755-2616b612b786?w=150&h=150&fit=crop&crop=face",
                "voice_id": "EXAVITQu4vr4xnSDxMaL",
                "description": "Professional AI assistant"
            }
        ]

@app.post("/api/chat/messages")
async def send_chat_message(message: ChatMessage):
    # Store message in Redis for persistence
    message_data = {
        "room_id": message.room_id,
        "from": message.from_user,
        "text": message.text,
        "timestamp": message.timestamp
    }
    if redis_client:
        redis_client.lpush(f"chat:{message.room_id}", json.dumps(message_data))
        redis_client.expire(f"chat:{message.room_id}", 3600)  # Expire in 1 hour
    
    return {"status": "success", "message": "Message sent"}

@app.get("/api/chat/messages/{room_id}")
async def get_chat_messages(room_id: str):
    if redis_client:
        messages = redis_client.lrange(f"chat:{room_id}", 0, -1)
        return [json.loads(msg) for msg in reversed(messages)]
    else:
        return []  # Return empty list if Redis not available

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
                
    except WebSocketDisconnect:
        # Handle disconnection
        pass

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

