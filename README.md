# AI Companion Video Call & Streaming

A real-time video calling application that enables users to have video conversations with AI companions using WebRTC technology.

## Features

- **Companion Selection**: Browse and select from multiple AI companions with avatars and voice IDs
- **Real-time Video Calls**: WebRTC-based peer-to-peer video streaming
- **Live Chat**: Real-time messaging during video calls
- **Call Controls**: Mute/unmute, camera toggle, recording, call timer
- **Responsive Design**: Modern UI with Tailwind CSS

## Tech Stack

### Frontend
- Next.js 14 with TypeScript
- Tailwind CSS for styling
- Socket.IO client for WebRTC signaling
- Custom WebRTC hook for media management

### Backend
- FastAPI with Python
- WebSocket signaling for WebRTC
- Redis for room management
- External API integration for companion data

## Quick Start

### Prerequisites
- Node.js 18+ and npm
- Python 3.8+
- Redis server

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Start Redis server (if not running):
```bash
# On Windows with Redis installed
redis-server

# On macOS with Homebrew
brew services start redis

# On Ubuntu/Debian
sudo systemctl start redis
```

5. Run the backend server:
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
4. Click "Start Video Call" to begin the video conversation
5. Use the call controls to mute/unmute, toggle camera, or start recording
6. Use the chat panel to send messages during the call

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

