# 🤖 API Integration Guide

## 🎯 Enhanced Features Added

### ✅ **6 AI Companions with Unique Personalities**

1. **Alex** - Friendly AI companion
2. **Sarah** - Professional AI assistant  
3. **Marcus** - Tech-savvy AI mentor
4. **Emma** - Creative AI artist
5. **David** - Business AI consultant
6. **Luna** - Wellness AI coach

### ✅ **AI Response System**

Each companion has unique personality-based responses that adapt to user messages.

## 🔌 API Integration Options

### **Option 1: Current Simple AI Responses**

The current system uses keyword-based responses with companion personalities:

```python
# Backend AI Response Generation
def generate_ai_response(user_message, companion_id):
    # Companion personalities with unique response styles
    personalities = {
        "1": {"name": "Alex", "responses": [...]},  # Friendly
        "2": {"name": "Sarah", "responses": [...]}, # Professional
        # ... more companions
    }
```

### **Option 2: OpenAI GPT Integration**

To integrate with OpenAI GPT API:

```python
import openai

def generate_ai_response_gpt(user_message, companion_id):
    # Get companion personality
    companion = personalities.get(companion_id, personalities["1"])
    
    # Create system prompt based on companion
    system_prompt = f"""
    You are {companion['name']}, a {companion['description']}.
    Respond in character with their personality.
    Keep responses conversational and helpful.
    """
    
    # Call OpenAI API
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        max_tokens=150,
        temperature=0.7
    )
    
    return response.choices[0].message.content
```

### **Option 3: Google Gemini Integration**

To integrate with Google Gemini:

```python
import google.generativeai as genai

def generate_ai_response_gemini(user_message, companion_id):
    # Configure Gemini
    genai.configure(api_key="YOUR_API_KEY")
    model = genai.GenerativeModel('gemini-pro')
    
    # Get companion personality
    companion = personalities.get(companion_id, personalities["1"])
    
    prompt = f"""
    You are {companion['name']}, a {companion['description']}.
    Respond to: "{user_message}"
    Keep it conversational and in character.
    """
    
    response = model.generate_content(prompt)
    return response.text
```

### **Option 4: ElevenLabs Voice Integration**

To add voice responses:

```python
import requests

def generate_voice_response(text, voice_id):
    url = "https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": "YOUR_ELEVENLABS_API_KEY"
    }
    
    data = {
        "text": text,
        "model_id": "eleven_monolingual_v1",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.5
        }
    }
    
    response = requests.post(url, json=data, headers=headers)
    return response.content  # Audio data
```

## 🚀 Implementation Steps

### **Step 1: Add API Keys**

Create a `.env` file in the backend directory:

```env
OPENAI_API_KEY=your_openai_api_key
ELEVENLABS_API_KEY=your_elevenlabs_api_key
GEMINI_API_KEY=your_gemini_api_key
```

### **Step 2: Update Backend**

Modify `backend/demo_server.py`:

```python
import os
from dotenv import load_dotenv

load_dotenv()

def generate_ai_response(user_message, companion_id):
    # Choose your AI provider
    provider = os.getenv('AI_PROVIDER', 'simple')  # simple, openai, gemini
    
    if provider == 'openai':
        return generate_ai_response_gpt(user_message, companion_id)
    elif provider == 'gemini':
        return generate_ai_response_gemini(user_message, companion_id)
    else:
        return generate_simple_response(user_message, companion_id)
```

### **Step 3: Add Voice Responses**

Update the chat endpoint to include voice:

```python
elif path == "/api/chat/messages":
    # ... existing code ...
    
    # Generate text response
    ai_response = generate_ai_response(data.get('text', ''), data.get('companion_id', '1'))
    
    # Generate voice response (optional)
    voice_audio = None
    if data.get('include_voice', False):
        companion = get_companion_by_id(data.get('companion_id', '1'))
        voice_audio = generate_voice_response(ai_response, companion['voice_id'])
    
    response = {
        "status": "success",
        "message": "Message sent",
        "ai_response": ai_response,
        "voice_audio": voice_audio  # Base64 encoded audio
    }
```

### **Step 4: Frontend Voice Integration**

Update the frontend to play voice responses:

```typescript
const handleSendMessage = async () => {
  // ... existing code ...
  
  const data = await response.json()
  
  // Add AI response to chat
  if (data.ai_response) {
    const aiMessage = {
      from: 'companion',
      text: data.ai_response,
      timestamp: new Date().toISOString()
    }
    setChatMessages(prev => [...prev, aiMessage])
    
    // Play voice response if available
    if (data.voice_audio) {
      playVoiceResponse(data.voice_audio)
    }
  }
}

const playVoiceResponse = (audioData: string) => {
  const audio = new Audio(`data:audio/mpeg;base64,${audioData}`)
  audio.play()
}
```

## 🎯 Advanced Features

### **Real-time WebSocket Responses**

For real-time AI responses:

```python
# WebSocket handler for real-time AI
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    while True:
        data = await websocket.receive_text()
        message = json.loads(data)
        
        if message.get("type") == "chat_message":
            # Generate AI response
            ai_response = generate_ai_response(
                message.get("text"), 
                message.get("companion_id")
            )
            
            # Send back to client
            await websocket.send_text(json.dumps({
                "type": "ai_response",
                "text": ai_response,
                "companion_id": message.get("companion_id")
            }))
```

### **Context-Aware Responses**

Store conversation context:

```python
# Add to backend
conversation_context = {}

def generate_contextual_response(user_message, companion_id, room_id):
    # Get conversation history
    context = conversation_context.get(room_id, [])
    
    # Add current message
    context.append({"role": "user", "content": user_message})
    
    # Generate response with context
    ai_response = generate_ai_response_with_context(context, companion_id)
    
    # Add AI response to context
    context.append({"role": "assistant", "content": ai_response})
    
    # Store updated context
    conversation_context[room_id] = context[-10:]  # Keep last 10 messages
    
    return ai_response
```

## 🔧 Testing the Integration

### **Test Current System**

1. **Start the servers:**
   ```bash
   # Backend
   cd backend
   python demo_server.py
   
   # Frontend  
   cd frontend
   npm run dev
   ```

2. **Test AI responses:**
   - Open http://localhost:3000
   - Select any companion
   - Start a video call
   - Open chat and send messages
   - See personality-based AI responses

### **Test with Different Companions**

Try these messages with different companions:

- **Alex (Friendly)**: "Hello! How are you?"
- **Sarah (Professional)**: "I need help with a project"
- **Marcus (Tech)**: "What's the latest in AI technology?"
- **Emma (Creative)**: "I'm working on an art project"
- **David (Business)**: "I need business advice"
- **Luna (Wellness)**: "I'm feeling stressed today"

## 🎉 Ready for Production

The system is now ready for:

1. **AI Integration** - Connect to OpenAI, Gemini, or other AI services
2. **Voice Responses** - Add ElevenLabs voice synthesis
3. **Real-time Chat** - WebSocket-based real-time communication
4. **Context Awareness** - Conversation history and context
5. **Multiple Personalities** - 6 unique AI companion personalities

## 🚀 Next Steps

1. **Add API Keys** - Configure your preferred AI service
2. **Test Responses** - Verify AI responses work correctly
3. **Add Voice** - Integrate ElevenLabs for voice responses
4. **Deploy** - Deploy to production with proper API keys
5. **Monitor** - Add logging and monitoring for AI responses

The application now has a complete AI response system with multiple companion personalities! 🎉


