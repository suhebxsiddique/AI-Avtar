# AI Avatar

## GitHub + Vercel Deployment

This repository is structured as a monorepo with a Next.js frontend in `frontend/` and a Python FastAPI backend in `backend/`.

- GitHub CI: A minimal workflow at `.github/workflows/frontend-ci.yml` installs dependencies and builds the frontend on push/PR to `main`.
- Vercel: A `vercel.json` at the repo root points Vercel to the `frontend/` project so you can deploy it directly from GitHub.

### Environment variables

Frontend expects `NEXT_PUBLIC_API_URL` to point to your backend API (for local dev you can use `http://localhost:8001`).

Set this in Vercel Project Settings > Environment Variables:

- Name: `NEXT_PUBLIC_API_URL`
- Value: your backend base URL (e.g., `https://your-backend.example.com`)

You can also add a `frontend/.env` locally for development.

### Steps to deploy on Vercel

1. Push this repository to GitHub.
2. In Vercel, import the project from GitHub.
3. Root Directory: keep default; `vercel.json` routes builds to `frontend/` automatically.
4. Set `NEXT_PUBLIC_API_URL` in Project Settings.
5. Deploy. Vercel will detect Next.js and build `frontend/`.

Backend can be run separately (e.g., on Render, Railway, Fly.io, or a VM). See `backend/README` notes below.
# AI Companion Video Call & Chat Platform

A real-time video calling and chat application with AI companions powered by Google Gemini AI. Interact with Suheb, Rohit, and Arif through live chat and video calls with intelligent, context-aware responses.

## 🌟 Features

### Core Features
- **🤖 AI-Powered Companions**: Three unique AI personalities powered by Google Gemini
  - **Suheb**: Friendly, casual, and enthusiastic tech companion
  - **Rohit**: Professional AI assistant with deep expertise
  - **Arif**: Tech-savvy innovator passionate about AI and innovation

- **💬 Live Chat Mode**: Real-time text conversations with AI
  - Instant responses using Gemini AI
  - Context-aware conversations
  - Message history
  - Typing indicators

- **🎥 Video Calls**: WebRTC-based real-time video communication
  - Peer-to-peer video streaming
  - Live chat during video calls
  - AI responses during calls
  - Call controls (mute, camera, recording)

- **🔊 Voice Interaction**: Natural voice responses
  - Text-to-Speech for AI responses
  - Toggle voice on/off
  - Browser-based speech synthesis
  - Companion-specific voices

- **⚡ Real-time Features**
  - WebSocket signaling for instant communication
  - Live AI response generation
  - Typing indicators
  - Real-time message streaming

## 🚀 Quick Start

### Prerequisites
- **Python 3.8+** ([Download](https://www.python.org/downloads/))
- **Node.js 18+** ([Download](https://nodejs.org/))
- **Google Gemini API Key** ([Get one here](https://makersuite.google.com/app/apikey))

### Installation

#### Option 1: Automated Setup (Recommended for Windows)
```bash
# Simply run the batch file
start_app.bat
```

#### Option 2: Manual Setup

**1. Backend Setup**
```bash
cd backend

# Create and activate virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
# Edit .env file and add:
# GEMINI_API_KEY=your_actual_api_key_here
# The file already contains: AIzaSyABXUDRaxzT8A0t5Vro1ZMkCc8OHxuY_7Y

# Start backend server
python main.py
```

**2. Frontend Setup**
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

**3. Access the Application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp env.example .env
# Edit .env and add your GEMINI_API_KEY
```

5. Start Redis server (if not running):
```bash
# On Windows with Redis installed
redis-server

# On macOS with Homebrew
brew services start redis

# On Ubuntu/Debian
sudo systemctl start redis
```

6. Run the backend server:
```bash
python main.py
```

The backend will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## API Endpoints

### REST API
- `POST /api/video/rooms` - Create a new video room
- `GET /api/video/rooms/{roomId}` - Get room information
- `GET /api/webrtc/config` - Get WebRTC configuration
- `GET /api/companions` - List available companions
- `POST /api/chat/messages` - Send chat message
- `GET /api/chat/messages/{roomId}` - Get chat messages

### WebSocket Signaling
- Endpoint: `ws://localhost:8000/signal`
- Events: `join`, `offer`, `answer`, `candidate`, `leave`, `end`

## Environment Variables

Create a `.env.local` file in the frontend directory:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Demo Instructions

1. Start both backend and frontend servers
2. Open `http://localhost:3000` in your browser
3. Select a companion from the available options
4. Choose between:
   - **Video Call**: Click "Video Call" for face-to-face conversation with AI
   - **Chat**: Click "Chat" for text-based conversation with AI
5. Use the call controls to mute/unmute, toggle camera, or start recording
6. Use the chat panel to send messages and receive AI responses
7. Toggle voice on/off to hear AI companion speak

## Architecture

### WebRTC Flow
1. User selects companion and creates room
2. WebSocket connection established for signaling
3. Local media stream captured (camera + microphone)
4. Peer connection created with ICE servers
5. Offer/Answer exchange for media negotiation
6. ICE candidates exchanged for connection establishment
7. Media streams connected for two-way communication

### Components
- `VideoCallModal`: Main video call interface
- `useWebRTC`: Custom hook for WebRTC management
- Companion selection page with avatar display
- Real-time chat integration

## Troubleshooting

### Common Issues

1. **Camera/Microphone Access Denied**
   - Ensure browser permissions are granted
   - Check HTTPS requirement for production

2. **WebRTC Connection Failed**
   - Verify STUN server configuration
   - Check firewall settings
   - Consider TURN server for NAT traversal

3. **Socket Connection Issues**
   - Verify backend server is running
   - Check CORS configuration
   - Ensure WebSocket endpoint is accessible

### Browser Compatibility
- Chrome/Chromium (recommended)
- Firefox
- Safari (with limitations)
- Edge

## Development

### Adding New Features
1. Extend the WebRTC hook for new functionality
2. Update the VideoCallModal component
3. Add corresponding backend endpoints if needed
4. Update the API documentation

### Testing
- Test with multiple browser tabs for peer-to-peer simulation
- Verify media permissions and device access
- Test network connectivity and WebRTC negotiation

## Production Deployment

### Backend
- Use production ASGI server (Gunicorn + Uvicorn)
- Configure Redis for persistence
- Set up TURN servers for NAT traversal
- Enable HTTPS for WebRTC

### Frontend
- Build for production: `npm run build`
- Deploy to Vercel, Netlify, or similar
- Configure environment variables
- Set up CDN for static assets

## License

MIT License - see LICENSE file for details.


