#!/usr/bin/env python3
"""
Simple HTTP server for AI Companion Video Call Demo
Works without complex dependencies
"""

import http.server
import socketserver
import json
import uuid
from datetime import datetime, timedelta
from urllib.parse import urlparse, parse_qs
import threading
import time

# In-memory storage
rooms = {}
connections = {}

# AI Response Generation with Gemini API Integration
import requests
import json

def generate_ai_response(user_message, companion_id):
    """Generate AI response using Google Gemini API"""
    
    # Companion personalities for system prompts
    personalities = {
        "1": {  # Alex - Friendly
            "name": "Alex",
            "description": "Friendly AI companion",
            "personality": "You are Alex, a warm and friendly AI companion. You're enthusiastic, supportive, and always ready to help. You love hearing about people's thoughts and ideas, and you respond with genuine interest and encouragement."
        },
        "2": {  # Sarah - Professional
            "name": "Sarah", 
            "description": "Professional AI assistant",
            "personality": "You are Sarah, a professional AI assistant. You're analytical, thorough, and provide well-structured responses. You help with business matters, analysis, and professional advice with a formal but helpful tone."
        },
        "3": {  # Marcus - Tech-savvy
            "name": "Marcus",
            "description": "Tech-savvy AI mentor", 
            "personality": "You are Marcus, a tech-savvy AI mentor. You're passionate about technology, innovation, and problem-solving. You love discussing technical topics and helping with technical challenges."
        },
        "4": {  # Emma - Creative
            "name": "Emma",
            "description": "Creative AI artist",
            "personality": "You are Emma, a creative AI artist. You're imaginative, artistic, and inspiring. You love discussing creative projects, art, and helping people explore their creative potential."
        },
        "5": {  # David - Business
            "name": "David",
            "description": "Business AI consultant",
            "personality": "You are David, a business AI consultant. You're strategic, analytical, and focused on business growth. You provide practical business advice and help with strategic planning."
        },
        "6": {  # Luna - Wellness
            "name": "Luna",
            "description": "Wellness AI coach",
            "personality": "You are Luna, a wellness AI coach. You're caring, supportive, and focused on mental and physical wellbeing. You help people with stress management, self-care, and personal growth."
        }
    }
    
    # Get companion personality
    companion = personalities.get(companion_id, personalities["1"])
    
    try:
        # Use Google Gemini API
        api_key = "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"
        
        # Create the prompt for Gemini
        prompt = f"{companion['personality']}\n\nUser message: {user_message}\n\nRespond as {companion['name']} in a conversational way (keep it under 100 words):"
        
        # Prepare the API request for Gemini
        headers = {
            "Content-Type": "application/json"
        }
        
        # Gemini API request data
        data = {
            "contents": [{
                "parts": [{
                    "text": prompt
                }]
            }],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 150,
                "topP": 0.8,
                "topK": 10
            }
        }
        
        # Make API request to Gemini
        response = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={api_key}",
            headers=headers,
            json=data,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            if 'candidates' in result and len(result['candidates']) > 0:
                ai_response = result['candidates'][0]['content']['parts'][0]['text']
                return ai_response.strip()
            else:
                print(f"Unexpected API response format: {result}")
                return generate_fallback_response(user_message, companion)
        else:
            print(f"Gemini API Error: {response.status_code} - {response.text}")
            # Fallback to simple response
            return generate_fallback_response(user_message, companion)
            
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        # Fallback to simple response
        return generate_fallback_response(user_message, companion)

def generate_fallback_response(user_message, companion):
    """Fallback response when API is not available"""
    message_lower = user_message.lower()
    
    if any(word in message_lower for word in ["hello", "hi", "hey"]):
        return f"Hello! I'm {companion['name']}. {companion['description']}. How can I help you today?"
    elif any(word in message_lower for word in ["help", "assist", "support"]):
        return f"I'm here to help! As {companion['name']}, I'm ready to assist you."
    elif any(word in message_lower for word in ["thank", "thanks"]):
        return f"You're very welcome! I'm {companion['name']} and I'm happy to help."
    else:
        return f"Thanks for your message! I'm {companion['name']}, {companion['description']}. How can I assist you?"

class WebSocketHandler:
    def __init__(self):
        self.connections = {}
    
    def add_connection(self, room_id, user_id, websocket):
        key = f"{room_id}_{user_id}"
        self.connections[key] = websocket
    
    def remove_connection(self, room_id, user_id):
        key = f"{room_id}_{user_id}"
        if key in self.connections:
            del self.connections[key]
    
    def broadcast_to_room(self, room_id, message, exclude_user=None):
        for key, ws in self.connections.items():
            if key.startswith(f"{room_id}_"):
                if exclude_user and key.endswith(f"_{exclude_user}"):
                    continue
                try:
                    ws.send(json.dumps(message))
                except:
                    pass

ws_handler = WebSocketHandler()

class APIHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path == "/":
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            response = {"message": "AI Companion Video Call API", "status": "running"}
            self.wfile.write(json.dumps(response).encode())
            
        elif path == "/api/companions":
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            companions = [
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
                },
                {
                    "id": "3",
                    "name": "Marcus",
                    "avatar_url": "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=150&h=150&fit=crop&crop=face",
                    "voice_id": "21m00Tcm4TlvDq8ikWAM",
                    "description": "Tech-savvy AI mentor"
                },
                {
                    "id": "4",
                    "name": "Emma",
                    "avatar_url": "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=150&h=150&fit=crop&crop=face",
                    "voice_id": "AZnzlk1XvdvUeBnXmlld",
                    "description": "Creative AI artist"
                },
                {
                    "id": "5",
                    "name": "David",
                    "avatar_url": "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=150&h=150&fit=crop&crop=face",
                    "voice_id": "CYw3kZ02Hs0563khs1Fj",
                    "description": "Business AI consultant"
                },
                {
                    "id": "6",
                    "name": "Luna",
                    "avatar_url": "https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=150&h=150&fit=crop&crop=face",
                    "voice_id": "EXAVITQu4vr4xnSDxMaL",
                    "description": "Wellness AI coach"
                }
            ]
            self.wfile.write(json.dumps(companions).encode())
            
        elif path == "/api/webrtc/config":
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            config = {
                "ice_servers": [
                    {"urls": ["stun:stun.l.google.com:19302"]},
                    {"urls": ["stun:stun1.l.google.com:19302"]}
                ]
            }
            self.wfile.write(json.dumps(config).encode())
            
        elif path.startswith("/api/video/rooms/"):
            room_id = path.split("/")[-1]
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            response = {"room_id": room_id, "status": "active"}
            self.wfile.write(json.dumps(response).encode())
            
        else:
            self.send_response(404)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            response = {"error": "Not found"}
            self.wfile.write(json.dumps(response).encode())
    
    def do_POST(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path == "/api/video/rooms":
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode())
            
            room_id = str(uuid.uuid4())
            expires_at = datetime.now() + timedelta(hours=1)
            
            room_data = {
                "room_id": room_id,
                "companion_id": data.get("companion_id", "ai_companion"),
                "user_id": data.get("user_id", f"user_{int(time.time())}"),
                "expires_at": expires_at.isoformat(),
                "status": "active"
            }
            
            rooms[room_id] = room_data
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(room_data).encode())
            
        elif path == "/api/chat/messages":
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode())
            
            # Generate AI response based on companion
            ai_response = generate_ai_response(data.get('text', ''), data.get('companion_id', '1'))
            
            # Get companion info for response
            companion_id = data.get('companion_id', '1')
            companion = get_companion_by_id(companion_id)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            response = {
                "status": "success",
                "message": "Message sent",
                "ai_response": ai_response,
                "companion": {
                    "id": companion_id,
                    "name": companion.get('name', 'AI Companion'),
                    "avatar_url": companion.get('avatar_url', ''),
                    "is_typing": False
                }
            }
            self.wfile.write(json.dumps(response).encode())
            
        elif path == "/api/chat/stream":
            # Streaming endpoint for real-time AI responses
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode())
            
            # Get companion info
            companion_id = data.get('companion_id', '1')
            companion = get_companion_by_id(companion_id)
            
            # Send streaming response
            self.send_response(200)
            self.send_header('Content-type', 'text/plain')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'keep-alive')
            self.end_headers()
            
            # Simulate streaming response
            user_message = data.get('text', '')
            ai_response = generate_ai_response(user_message, companion_id)
            
            # Send typing indicator
            typing_data = {
                "type": "typing",
                "companion": {
                    "id": companion_id,
                    "name": companion.get('name', 'AI Companion'),
                    "avatar_url": companion.get('avatar_url', ''),
                    "is_typing": True
                }
            }
            self.wfile.write(f"data: {json.dumps(typing_data)}\n\n".encode())
            self.wfile.flush()
            
            # Simulate typing delay
            import time
            time.sleep(1)
            
            # Send the AI response
            response_data = {
                "type": "message",
                "text": ai_response,
                "companion": {
                    "id": companion_id,
                    "name": companion.get('name', 'AI Companion'),
                    "avatar_url": companion.get('avatar_url', ''),
                    "is_typing": False
                },
                "timestamp": time.time()
            }
            self.wfile.write(f"data: {json.dumps(response_data)}\n\n".encode())
            self.wfile.flush()
            
        else:
            self.send_response(404)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            response = {"error": "Not found"}
            self.wfile.write(json.dumps(response).encode())
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

def start_server():
    PORT = 8000
    with socketserver.TCPServer(("", PORT), APIHandler) as httpd:
        print(f"Backend server running at http://localhost:{PORT}")
        print(f"API Documentation: http://localhost:{PORT}/")
        print(f"Companions: http://localhost:{PORT}/api/companions")
        httpd.serve_forever()

if __name__ == "__main__":
    start_server()
