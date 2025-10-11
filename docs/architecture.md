# Architecture Documentation

## System Overview

The AI Companion Video Call application is built with a modern microservices architecture, separating the frontend and backend concerns while maintaining real-time communication capabilities.

## Architecture Diagram

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   External      │
│   (Next.js)     │    │   (FastAPI)     │    │   Services      │
├─────────────────┤    ├─────────────────┤    ├─────────────────┤
│ • React UI      │    │ • REST API       │    │ • Persona API   │
│ • WebRTC Client │◄──►│ • WebSocket      │    │ • STUN/TURN     │
│ • Socket.IO     │    │ • Room Management│    │ • Redis         │
│ • Tailwind CSS  │    │ • Media Signaling│    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Component Architecture

### Frontend Components

#### 1. Main Page (`app/page.tsx`)
- **Purpose**: Companion selection interface
- **Features**: 
  - Fetches available companions from backend
  - Displays companion avatars and metadata
  - Initiates video calls

#### 2. Video Call Modal (`components/VideoCallModal.tsx`)
- **Purpose**: Main video call interface
- **Features**:
  - WebRTC video/audio streaming
  - Call controls (mute, camera, recording)
  - Real-time chat integration
  - Call timer and status display

#### 3. WebRTC Hook (`hooks/useWebRTC.ts`)
- **Purpose**: WebRTC connection management
- **Features**:
  - Peer connection establishment
  - Media stream handling
  - ICE candidate exchange
  - Recording functionality

### Backend Services

#### 1. FastAPI Server (`backend/main.py`)
- **Purpose**: REST API and WebSocket signaling
- **Endpoints**:
  - Room management
  - Companion data proxy
  - WebRTC configuration
  - Chat message handling

#### 2. WebSocket Signaling
- **Purpose**: Real-time communication for WebRTC
- **Events**: join, offer, answer, candidate, leave, end

## Data Flow

### 1. Call Initiation Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend
    participant C as Companion

    U->>F: Select companion
    F->>B: POST /api/video/rooms
    B->>F: Return room_id
    F->>B: WebSocket join room
    F->>F: Start local media
    F->>B: WebRTC offer
    B->>F: WebRTC answer
    F->>F: Establish peer connection
    F->>U: Video call active
```

### 2. WebRTC Signaling Flow

```mermaid
sequenceDiagram
    participant A as User A
    participant B as Backend
    participant C as User B

    A->>B: WebSocket: join room
    B->>C: WebSocket: user_joined
    A->>B: WebSocket: offer (SDP)
    B->>C: WebSocket: offer
    C->>B: WebSocket: answer (SDP)
    B->>A: WebSocket: answer
    A->>B: WebSocket: ICE candidate
    B->>C: WebSocket: ICE candidate
    C->>B: WebSocket: ICE candidate
    B->>A: WebSocket: ICE candidate
    Note over A,C: Direct peer-to-peer connection established
```

## Technology Stack

### Frontend
- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **WebRTC**: Native WebRTC APIs
- **Signaling**: Socket.IO client
- **HTTP Client**: Fetch API

### Backend
- **Framework**: FastAPI
- **Language**: Python 3.8+
- **WebSocket**: FastAPI WebSocket support
- **Database**: Redis (in-memory)
- **HTTP Client**: httpx
- **Validation**: Pydantic

### External Services
- **STUN Servers**: Google STUN servers
- **TURN Servers**: Optional (Twilio, LiveKit)
- **Companion Data**: External persona API
- **Media Storage**: Local recording (optional cloud upload)

## Security Considerations

### 1. WebRTC Security
- **HTTPS Required**: WebRTC requires secure context
- **ICE Server Validation**: Validate STUN/TURN server credentials
- **Media Permissions**: Browser-level permission management

### 2. API Security
- **CORS Configuration**: Proper cross-origin setup
- **Input Validation**: Pydantic model validation
- **Rate Limiting**: Consider implementing for production

### 3. Data Privacy
- **Local Processing**: Media streams processed locally
- **No Server Recording**: Peer-to-peer communication
- **Optional Recording**: Client-side only with user consent

## Scalability Considerations

### 1. Horizontal Scaling
- **Stateless Backend**: Redis for session management
- **Load Balancing**: Multiple backend instances
- **CDN**: Static asset delivery

### 2. WebRTC Scaling
- **SFU Integration**: For multiple participants
- **TURN Servers**: NAT traversal support
- **Media Optimization**: Adaptive bitrate streaming

### 3. Database Scaling
- **Redis Clustering**: For high availability
- **Message Persistence**: Optional database integration
- **Analytics**: Call metrics and monitoring

## Deployment Architecture

### Development
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Frontend  │    │   Backend   │    │   Redis     │
│  (Next.js)  │    │ (FastAPI)   │    │ (Local)     │
│ Port 3000   │◄──►│ Port 8000   │◄──►│ Port 6379   │
└─────────────┘    └─────────────┘    └─────────────┘
```

### Production
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   CDN       │    │   Load      │    │   Redis     │
│ (Static)    │    │  Balancer   │    │  Cluster    │
└─────────────┘    └─────────────┘    └─────────────┘
                           │
                   ┌───────┴───────┐
                   │   Backend     │
                   │  Instances    │
                   │ (FastAPI)     │
                   └───────────────┘
```

## Performance Optimizations

### 1. Frontend
- **Code Splitting**: Next.js automatic code splitting
- **Image Optimization**: Next.js image optimization
- **Bundle Analysis**: Webpack bundle analyzer
- **Lazy Loading**: Component lazy loading

### 2. Backend
- **Async Processing**: FastAPI async/await
- **Connection Pooling**: Redis connection pooling
- **Caching**: Redis caching for companion data
- **Compression**: Gzip compression

### 3. WebRTC
- **Adaptive Bitrate**: Dynamic quality adjustment
- **Echo Cancellation**: Browser audio processing
- **Noise Suppression**: Browser audio processing
- **Bandwidth Optimization**: Dynamic resolution adjustment

## Monitoring and Logging

### 1. Application Metrics
- **Call Success Rate**: WebRTC connection success
- **Latency Monitoring**: Round-trip time measurement
- **Error Tracking**: Failed connection attempts
- **Usage Analytics**: Call duration and frequency

### 2. Infrastructure Metrics
- **Server Performance**: CPU, memory, network
- **Database Performance**: Redis connection metrics
- **Network Monitoring**: Bandwidth and latency
- **Error Logging**: Application error tracking

## Future Enhancements

### 1. AI Integration
- **Voice Synthesis**: ElevenLabs integration
- **Natural Language**: GPT integration for responses
- **Emotion Recognition**: Real-time emotion analysis
- **Personalization**: User preference learning

### 2. Advanced Features
- **Screen Sharing**: Desktop/window sharing
- **File Transfer**: In-call file sharing
- **Group Calls**: Multiple participant support
- **Recording**: Cloud-based call recording

### 3. Platform Extensions
- **Mobile Apps**: React Native implementation
- **Desktop Apps**: Electron wrapper
- **VR/AR Support**: Immersive video calls
- **IoT Integration**: Smart device connectivity


