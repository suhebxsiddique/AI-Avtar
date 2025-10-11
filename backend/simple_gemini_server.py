"""
Simplified Gemini AI Server for testing
"""

import os
import asyncio
import json
from datetime import datetime
from typing import Dict, List, Optional
import httpx
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    print("Warning: google-generativeai not available")

# Configure Gemini AI
if GEMINI_AVAILABLE:
    api_key = os.getenv('GEMINI_API_KEY')
    if api_key:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-pro')
    else:
        print("Warning: GEMINI_API_KEY not found in environment")

# Companion personalities
COMPANION_PERSONALITIES = {
    "1": {
        "name": "Alex",
        "personality": "friendly, casual, and enthusiastic",
        "system_prompt": "You are Alex, a friendly and enthusiastic AI companion. You're casual, warm, and always ready to chat. You use emojis occasionally and speak in a conversational, upbeat tone. Keep responses concise but engaging."
    },
    "2": {
        "name": "Sarah", 
        "personality": "professional, helpful, and knowledgeable",
        "system_prompt": "You are Sarah, a professional and knowledgeable AI assistant. You're helpful, articulate, and provide well-structured responses. You maintain a professional yet friendly tone and are great at problem-solving and providing detailed information."
    },
    "3": {
        "name": "Marcus",
        "personality": "tech-savvy, innovative, and analytical",
        "system_prompt": "You are Marcus, a tech-savvy and innovative AI companion. You're passionate about technology, AI, and innovation. You provide analytical insights and love discussing the latest tech trends. You're direct but friendly in your communication."
    }
}

async def generate_ai_response(message: str, companion_id: str) -> str:
    """Generate AI response using Gemini"""
    if not GEMINI_AVAILABLE or not api_key:
        return f"Hello! I'm {COMPANION_PERSONALITIES.get(companion_id, {}).get('name', 'AI')}. How can I help you today?"
    
    try:
        personality = COMPANION_PERSONALITIES.get(companion_id, COMPANION_PERSONALITIES["1"])
        
        prompt = f"""
{personality['system_prompt']}

User message: {message}

Respond as {personality['name']} would, staying true to your {personality['personality']} personality. Keep your response conversational and engaging, but concise (1-3 sentences). Don't mention that you're an AI.
"""
        
        response = model.generate_content(prompt)
        return response.text.strip()
        
    except Exception as e:
        print(f"Error generating AI response: {e}")
        return "I'm having trouble processing that right now. Could you try again?"

async def get_companion_greeting(companion_id: str, call_type: str = "chat") -> str:
    """Generate a personalized greeting"""
    if not GEMINI_AVAILABLE or not api_key:
        personality = COMPANION_PERSONALITIES.get(companion_id, COMPANION_PERSONALITIES["1"])
        return f"Hello! I'm {personality['name']}. How can I help you today?"
    
    try:
        personality = COMPANION_PERSONALITIES.get(companion_id, COMPANION_PERSONALITIES["1"])
        
        if call_type == "video_call":
            prompt = f"""
{personality['system_prompt']}

You are starting a video call with a user. Generate a warm, engaging greeting that fits your {personality['personality']} personality. Make it feel like you're excited to see them and start the conversation. Keep it to 1-2 sentences and be enthusiastic about the video call.
"""
        else:
            prompt = f"""
{personality['system_prompt']}

You are starting a chat conversation with a user. Generate a friendly greeting that fits your {personality['personality']} personality. Make them feel welcome and excited to chat. Keep it to 1-2 sentences.
"""
        
        response = model.generate_content(prompt)
        return response.text.strip()
        
    except Exception as e:
        print(f"Error generating greeting: {e}")
        personality = COMPANION_PERSONALITIES.get(companion_id, COMPANION_PERSONALITIES["1"])
        return f"Hello! I'm {personality['name']}. How can I help you today?"

