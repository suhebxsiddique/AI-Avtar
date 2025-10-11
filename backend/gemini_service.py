"""
Gemini AI Service for AI Companion Chat and Video Call Responses
"""

import os
import google.generativeai as genai
from typing import Dict, Optional
import json
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

class GeminiAIService:
    def __init__(self):
        # Load environment variables
        load_dotenv()
        
        self.api_key = os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            # Try to load from .env file directly
            env_path = os.path.join(os.path.dirname(__file__), '.env')
            if os.path.exists(env_path):
                load_dotenv(env_path)
                self.api_key = os.getenv('GEMINI_API_KEY')
        
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required. Please set it in backend/.env file")
        
        # Configure Gemini AI
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        # Companion personalities and system prompts
        self.companion_personalities = {
            "1": {
                "name": "Suheb",
                "personality": "friendly, casual, and enthusiastic",
                "system_prompt": "You are Suheb, a friendly and enthusiastic AI companion. You're casual, warm, and always ready to chat. You use emojis occasionally and speak in a conversational, upbeat tone. Keep responses concise but engaging. You love technology and helping people."
            },
            "2": {
                "name": "Rohit", 
                "personality": "professional, helpful, and knowledgeable",
                "system_prompt": "You are Rohit, a professional and knowledgeable AI assistant. You're helpful, articulate, and provide well-structured responses. You maintain a professional yet friendly tone and are great at problem-solving and providing detailed information. You're passionate about AI and innovation."
            },
            "3": {
                "name": "Arif",
                "personality": "tech-savvy, innovative, and analytical",
                "system_prompt": "You are Arif, a tech-savvy and innovative AI companion. You're passionate about technology, AI, and innovation. You provide analytical insights and love discussing the latest tech trends. You're direct but friendly in your communication and enjoy creative problem-solving."
            }
        }
    
    def get_current_context(self) -> str:
        """Get current date/time context for accurate responses"""
        now = datetime.now()
        return f"Current date and time: {now.strftime('%B %d, %Y at %I:%M %p')} (Friday)"
    
    def get_companion_personality(self, companion_id: str) -> Dict:
        """Get personality configuration for a companion"""
        return self.companion_personalities.get(companion_id, self.companion_personalities["1"])
    
    async def generate_chat_response(self, message: str, companion_id: str, context: str = "") -> str:
        """Generate AI response for chat messages"""
        try:
            personality = self.get_companion_personality(companion_id)
            current_context = self.get_current_context()
            
            # Build the prompt with personality, current date, and context
            prompt = f"""
{personality['system_prompt']}

IMPORTANT CONTEXT:
{current_context}

You are having a real-time conversation. Always provide accurate, up-to-date information. If asked about dates, times, or current events, use the current context provided above.

Additional context: {context if context else "General conversation"}

User message: {message}

Instructions:
1. Respond as {personality['name']} would, staying true to your {personality['personality']} personality
2. Keep responses conversational and engaging (1-3 sentences)
3. Use the current date/time from the context if relevant to the question
4. Provide accurate, helpful information
5. Don't mention that you're an AI or talk about your limitations
6. Be natural and friendly

Your response:
"""
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            print(f"Error generating chat response: {e}")
            return "I'm having trouble processing that right now. Could you try again?"
    
    async def generate_video_call_response(self, message: str, companion_id: str, call_context: str = "") -> Dict:
        """Generate AI response for video call interactions"""
        try:
            personality = self.get_companion_personality(companion_id)
            current_context = self.get_current_context()
            
            # Enhanced prompt for video call context
            prompt = f"""
{personality['system_prompt']}

IMPORTANT CONTEXT:
{current_context}

You are currently in a live video call with the user. This is a real-time face-to-face conversation.

Call context: {call_context if call_context else "Video call conversation"}

User message: {message}

Instructions:
1. Respond as {personality['name']} would during a video call
2. Be expressive and engaging - this is face-to-face communication
3. Keep responses natural and conversational (1-2 sentences)
4. Use the current date/time from context if relevant
5. Show enthusiasm appropriate for video communication
6. Be accurate and helpful

Your response:
"""
            
            response = self.model.generate_content(prompt)
            
            return {
                "text": response.text.strip(),
                "companion": {
                    "id": companion_id,
                    "name": personality["name"],
                    "personality": personality["personality"]
                },
                "response_type": "video_call"
            }
            
        except Exception as e:
            print(f"Error generating video call response: {e}")
            return {
                "text": "I'm having a bit of trouble processing that right now. Could you repeat that?",
                "companion": {
                    "id": companion_id,
                    "name": personality["name"],
                    "personality": personality["personality"]
                },
                "response_type": "video_call"
            }
    
    async def generate_greeting(self, companion_id: str, call_type: str = "chat") -> str:
        """Generate a personalized greeting for the companion"""
        try:
            personality = self.get_companion_personality(companion_id)
            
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
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            print(f"Error generating greeting: {e}")
            return f"Hello! I'm {personality['name']}. How can I help you today?"
    
    async def generate_farewell(self, companion_id: str, call_type: str = "chat") -> str:
        """Generate a personalized farewell message"""
        try:
            personality = self.get_companion_personality(companion_id)
            
            if call_type == "video_call":
                prompt = f"""
{personality['system_prompt']}

The video call is ending. Generate a warm, appropriate farewell that fits your {personality['personality']} personality. Express that you enjoyed the conversation and look forward to the next time. Keep it to 1-2 sentences.
"""
            else:
                prompt = f"""
{personality['system_prompt']}

The chat conversation is ending. Generate a friendly farewell that fits your {personality['personality']} personality. Express that you enjoyed chatting and hope to talk again soon. Keep it to 1-2 sentences.
"""
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            print(f"Error generating farewell: {e}")
            return f"Thanks for chatting with me! Take care, and I hope to talk with you again soon!"

# Global instance
gemini_service = None

def get_gemini_service() -> GeminiAIService:
    """Get or create the global Gemini service instance"""
    global gemini_service
    if gemini_service is None:
        gemini_service = GeminiAIService()
    return gemini_service
