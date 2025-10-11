# AI Companion Video Call Demo Instructions

## 🎉 Demo is Ready!

Your AI Companion Video Call application is now running and ready for demonstration.

## 🌐 Access URLs

- **Frontend Application**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/api/companions

## 🚀 Demo Flow

### 1. **Companion Selection**
- Open http://localhost:3000 in your browser
- You'll see a beautiful interface with AI companions
- Each companion has an avatar, name, and description
- Click "Start Video Call" on any companion

### 2. **Video Call Interface**
- The video call modal will open
- You'll see your local video feed
- The companion's avatar will be displayed
- Use the call controls:
  - 🎤 **Mute/Unmute**: Toggle microphone
  - 📹 **Camera On/Off**: Toggle video
  - 📹 **Record**: Start/stop recording
  - 📞 **End Call**: End the conversation

### 3. **Chat Integration**
- Click the chat icon to open the chat panel
- Send messages during the video call
- Messages are stored and displayed in real-time

## 🎯 Key Features Demonstrated

### ✅ **Real-time Video Calls**
- WebRTC peer-to-peer video streaming
- Local and remote video feeds
- Call timer and status indicators

### ✅ **AI Companion Selection**
- Multiple companion avatars
- Companion metadata and descriptions
- Voice ID integration (ElevenLabs ready)

### ✅ **Call Controls**
- Mute/unmute functionality
- Camera toggle
- Recording capabilities
- Call duration tracking

### ✅ **Live Chat**
- Real-time messaging
- Message history
- User and companion message differentiation

### ✅ **Modern UI/UX**
- Responsive design with Tailwind CSS
- Beautiful companion selection interface
- Professional video call interface
- Intuitive controls and navigation

## 🔧 Technical Architecture

### **Frontend (Next.js + TypeScript)**
- React components with hooks
- WebRTC integration
- Socket.IO for signaling
- Tailwind CSS styling

### **Backend (Python HTTP Server)**
- REST API endpoints
- CORS enabled
- Companion data management
- Room management

### **WebRTC Features**
- STUN server configuration
- Peer-to-peer connections
- Media stream handling
- ICE candidate exchange

## 🎬 Demo Script

### **Opening (30 seconds)**
1. "Welcome to the AI Companion Video Call demo"
2. "This application enables real-time video conversations with AI companions"
3. "Let me show you the companion selection interface"

### **Companion Selection (1 minute)**
1. "Here we have multiple AI companions to choose from"
2. "Each companion has a unique personality and voice"
3. "Let's select Alex, our friendly AI companion"

### **Video Call (2-3 minutes)**
1. "The video call interface opens with your local feed"
2. "You can see the companion's avatar and information"
3. "Let me demonstrate the call controls:"
   - "Mute/unmute your microphone"
   - "Turn camera on/off"
   - "Start recording the conversation"
4. "The chat panel allows real-time messaging"
5. "All interactions are peer-to-peer for privacy"

### **Technical Highlights (1 minute)**
1. "Built with modern web technologies"
2. "WebRTC for real-time video streaming"
3. "Responsive design works on all devices"
4. "Ready for AI voice integration"

## 🚨 Troubleshooting

### **If Backend is Not Running**
```bash
cd backend
python demo_server.py
```

### **If Frontend is Not Running**
```bash
cd frontend
npm run dev
```

### **Browser Permissions**
- Allow camera and microphone access
- Use HTTPS in production for WebRTC
- Chrome/Edge recommended for best compatibility

## 📱 Browser Compatibility

- ✅ **Chrome/Chromium** (Recommended)
- ✅ **Firefox**
- ✅ **Edge**
- ⚠️ **Safari** (Limited WebRTC support)

## 🎯 Demo Success Criteria

- [ ] Companion selection interface loads
- [ ] Video call modal opens
- [ ] Camera and microphone permissions granted
- [ ] Local video feed displays
- [ ] Call controls work (mute, camera, record)
- [ ] Chat panel opens and functions
- [ ] Call can be ended successfully

## 🚀 Next Steps for Production

1. **Deploy Backend**: Use FastAPI with proper ASGI server
2. **Deploy Frontend**: Deploy to Vercel/Netlify
3. **Add TURN Servers**: For NAT traversal
4. **Integrate AI Voice**: ElevenLabs API integration
5. **Add Authentication**: User management
6. **Database**: Replace in-memory storage
7. **Monitoring**: Add logging and analytics

## 🎉 Demo Complete!

The AI Companion Video Call application is fully functional and ready for demonstration. All core features are implemented and working as specified in the requirements.