# Simple HTTP server using asyncio
class SimpleServer:
    def __init__(self):
        self.routes = {}
        self.setup_routes()
    
    def setup_routes(self):
        self.routes = {
            'GET /': self.handle_root,
            'GET /api/companions': self.handle_companions,
            'POST /api/chat/messages': self.handle_chat_message,
            'GET /api/ai/greeting/{companion_id}': self.handle_greeting,
        }
    
    async def handle_root(self, request):
        return {
            "status": "success",
            "message": "AI Companion Video Call API",
            "gemini_available": GEMINI_AVAILABLE and bool(api_key)
        }
    
    async def handle_companions(self, request):
        companions = []
        for comp_id, comp_data in COMPANION_PERSONALITIES.items():
            companions.append({
                "id": comp_id,
                "name": comp_data["name"],
                "avatar_url": f"https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&crop=face&id={comp_id}",
                "voice_id": f"voice_{comp_id}",
                "description": f"AI companion with {comp_data['personality']} personality"
            })
        return companions
    
    async def handle_chat_message(self, request):
        try:
            data = await request.json()
            message_text = data.get('text', '')
            companion_id = data.get('companion_id', '1')
            
            ai_response = await generate_ai_response(message_text, companion_id)
            
            return {
                "status": "success",
                "message": "Message sent",
                "ai_response": ai_response
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to process message: {str(e)}"
            }
    
    async def handle_greeting(self, request):
        try:
            companion_id = request.path.split('/')[-1]
            call_type = request.query_params.get('call_type', 'chat')
            
            greeting = await get_companion_greeting(companion_id, call_type)
            
            return {
                "greeting": greeting,
                "companion_id": companion_id,
                "call_type": call_type
            }
        except Exception as e:
            return {
                "greeting": "Hello! I'm excited to chat with you today!",
                "companion_id": companion_id,
                "call_type": call_type
            }
    
    async def handle_request(self, request):
        method = request.method
        path = request.path
        
        # Handle query parameters
        if '?' in path:
            path, query_string = path.split('?', 1)
            request.query_params = {k: v for k, v in [p.split('=') for p in query_string.split('&') if '=' in p]}
        else:
            request.query_params = {}
        
        route_key = f"{method} {path}"
        
        # Handle dynamic routes
        for route, handler in self.routes.items():
            if route.startswith(f"{method} ") and route.endswith('{companion_id}'):
                route_prefix = route.replace('{companion_id}', '')
                if path.startswith(route_prefix):
                    return await handler(request)
            elif route == route_key:
                return await handler(request)
        
        return {"error": "Route not found", "path": path}

# Simple HTTP server implementation
async def handle_http_request(reader, writer):
    try:
        # Read request
        request_data = await reader.read(4096)
        request_text = request_data.decode('utf-8')
        
        if not request_text:
            return
        
        lines = request_text.split('\r\n')
        request_line = lines[0]
        method, path, version = request_line.split(' ', 2)
        
        # Parse headers
        headers = {}
        body_start = 0
        for i, line in enumerate(lines[1:], 1):
            if line == '':
                body_start = i + 1
                break
            if ':' in line:
                key, value = line.split(':', 1)
                headers[key.strip().lower()] = value.strip()
        
        # Read body if present
        body = ''
        if method == 'POST' and 'content-length' in headers:
            content_length = int(headers['content-length'])
            if content_length > 0:
                body_data = await reader.read(content_length)
                body = body_data.decode('utf-8')
        
        # Create request object
        class Request:
            def __init__(self):
                self.method = method
                self.path = path
                self.headers = headers
                self.body = body
                self.query_params = {}
            
            async def json(self):
                return json.loads(self.body)
        
        request = Request()
        
        # Handle request
        server = SimpleServer()
        response_data = await server.handle_request(request)
        
        # Send response
        response_json = json.dumps(response_data, indent=2)
        response_text = f"""HTTP/1.1 200 OK\r
Content-Type: application/json\r
Content-Length: {len(response_json)}\r
Access-Control-Allow-Origin: *\r
Access-Control-Allow-Methods: GET, POST, OPTIONS\r
Access-Control-Allow-Headers: Content-Type\r
\r
{response_json}"""
        
        writer.write(response_text.encode('utf-8'))
        await writer.drain()
        
    except Exception as e:
        print(f"Error handling request: {e}")
        error_response = f"""HTTP/1.1 500 Internal Server Error\r
Content-Type: application/json\r
Content-Length: 50\r
\r
{{"error": "Internal server error"}}"""
        writer.write(error_response.encode('utf-8'))
        await writer.drain()
    finally:
        writer.close()

async def main():
    print("Starting AI Companion Server...")
    print(f"Gemini AI Available: {GEMINI_AVAILABLE and bool(api_key)}")
    
    server = await asyncio.start_server(handle_http_request, 'localhost', 8000)
    print("Server running on http://localhost:8000")
    
    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer stopped.")
