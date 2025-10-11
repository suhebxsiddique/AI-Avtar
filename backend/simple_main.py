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

app = FastAPI(title="AI Companion Video Call API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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

# In-memory storage for demo
rooms: Dict[str, dict] = {}

@app.get("/")
async def root():
    return {"message": "AI Companion Video Call API", "status": "running"}

@app.post("/api/video/rooms")
async def create_room(request: dict):
    room_id = str(uuid.uuid4())
    expires_at = datetime.now() + timedelta(hours=1)
    
    room_data = {
        "room_id": room_id,
        "companion_id": request.get("companion_id", "ai_companion"),
        "user_id": request.get("user_id", f"user_{Date.now()}"),
        "expires_at": expires_at.isoformat(),
        "status": "active"
    }
    
    rooms[room_id] = room_data
    
    return {
        "room_id": room_id,
        "companion_id": request.get("companion_id", "ai_companion"),
        "user_id": request.get("user_id", f"user_{Date.now()}"),
        "expires_at": expires_at.isoformat()
    }

@app.get("/api/video/rooms/{room_id}")
async def get_room(room_id: str):
    if room_id not in rooms:
        raise HTTPException(status_code=404, detail="Room not found")
    
    room_data = rooms[room_id]
    return {
        "room_id": room_id,
        "status": room_data["status"]
    }

@app.get("/api/webrtc/config")
async def get_webrtc_config():
    return {
        "ice_servers": [
            {
                "urls": ["stun:stun.l.google.com:19302"]
            },
            {
                "urls": ["stun:stun1.l.google.com:19302"]
            }
        ]
    }

@app.get("/api/companions")
async def get_companions():
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("https://persona-fetcher-api.up.railway.app/personas")
            if response.status_code == 200:
                companions_data = response.json()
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
        print(f"Error fetching companions: {e}")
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
async def send_chat_message(message: dict):
    return {"status": "success", "message": "Message sent"}

@app.get("/api/chat/messages/{room_id}")
async def get_chat_messages(room_id: str):
    return []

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


