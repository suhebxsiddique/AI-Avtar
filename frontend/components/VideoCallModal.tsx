'use client'

import { useState, useEffect, useRef } from 'react'
import { useWebRTC } from '@/hooks/useWebRTC'
import { useVoice } from '@/hooks/useVoice'
import { Mic, MicOff, Video, VideoOff, Phone, PhoneOff, MessageCircle, X, Send, Volume2, VolumeX } from 'lucide-react'

interface Companion {
  id: string
  name: string
  avatar_url: string
  voice_id: string
  description: string
}

interface ChatMessage {
  from: string
  text: string
  timestamp: string
  isTyping?: boolean
  companion?: any
}

interface VideoCallModalProps {
  roomId: string
  userId: string
  companion: Companion
  onEnd: (recordingBlob?: Blob) => void
  onMessage?: (msg: { from: 'user' | 'companion'; text: string }) => void
  captions?: boolean
}

export default function VideoCallModal({
  roomId,
  userId,
  companion,
  onEnd,
  onMessage,
  captions = false
}: VideoCallModalProps) {
  const [showChat, setShowChat] = useState(false)
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([])
  const [newMessage, setNewMessage] = useState('')
  const [isConnecting, setIsConnecting] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [hasGreeted, setHasGreeted] = useState(false)
  const [isTypingMessage, setIsTypingMessage] = useState('')
  const [isSpeaking, setIsSpeaking] = useState(false)
  const [voiceEnabled, setVoiceEnabled] = useState(true)

  const localVideoRef = useRef<HTMLVideoElement>(null)
  const remoteVideoRef = useRef<HTMLVideoElement>(null)
  const chatContainerRef = useRef<HTMLDivElement>(null)

  const {
    localStream,
    remoteStream,
    isConnected,
    isMuted,
    isVideoEnabled,
    isRecording,
    callDuration,
    startLocalMedia,
    joinRoom,
    toggleMic,
    toggleCamera,
    startRecording,
    stopRecording,
    endCall
  } = useWebRTC()

  const { speak, stop: stopVoice, isSpeaking: voiceIsSpeaking, checkSupport } = useVoice()

  useEffect(() => {
    initializeCall()
    checkSupport() // Check voice support
    return () => {
      endCall()
      stopVoice() // Stop any ongoing speech
    }
  }, [])

  useEffect(() => {
    // Send initial greeting when call starts
    if (isConnected && !hasGreeted) {
      sendInitialGreeting()
      setHasGreeted(true)
    }
  }, [isConnected, hasGreeted])

  const sendInitialGreeting = async () => {
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/ai/greeting/${companion.id}?call_type=video_call`)
      const data = await response.json()
      
      if (data.greeting) {
        const greetingMessage = {
          from: 'companion',
          text: data.greeting,
          timestamp: new Date().toISOString(),
          companion: companion
        }
        setChatMessages(prev => [...prev, greetingMessage])
        
        // Speak the greeting if voice is enabled
        if (voiceEnabled) {
          speak(data.greeting, companion.id)
        }
        
        // Notify parent component about the greeting
        if (onMessage) {
          onMessage({ from: 'companion', text: data.greeting })
        }
      }
    } catch (error) {
      console.error('Error getting greeting:', error)
    }
  }

  useEffect(() => {
    if (localStream && localVideoRef.current) {
      localVideoRef.current.srcObject = localStream
    }
  }, [localStream])

  useEffect(() => {
    if (remoteStream && remoteVideoRef.current) {
      remoteVideoRef.current.srcObject = remoteStream
    }
  }, [remoteStream])

  useEffect(() => {
    if (chatContainerRef.current) {
      chatContainerRef.current.scrollTop = chatContainerRef.current.scrollHeight
    }
  }, [chatMessages])

  const initializeCall = async () => {
    try {
      setIsConnecting(true)
      setError(null)

      // Start local media
      await startLocalMedia()
      
      // Join the room (simplified for demo)
      await joinRoom(roomId, 'user')
      
      setIsConnecting(false)
    } catch (err) {
      console.error('Error initializing call:', err)
      setError('Failed to start video call. Please check your camera and microphone permissions.')
      setIsConnecting(false)
    }
  }

  const handleEndCall = async () => {
    let recordingBlob: Blob | undefined
    
    if (isRecording) {
      recordingBlob = await stopRecording()
    }
    
    await endCall()
    onEnd(recordingBlob)
  }

  const handleSendMessage = async () => {
    if (newMessage.trim()) {
      const message = {
        from: 'user',
        text: newMessage.trim(),
        timestamp: new Date().toISOString()
      }
      
      setChatMessages(prev => [...prev, message])
      
      // Show typing indicator
      const typingMessage = {
        from: 'companion',
        text: '...',
        timestamp: new Date().toISOString(),
        isTyping: true
      }
      setChatMessages(prev => [...prev, typingMessage])
      
      // Send to backend and get AI response
      try {
        const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/chat/messages`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            room_id: roomId,
            from_user: 'user',
            text: newMessage.trim(),
            timestamp: new Date().toISOString(),
            companion_id: companion.id
          })
        })
        
        const data = await response.json()
        
        // Remove typing indicator
        setChatMessages(prev => prev.filter(msg => !msg.isTyping))
        
        // Add AI response to chat
        if (data.ai_response) {
          const aiMessage = {
            from: 'companion',
            text: data.ai_response,
            timestamp: new Date().toISOString(),
            companion: companion
          }
          setChatMessages(prev => [...prev, aiMessage])
          
          // Speak the AI response if voice is enabled
          if (voiceEnabled) {
            speak(data.ai_response, companion.id)
          }
          
          // Notify parent component about the AI response
          if (onMessage) {
            onMessage({ from: 'companion', text: data.ai_response })
          }
        }
      } catch (error) {
        console.error('Error sending message:', error)
        // Remove typing indicator on error
        setChatMessages(prev => prev.filter(msg => !msg.isTyping))
        
        // Add error message
        const errorMessage = {
          from: 'companion',
          text: "I'm having trouble processing that right now. Could you try again?",
          timestamp: new Date().toISOString(),
          companion: companion
        }
        setChatMessages(prev => [...prev, errorMessage])
      }
      
      setNewMessage('')
    }
  }

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
  }

  if (error) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg p-8 max-w-md mx-4">
          <div className="text-center">
            <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <X className="w-8 h-8 text-red-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Call Failed</h3>
            <p className="text-gray-600 mb-6">{error}</p>
            <button
              onClick={() => onEnd()}
              className="bg-red-600 hover:bg-red-700 text-white px-6 py-2 rounded-lg"
            >
              Close
            </button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="fixed inset-0 bg-black z-50 flex flex-col">
      {/* Header */}
      <div className="bg-gray-900 text-white p-4 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <img
            src={companion.avatar_url}
            alt={companion.name}
            className="w-10 h-10 rounded-full"
          />
          <div>
            <h2 className="font-semibold">{companion.name}</h2>
            <p className="text-sm text-gray-300">
              {isConnecting ? 'Connecting...' : isConnected ? formatDuration(callDuration) : 'Disconnected'}
            </p>
          </div>
        </div>
        
        <div className="flex items-center gap-2">
          <button
            onClick={() => setVoiceEnabled(!voiceEnabled)}
            className={`p-2 rounded-lg transition-colors ${
              voiceEnabled ? 'bg-green-600 hover:bg-green-700' : 'hover:bg-gray-700'
            }`}
            title={voiceEnabled ? 'Disable voice' : 'Enable voice'}
          >
            {voiceEnabled ? <Volume2 className="w-5 h-5" /> : <VolumeX className="w-5 h-5" />}
          </button>
          <button
            onClick={() => setShowChat(!showChat)}
            className="p-2 hover:bg-gray-700 rounded-lg transition-colors"
          >
            <MessageCircle className="w-5 h-5" />
          </button>
          <button
            onClick={handleEndCall}
            className="p-2 hover:bg-gray-700 rounded-lg transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
      </div>

      {/* Video Container */}
      <div className="flex-1 relative">
        {/* Remote Video */}
        <div className="absolute inset-0">
          {remoteStream ? (
            <video
              ref={remoteVideoRef}
              autoPlay
              playsInline
              className="w-full h-full object-cover"
            />
          ) : (
            <div className="w-full h-full bg-gray-800 flex items-center justify-center">
              <div className="text-center text-white">
                <img
                  src={companion.avatar_url}
                  alt={companion.name}
                  className="w-32 h-32 rounded-full mx-auto mb-4"
                />
                <p className="text-lg font-semibold">{companion.name}</p>
                <p className="text-sm text-gray-400">
                  {isConnecting ? 'Connecting...' : isConnected ? 'Connected' : 'AI Companion Ready'}
                </p>
                {isConnected && (
                  <div className="mt-4">
                    <div className="w-4 h-4 bg-green-500 rounded-full mx-auto animate-pulse"></div>
                    <p className="text-xs text-green-400 mt-2">Live</p>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>

        {/* Local Video */}
        {localStream && (
          <div className="absolute top-4 right-4 w-48 h-36 bg-gray-800 rounded-lg overflow-hidden">
            <video
              ref={localVideoRef}
              autoPlay
              playsInline
              muted
              className="w-full h-full object-cover"
            />
          </div>
        )}

        {/* Call Controls */}
        <div className="absolute bottom-8 left-1/2 transform -translate-x-1/2 flex gap-4">
          <button
            onClick={() => toggleMic(!isMuted)}
            className={`control-button ${isMuted ? 'mute' : 'active'}`}
            title={isMuted ? 'Unmute' : 'Mute'}
          >
            {isMuted ? <MicOff className="w-6 h-6" /> : <Mic className="w-6 h-6" />}
          </button>
          
          <button
            onClick={() => toggleCamera(!isVideoEnabled)}
            className={`control-button ${isVideoEnabled ? 'active' : 'camera'}`}
            title={isVideoEnabled ? 'Turn off camera' : 'Turn on camera'}
          >
            {isVideoEnabled ? <Video className="w-6 h-6" /> : <VideoOff className="w-6 h-6" />}
          </button>
          
          <button
            onClick={isRecording ? stopRecording : startRecording}
            className={`control-button ${isRecording ? 'active' : ''}`}
            title={isRecording ? 'Stop recording' : 'Start recording'}
          >
            <div className={`w-3 h-3 rounded-full ${isRecording ? 'bg-white' : 'bg-red-500'}`} />
          </button>
          
          <button
            onClick={handleEndCall}
            className="control-button end"
            title="End call"
          >
            <PhoneOff className="w-6 h-6" />
          </button>
        </div>
      </div>

      {/* Chat Panel */}
      {showChat && (
        <div className="absolute right-0 top-0 h-full w-80 bg-white border-l border-gray-200 flex flex-col">
          <div className="p-4 border-b border-gray-200">
            <h3 className="font-semibold text-gray-900">Chat with {companion.name}</h3>
          </div>
          
          <div
            ref={chatContainerRef}
            className="flex-1 overflow-y-auto p-4 space-y-3"
          >
            {chatMessages.map((message, index) => (
              <div
                key={index}
                className={`flex ${message.from === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                {message.from === 'companion' && (
                  <img
                    src={companion.avatar_url}
                    alt={companion.name}
                    className="w-8 h-8 rounded-full mr-2 mt-1"
                  />
                )}
                <div
                  className={`max-w-xs px-3 py-2 rounded-lg ${
                    message.from === 'user'
                      ? 'bg-blue-600 text-white'
                      : 'bg-green-100 text-gray-900 border border-green-200'
                  }`}
                >
                  {message.from === 'companion' && (
                    <p className="text-xs font-semibold text-green-600 mb-1">
                      {companion.name}
                    </p>
                  )}
                  {message.isTyping ? (
                    <div className="flex items-center space-x-1">
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                    </div>
                  ) : (
                    <p className="text-sm">{message.text}</p>
                  )}
                  <p className="text-xs opacity-70 mt-1">
                    {new Date(message.timestamp).toLocaleTimeString()}
                  </p>
                </div>
              </div>
            ))}
          </div>
          
          <div className="p-4 border-t border-gray-200">
            <div className="flex gap-2">
              <input
                type="text"
                value={newMessage}
                onChange={(e) => setNewMessage(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
                placeholder="Type a message..."
                className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              <button
                onClick={handleSendMessage}
                className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg"
              >
                Send
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
