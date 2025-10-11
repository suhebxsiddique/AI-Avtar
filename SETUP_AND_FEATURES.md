# AI Avatar Video Chat - Complete Setup Guide

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Node.js 18 or higher
- Google Gemini API key

### Installation & Running

#### Option 1: Automated Setup (Recommended)
```bash
# Windows
start_app.bat

# Linux/Mac
./start_demo.sh
```

#### Option 2: Manual Setup

**Backend Setup:**
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
# Edit .env file and add your Gemini API key
# GEMINI_API_KEY=your_api_key_here

# Start backend server
python main.py
```

**Frontend Setup:**
```bash
cd frontend

# Install dependencies
npm install

# Create .env.local file
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Start development server
npm run dev
```

## ✨ New Features Added

### 1. **Updated AI Companions**
- **Suheb**: Friendly and enthusiastic tech companion
- **Rohit**: Professional AI assistant with expertise
- **Arif**: Tech-savvy innovator passionate about AI

### 2. **Gemini AI Integration**
- Full integration with Google Gemini API
- Context-aware responses
- Personality-based conversations
- Live response generation

### 3. **Live Chat Mode**
- Real-time messaging with AI
- Typing indicators
- Message history
- Voice responses (optional)

### 4. **Voice Interaction**
- Text-to-Speech for AI responses
- Toggle voice on/off
- Browser-based speech synthesis
- Natural voice responses

### 5. **Video Call Support**
- WebRTC video calling
- Real-time chat during calls
- AI companion video avatars
- Call controls (mute, camera, etc.)

## 🎯 How to Use

### Starting a Chat Session
1. Open the application (http://localhost:3000)
2. Select a companion (Suheb, Rohit, or Arif)
3. Click "Chat" button
4. Start typing your message
5. AI will respond in real-time
6. Toggle voice button to enable/disable speech

### Starting a Video Call
1. Select a companion
2. Click "Video Call" button
3. Allow camera/microphone access
4. Chat with AI during the call
5. Use controls to mute/toggle camera

## 🔧 Configuration

### Backend Configuration (.env)
```env
GEMINI_API_KEY=your_gemini_api_key_here
REDIS_URL=redis://localhost:6379
HOST=0.0.0.0
PORT=8000
```

### Frontend Configuration (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 📡 API Endpoints

### Companion Management
- `GET /api/companions` - List all AI companions
- `GET /api/ai/greeting/{companion_id}` - Get personalized greeting

### Chat System
- `POST /api/chat/messages` - Send message and get AI response
- `GET /api/chat/messages/{room_id}` - Get chat history

### Video Call
- `POST /api/video/rooms` - Create video call room
- `GET /api/video/rooms/{room_id}` - Get room details
- `POST /api/ai/video-response` - Get AI response during video call

### Voice
- `POST /api/voice/speak` - Generate speech for text
- `GET /api/voice/available` - Get available voices

### WebSocket
- `WS /signal` - WebRTC signaling and live chat

## 🎨 AI Companion Personalities

### Suheb
- **Personality**: Friendly, casual, and enthusiastic
- **Style**: Conversational, uses emojis, upbeat
- **Best For**: Casual conversations, tech discussions

### Rohit
- **Personality**: Professional, helpful, and knowledgeable
- **Style**: Articulate, well-structured, professional
- **Best For**: Problem-solving, detailed information

### Arif
- **Personality**: Tech-savvy, innovative, and analytical
- **Style**: Direct, analytical, tech-focused
- **Best For**: Tech trends, innovation, analysis

## 🔥 Live Interaction Features

### Real-time Chat
- Instant AI responses using Gemini
- Message streaming
- Typing indicators
- Context-aware conversations

### Voice Responses
- Automatic text-to-speech
- Natural voice synthesis
- Toggle on/off support
- Companion-specific voices

### Video Integration
- Live video with AI avatar
- Chat during video calls
- Real-time AI responses
- WebRTC peer-to-peer

## 🐛 Troubleshooting

### Backend won't start
- Check if Gemini API key is set in `.env`
- Verify Python 3.8+ is installed
- Check if port 8000 is available

### Frontend won't start
- Run `npm install` in frontend folder
- Check if `.env.local` exists
- Verify Node.js 18+ is installed
- Check if port 3000 is available

### AI not responding
- Verify Gemini API key is valid
- Check backend logs for errors
- Ensure backend is running
- Check network connection

### Voice not working
- Check browser compatibility
- Enable voice in chat interface
- Check audio permissions
- Try different browser

## 📊 System Requirements

### Minimum
- CPU: Dual-core processor
- RAM: 4GB
- Storage: 1GB free space
- Internet: Stable connection

### Recommended
- CPU: Quad-core processor
- RAM: 8GB
- Storage: 2GB free space
- Internet: High-speed connection

## 🌐 Browser Compatibility

- Chrome 90+ (Recommended)
- Firefox 88+
- Edge 90+
- Safari 14+

## 📝 Important Notes

1. **Gemini API Key**: Required for AI functionality
2. **Redis**: Optional, uses in-memory storage if not available
3. **WebRTC**: Requires HTTPS in production
4. **Voice**: Browser-based, no server required

## 🎓 Usage Tips

1. **Clear Messages**: Be specific in your questions
2. **Context**: Provide context for better responses
3. **Voice**: Toggle off if not needed to save bandwidth
4. **Companions**: Try different companions for different needs

## 🔒 Privacy & Security

- No data is stored permanently (unless Redis is configured)
- WebRTC connections are peer-to-peer
- API keys are stored securely
- Chat history expires after 1 hour

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review API documentation at http://localhost:8000/docs
3. Check browser console for errors
4. Verify all services are running

## 🎉 Enjoy Your AI Companion!

Your AI companions Suheb, Rohit, and Arif are ready to chat, help, and interact with you in real-time!
