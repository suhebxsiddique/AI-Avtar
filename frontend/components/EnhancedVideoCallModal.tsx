'use client'

import { useState, useEffect, useRef, useCallback } from 'react'
import { useWebRTC } from '@/hooks/useWebRTC'
import { 
  Mic, MicOff, Video, VideoOff, Phone, PhoneOff, 
  MessageCircle, X, Send, Volume2, VolumeX, 
  Smile, Settings, Maximize2 
} from 'lucide-react'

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
  messageId?: string
}

interface VideoCallModalProps {
  roomId: string
  userId: string
  companion: Companion
  onEnd: (recordingBlob?: Blob) => void
  onMessage?: (msg: { from: 'user' | 'companion'; text: string }) => void
  captions?: boolean
}

export default function EnhancedVideoCallModal({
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
  const [isTypingMessage, setIsTypingMessage] = useState('')
  const [isConnecting, setIsConnecting] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [hasGreeted, setHasGreeted] = useState(false)
  const [isSpeaking, setIsSpeaking] = useState(false)
  const [isCompanionTyping, setIsCompanionTyping] = useState(false)
  const [voiceEnabled, setVoiceEnabled] = useState(true)
  const [isFullscreen, setIsFullscreen] = useState(false)
  const [isListening, setIsListening] = useState(false)
  const [transcript, setTranscript] = useState('')
  const [recognition, setRecognition] = useState<any>(null)

  const localVideoRef = useRef<HTMLVideoElement>(null)
  const remoteVideoRef = useRef<HTMLVideoElement>(null)
  const chatContainerRef = useRef<HTMLDivElement>(null)
  const audioRef = useRef<HTMLAudioElement>(null)
  const speechSynthesisRef = useRef<SpeechSynthesisUtterance | null>(null)
  const typingTimeoutRef = useRef<NodeJS.Timeout | null>(null)
  const recognitionRef = useRef<any>(null)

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

  // Voice synthesis function with companion-specific voices
  const speakText = useCallback((text: string) => {
    if (!voiceEnabled || !window.speechSynthesis) return

    // Cancel any ongoing speech
    window.speechSynthesis.cancel()
    
    // Remove emojis and special characters from text before speaking
    // Using a comprehensive emoji regex pattern compatible with TypeScript
    const emojiRegex = /[\u2700-\u27BF]|[\uE000-\uF8FF]|\uD83C[\uDC00-\uDFFF]|\uD83D[\uDC00-\uDFFF]|[\u2011-\u26FF]|\uD83E[\uDD10-\uDDFF]|[\u2600-\u26FF]|[\u2700-\u27BF]|[\uD800-\uDBFF][\uDC00-\uDFFF]/g
    
    const cleanText = text
      .replace(emojiRegex, '') // Remove emojis
      .replace(/😊|😎|🎉|👍|🚀|💡|✨|🤖|🎯|🎤|🎨|💻|📱|🔧|⚡|🌟|❤️|💪|🙌|👋|😀|😃|😄|😁|😆|😅|🤣|😂|🙂|🙃|😉|😇/g, '') // Common emojis fallback
      .replace(/[\uD800-\uDBFF][\uDC00-\uDFFF]/g, '') // Surrogate pairs
      .replace(/[\u200D\uFE0F]/g, '') // Zero-width joiners and variation selectors
      .replace(/\s+/g, ' ') // Replace multiple spaces with single space
      .trim()
    
    // If text is empty after cleaning, don't speak
    if (!cleanText) return
    
    const utterance = new SpeechSynthesisUtterance(cleanText)
    
    // Get voices and select based on companion
    const voices = window.speechSynthesis.getVoices()
    
    // Configure voice based on companion personality
    let selectedVoice = null
    
    if (companion.id === '1') {
      // Suheb - Friendly, young, energetic male voice
      utterance.rate = 1.0
      utterance.pitch = 1.1
      utterance.volume = 0.9
      selectedVoice = voices.find(voice => 
        voice.name.includes('David') || 
        voice.name.includes('Google US English') ||
        voice.name.includes('Male') ||
        voice.lang.startsWith('en')
      )
    } else if (companion.id === '2') {
      // Rohit - Professional, mature, clear male voice
      utterance.rate = 0.9
      utterance.pitch = 0.95
      utterance.volume = 0.85
      selectedVoice = voices.find(voice => 
        voice.name.includes('Mark') || 
        voice.name.includes('George') ||
        voice.name.includes('Google UK English Male') ||
        (voice.lang.startsWith('en') && voice.name.toLowerCase().includes('male'))
      )
    } else if (companion.id === '3') {
      // Arif - Tech-savvy, analytical, slightly faster
      utterance.rate = 1.05
      utterance.pitch = 1.0
      utterance.volume = 0.9
      selectedVoice = voices.find(voice => 
        voice.name.includes('James') || 
        voice.name.includes('Google UK English Male') ||
        voice.name.includes('Richard') ||
        (voice.lang.startsWith('en') && !voice.name.toLowerCase().includes('female'))
      )
    }
    
    // Fallback to any English male voice
    if (!selectedVoice) {
      selectedVoice = voices.find(voice => 
        voice.lang.startsWith('en') && 
        !voice.name.toLowerCase().includes('female') &&
        !voice.name.toLowerCase().includes('zira')
      )
    }
    
    if (selectedVoice) {
      utterance.voice = selectedVoice
    }

    utterance.onstart = () => setIsSpeaking(true)
    utterance.onend = () => setIsSpeaking(false)
    utterance.onerror = () => setIsSpeaking(false)

    speechSynthesisRef.current = utterance
    window.speechSynthesis.speak(utterance)
  }, [voiceEnabled, companion.id])

  // Welcome greeting
  const playWelcomeGreeting = useCallback(async () => {
    if (hasGreeted) return

    const greetings = [
      `Hello! I'm ${companion.name}. Welcome to our video call! How are you today?`,
      `Hi there! It's great to see you. I'm ${companion.name}, your AI companion for today's call.`,
      `Welcome! I'm ${companion.name}. I'm excited to chat with you today. How can I help you?`
    ]
    
    const randomGreeting = greetings[Math.floor(Math.random() * greetings.length)]
    
    // Add greeting to chat
    const greetingMessage: ChatMessage = {
      from: 'companion',
      text: randomGreeting,
      timestamp: new Date().toISOString(),
      messageId: `greeting-${Date.now()}`
    }
    
    setChatMessages([greetingMessage])
    
    // Speak the greeting
    setTimeout(() => {
      speakText(randomGreeting)
    }, 1000)
    
    setHasGreeted(true)
  }, [hasGreeted, companion.name, speakText])

  // Initialize call
  useEffect(() => {
    initializeCall()
    initializeSpeechRecognition()
    
    // Load voices when they're ready
    if (window.speechSynthesis) {
      window.speechSynthesis.onvoiceschanged = () => {
        window.speechSynthesis.getVoices()
      }
    }
    
    return () => {
      if (speechSynthesisRef.current) {
        window.speechSynthesis.cancel()
      }
      if (recognitionRef.current) {
        recognitionRef.current.stop()
      }
      endCall()
    }
  }, [])

  // Initialize speech recognition for listening to user
  const initializeSpeechRecognition = () => {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = (window as any).webkitSpeechRecognition || (window as any).SpeechRecognition
      const recognition = new SpeechRecognition()
      
      recognition.continuous = true
      recognition.interimResults = true
      recognition.lang = 'en-US'
      
      recognition.onstart = () => {
        setIsListening(true)
        console.log('Speech recognition started')
      }
      
      recognition.onresult = async (event: any) => {
        let interimTranscript = ''
        let finalTranscript = ''
        
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const transcript = event.results[i][0].transcript
          if (event.results[i].isFinal) {
            finalTranscript += transcript
          } else {
            interimTranscript += transcript
          }
        }
        
        // Update transcript display
        setTranscript(finalTranscript || interimTranscript)
        
        // When user finishes speaking (final result), send to AI
        if (finalTranscript) {
          console.log('Final transcript:', finalTranscript)
          
          // Add user message to chat
          const userMessage: ChatMessage = {
            from: 'user',
            text: finalTranscript,
            timestamp: new Date().toISOString(),
            messageId: `user-voice-${Date.now()}`
          }
          setChatMessages(prev => [...prev, userMessage])
          
          // Clear transcript after sending
          setTranscript('')
          
          // Process with AI
          await processVoiceMessage(finalTranscript)
        }
      }
      
      recognition.onerror = (event: any) => {
        console.error('Speech recognition error:', event.error)
        if (event.error !== 'no-speech') {
          setIsListening(false)
        }
      }
      
      recognition.onend = () => {
        console.log('Speech recognition ended')
        // Auto-restart if voice is enabled
        if (voiceEnabled && isConnected) {
          setTimeout(() => {
            try {
              recognition.start()
            } catch (e) {
              console.log('Recognition already started')
            }
          }, 100)
        } else {
          setIsListening(false)
        }
      }
      
      recognitionRef.current = recognition
      setRecognition(recognition)
    } else {
      console.warn('Speech recognition not supported in this browser')
    }
  }

  // Process voice message with AI (streaming response)
  const processVoiceMessage = async (message: string) => {
    showTypingIndicator()
    
    try {
  const baseUrl = process.env.NEXT_PUBLIC_API_URL || (process.env.NODE_ENV === 'development' ? 'http://localhost:8001' : '')
  const response = await fetch(`${baseUrl}/api/chat/message`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          room_id: roomId,
          user_id: userId,
          message: message,
          companion_id: companion.id
        })
      })
      
      if (!response.ok) {
        throw new Error('Network response was not ok')
      }
      
      const data = await response.json()
      
      setIsCompanionTyping(false)
      
      if (data.response) {
        const aiMessage: ChatMessage = {
          from: 'companion',
          text: data.response,
          timestamp: new Date().toISOString(),
          messageId: `ai-voice-${Date.now()}`
        }
        
        setChatMessages(prev => [...prev, aiMessage])
        
        // Speak the AI response immediately
        speakText(data.response)
      }
    } catch (error) {
      console.error('Error processing voice message:', error)
      setIsCompanionTyping(false)
      
      const fallbackMessage: ChatMessage = {
        from: 'companion',
        text: "I'm having trouble connecting right now. Could you please try again?",
        timestamp: new Date().toISOString(),
        messageId: `fallback-${Date.now()}`
      }
      setChatMessages(prev => [...prev, fallbackMessage])
      speakText(fallbackMessage.text)
    }
  }

  // Start/stop voice listening
  const toggleVoiceListening = () => {
    if (!recognitionRef.current) {
      initializeSpeechRecognition()
      return
    }
    
    if (isListening) {
      recognitionRef.current.stop()
      setIsListening(false)
    } else {
      try {
        recognitionRef.current.start()
        setIsListening(true)
      } catch (e) {
        console.log('Recognition already running')
      }
    }
  }

  // Setup video streams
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

  // Auto-scroll chat
  useEffect(() => {
    if (chatContainerRef.current) {
      chatContainerRef.current.scrollTop = chatContainerRef.current.scrollHeight
    }
  }, [chatMessages])

  // Play greeting when connected
  useEffect(() => {
    if (isConnected && !hasGreeted) {
      setTimeout(() => {
        playWelcomeGreeting()
      }, 2000)
    }
  }, [isConnected, hasGreeted, playWelcomeGreeting])

  // Auto-start voice listening when connected
  useEffect(() => {
    if (isConnected && hasGreeted && voiceEnabled && recognitionRef.current && !isListening) {
      // Start listening 2 seconds after greeting
      setTimeout(() => {
        try {
          recognitionRef.current.start()
          setIsListening(true)
        } catch (e) {
          console.log('Recognition already started or not available')
        }
      }, 2000)
    }
  }, [isConnected, hasGreeted, voiceEnabled])

  const initializeCall = async () => {
    try {
      setIsConnecting(true)
      setError(null)

      await startLocalMedia()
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
    
    // Cancel any ongoing speech
    if (speechSynthesisRef.current) {
      window.speechSynthesis.cancel()
    }
    
    await endCall()
    onEnd(recordingBlob)
  }

  const showTypingIndicator = () => {
    setIsCompanionTyping(true)
    if (typingTimeoutRef.current) {
      clearTimeout(typingTimeoutRef.current)
    }
    
    typingTimeoutRef.current = setTimeout(() => {
      setIsCompanionTyping(false)
    }, 3000)
  }

  const handleSendMessage = async () => {
    if (!newMessage.trim()) return

    const userMessage: ChatMessage = {
      from: 'user',
      text: newMessage.trim(),
      timestamp: new Date().toISOString(),
      messageId: `user-${Date.now()}`
    }
    
    setChatMessages(prev => [...prev, userMessage])
    const messageText = newMessage.trim()
    setNewMessage('')
    
    // Show typing indicator
    showTypingIndicator()
    
    try {
  const baseUrl = process.env.NEXT_PUBLIC_API_URL || (process.env.NODE_ENV === 'development' ? 'http://localhost:8001' : '')
  const response = await fetch(`${baseUrl}/api/chat/message`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          room_id: roomId,
          user_id: userId,
          message: messageText,
          companion_id: companion.id
        })
      })
      
      if (!response.ok) {
        throw new Error('Network response was not ok')
      }
      
      const data = await response.json()
      
      setIsCompanionTyping(false)
      
      if (data.response) {
        const aiMessage: ChatMessage = {
          from: 'companion',
          text: data.response,
          timestamp: new Date().toISOString(),
          messageId: `ai-${Date.now()}`
        }
        
        setChatMessages(prev => [...prev, aiMessage])
        
        // Speak the AI response
        setTimeout(() => {
          speakText(data.response)
        }, 500)
      }
    } catch (error) {
      console.error('Error sending message:', error)
      setIsCompanionTyping(false)
      
      // Fallback response
      const fallbackMessage: ChatMessage = {
        from: 'companion',
        text: "I'm having trouble connecting right now. Could you please try again?",
        timestamp: new Date().toISOString(),
        messageId: `fallback-${Date.now()}`
      }
      setChatMessages(prev => [...prev, fallbackMessage])
    }
  }

  const toggleVoice = () => {
    setVoiceEnabled(!voiceEnabled)
    if (!voiceEnabled) {
      window.speechSynthesis.cancel()
      setIsSpeaking(false)
    }
  }

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
  }

  if (error) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-75 flex items-center justify-center z-50">
        <div className="bg-white rounded-2xl p-8 max-w-md mx-4 shadow-2xl">
          <div className="text-center">
            <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <X className="w-8 h-8 text-red-600" />
            </div>
            <h3 className="text-xl font-bold text-gray-900 mb-2">Connection Failed</h3>
            <p className="text-gray-600 mb-6">{error}</p>
            <button
              onClick={() => onEnd()}
              className="bg-red-600 hover:bg-red-700 text-white px-8 py-3 rounded-xl font-semibold transition-colors"
            >
              Close Call
            </button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="fixed inset-0 bg-gradient-to-br from-gray-900 via-black to-gray-800 z-50 flex flex-col">
      {/* Header */}
      <div className="bg-gradient-to-r from-gray-800 to-gray-900 text-white p-4 flex items-center justify-between shadow-lg border-b border-gray-700">
        <div className="flex items-center gap-4">
          <div className="relative">
            <img
              src={companion.avatar_url}
              alt={companion.name}
              className="w-12 h-12 rounded-full border-2 border-green-400 shadow-lg"
            />
            {isConnected && (
              <div className="absolute -bottom-1 -right-1 w-4 h-4 bg-green-500 rounded-full border-2 border-gray-800 animate-pulse"></div>
            )}
          </div>
          <div>
            <h2 className="font-bold text-lg">{companion.name}</h2>
            <div className="flex items-center gap-2 text-sm text-gray-300">
              <span>
                {isConnecting ? 'Connecting...' : isConnected ? formatDuration(callDuration) : 'Ready to Connect'}
              </span>
              {isSpeaking && (
                <div className="flex items-center gap-1">
                  <Volume2 className="w-4 h-4 text-green-400" />
                  <span className="text-green-400">Speaking</span>
                </div>
              )}
            </div>
          </div>
        </div>
        
        <div className="flex items-center gap-2">
          <button
            onClick={toggleVoice}
            className={`p-2 rounded-lg transition-colors ${
              voiceEnabled ? 'bg-green-600 hover:bg-green-700' : 'bg-gray-600 hover:bg-gray-700'
            }`}
            title={voiceEnabled ? 'Disable voice' : 'Enable voice'}
          >
            {voiceEnabled ? <Volume2 className="w-5 h-5" /> : <VolumeX className="w-5 h-5" />}
          </button>
          <button
            onClick={() => setShowChat(!showChat)}
            className={`p-2 rounded-lg transition-colors ${
              showChat ? 'bg-blue-600 hover:bg-blue-700' : 'bg-gray-600 hover:bg-gray-700'
            }`}
            title="Toggle chat"
          >
            <MessageCircle className="w-5 h-5" />
          </button>
          <button
            onClick={() => setIsFullscreen(!isFullscreen)}
            className="p-2 hover:bg-gray-700 rounded-lg transition-colors"
            title="Toggle fullscreen"
          >
            <Maximize2 className="w-5 h-5" />
          </button>
          <button
            onClick={handleEndCall}
            className="p-2 hover:bg-red-600 rounded-lg transition-colors"
            title="End call"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
      </div>

      {/* Video Container */}
      <div className="flex-1 relative overflow-hidden">
        {/* Remote Video/Avatar */}
        <div className="absolute inset-0">
          {remoteStream ? (
            <video
              ref={remoteVideoRef}
              autoPlay
              playsInline
              className="w-full h-full object-cover"
            />
          ) : (
            <div className="w-full h-full bg-gradient-to-br from-gray-800 via-gray-900 to-black flex items-center justify-center">
              <div className="text-center text-white">
                <div className="relative mb-6">
                  <img
                    src={companion.avatar_url}
                    alt={companion.name}
                    className="w-40 h-40 rounded-full mx-auto shadow-2xl border-4 border-gradient-to-r from-blue-400 to-purple-500"
                  />
                  {isSpeaking && (
                    <div className="absolute inset-0 rounded-full border-4 border-green-400 animate-ping"></div>
                  )}
                </div>
                <h3 className="text-2xl font-bold mb-2">{companion.name}</h3>
                <p className="text-lg text-gray-400 mb-4">{companion.description}</p>
                <div className="flex items-center justify-center gap-4 text-sm">
                  {isConnecting && (
                    <div className="flex items-center gap-2">
                      <div className="w-3 h-3 bg-yellow-500 rounded-full animate-pulse"></div>
                      <span className="text-yellow-400">Initializing...</span>
                    </div>
                  )}
                  {isConnected && (
                    <div className="flex items-center gap-2">
                      <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
                      <span className="text-green-400">Connected & Ready</span>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Local Video */}
        {localStream && (
          <div className="absolute top-4 right-4 w-56 h-42 bg-gray-900 rounded-xl overflow-hidden shadow-2xl border border-gray-600">
            <video
              ref={localVideoRef}
              autoPlay
              playsInline
              muted
              className="w-full h-full object-cover"
            />
          </div>
        )}

        {/* Enhanced Call Controls */}
        <div className="absolute bottom-8 left-1/2 transform -translate-x-1/2">
          <div className="bg-black bg-opacity-50 backdrop-blur-lg rounded-2xl p-4 flex gap-4 shadow-2xl border border-gray-600">
            <button
              onClick={() => toggleMic(!isMuted)}
              className={`p-4 rounded-xl transition-all transform hover:scale-105 ${
                isMuted 
                  ? 'bg-red-600 hover:bg-red-700 text-white shadow-lg shadow-red-500/30' 
                  : 'bg-green-600 hover:bg-green-700 text-white shadow-lg shadow-green-500/30'
              }`}
              title={isMuted ? 'Unmute' : 'Mute'}
            >
              {isMuted ? <MicOff className="w-6 h-6" /> : <Mic className="w-6 h-6" />}
            </button>
            
            <button
              onClick={() => toggleCamera(!isVideoEnabled)}
              className={`p-4 rounded-xl transition-all transform hover:scale-105 ${
                isVideoEnabled 
                  ? 'bg-blue-600 hover:bg-blue-700 text-white shadow-lg shadow-blue-500/30' 
                  : 'bg-gray-600 hover:bg-gray-700 text-white shadow-lg shadow-gray-500/30'
              }`}
              title={isVideoEnabled ? 'Turn off camera' : 'Turn on camera'}
            >
              {isVideoEnabled ? <Video className="w-6 h-6" /> : <VideoOff className="w-6 h-6" />}
            </button>

            <button
              onClick={toggleVoiceListening}
              className={`p-4 rounded-xl transition-all transform hover:scale-105 relative ${
                isListening 
                  ? 'bg-gradient-to-r from-green-500 to-emerald-500 hover:from-green-600 hover:to-emerald-600 text-white shadow-lg shadow-green-500/50 animate-pulse' 
                  : 'bg-purple-600 hover:bg-purple-700 text-white shadow-lg shadow-purple-500/30'
              }`}
              title={isListening ? 'Stop listening' : 'Start voice chat'}
            >
              <Mic className={`w-6 h-6 ${isListening ? 'animate-bounce' : ''}`} />
              {isListening && (
                <span className="absolute -top-1 -right-1 w-3 h-3 bg-red-500 rounded-full animate-ping"></span>
              )}
            </button>

            <button
              onClick={toggleVoice}
              className={`p-4 rounded-xl transition-all transform hover:scale-105 ${
                voiceEnabled 
                  ? 'bg-indigo-600 hover:bg-indigo-700 text-white shadow-lg shadow-indigo-500/30' 
                  : 'bg-gray-600 hover:bg-gray-700 text-white shadow-lg shadow-gray-500/30'
              }`}
              title={voiceEnabled ? 'Disable voice output' : 'Enable voice output'}
            >
              {voiceEnabled ? <Volume2 className="w-6 h-6" /> : <VolumeX className="w-6 h-6" />}
            </button>

            <button
              onClick={() => setShowChat(!showChat)}
              className={`p-4 rounded-xl transition-all transform hover:scale-105 ${
                showChat 
                  ? 'bg-yellow-600 hover:bg-yellow-700 text-white shadow-lg shadow-yellow-500/30' 
                  : 'bg-gray-600 hover:bg-gray-700 text-white shadow-lg shadow-gray-500/30'
              }`}
              title={showChat ? 'Hide chat' : 'Show chat'}
            >
              <MessageCircle className="w-6 h-6" />
            </button>
            
            <button
              onClick={isRecording ? stopRecording : startRecording}
              className={`p-4 rounded-xl transition-all transform hover:scale-105 ${
                isRecording 
                  ? 'bg-pink-600 hover:bg-pink-700 text-white shadow-lg shadow-pink-500/30' 
                  : 'bg-gray-600 hover:bg-gray-700 text-white shadow-lg shadow-gray-500/30'
              }`}
              title={isRecording ? 'Stop recording' : 'Start recording'}
            >
              <div className={`w-4 h-4 rounded-full ${isRecording ? 'bg-white animate-pulse' : 'bg-red-500'}`} />
            </button>
            
            <button
              onClick={handleEndCall}
              className="p-4 rounded-xl bg-red-600 hover:bg-red-700 text-white transition-all transform hover:scale-105 shadow-lg shadow-red-500/30"
              title="End call"
            >
              <PhoneOff className="w-6 h-6" />
            </button>
          </div>
        </div>

        {/* Voice Transcript Indicator */}
        {isListening && transcript && (
          <div className="absolute bottom-32 left-1/2 transform -translate-x-1/2 bg-black bg-opacity-70 backdrop-blur-lg rounded-xl px-6 py-3 text-white border border-green-500 shadow-lg shadow-green-500/30 max-w-xl">
            <div className="flex items-center gap-3">
              <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
              <p className="text-sm">Listening: <span className="font-semibold">{transcript}</span></p>
            </div>
          </div>
        )}

        {/* Call Info Overlay */}
        <div className="absolute top-4 left-4 bg-black bg-opacity-50 backdrop-blur-lg rounded-xl px-4 py-3 text-white border border-white border-opacity-20">
          <div className="flex flex-col gap-2">
            <div className="flex items-center gap-3">
              <div className="w-2 h-2 bg-red-500 rounded-full animate-pulse"></div>
              <span className="font-mono text-sm">{formatDuration(callDuration)}</span>
              {isRecording && (
                <span className="text-xs bg-red-500 px-2 py-1 rounded-full">REC</span>
              )}
            </div>
            {isListening && (
              <div className="flex items-center gap-2 text-xs text-green-400">
                <Mic className="w-3 h-3 animate-pulse" />
                <span>Voice Active</span>
              </div>
            )}
            {isSpeaking && (
              <div className="flex items-center gap-2 text-xs text-blue-400">
                <Volume2 className="w-3 h-3 animate-pulse" />
                <span>{companion.name} Speaking</span>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Enhanced Chat Panel */}
      {showChat && (
        <div className="absolute right-0 top-0 h-full w-96 bg-white bg-opacity-95 backdrop-blur-lg border-l border-gray-300 flex flex-col shadow-2xl">
          <div className="p-6 border-b border-gray-200 bg-gradient-to-r from-blue-50 to-purple-50">
            <div className="flex items-center gap-3">
              <img
                src={companion.avatar_url}
                alt={companion.name}
                className="w-10 h-10 rounded-full shadow-lg"
              />
              <div>
                <h3 className="font-bold text-gray-900">Chat with {companion.name}</h3>
                <p className="text-sm text-gray-600">AI-powered conversation</p>
              </div>
            </div>
          </div>
          
          <div
            ref={chatContainerRef}
            className="flex-1 overflow-y-auto p-4 space-y-4 bg-gradient-to-b from-gray-50 to-white"
          >
            {chatMessages.map((message, index) => (
              <div
                key={message.messageId || index}
                className={`flex ${message.from === 'user' ? 'justify-end' : 'justify-start'} animate-fadeIn`}
              >
                {message.from === 'companion' && (
                  <img
                    src={companion.avatar_url}
                    alt={companion.name}
                    className="w-8 h-8 rounded-full mr-3 mt-1 shadow-md"
                  />
                )}
                <div
                  className={`max-w-xs px-4 py-3 rounded-2xl shadow-lg ${
                    message.from === 'user'
                      ? 'bg-gradient-to-r from-blue-500 to-blue-600 text-white'
                      : 'bg-gradient-to-r from-green-100 to-green-200 text-gray-800 border border-green-300'
                  }`}
                >
                  {message.from === 'companion' && (
                    <p className="text-xs font-semibold text-green-700 mb-1">
                      {companion.name}
                    </p>
                  )}
                  <p className="text-sm leading-relaxed">{message.text}</p>
                  <p className="text-xs opacity-70 mt-2">
                    {new Date(message.timestamp).toLocaleTimeString()}
                  </p>
                </div>
              </div>
            ))}
            
            {isCompanionTyping && (
              <div className="flex justify-start animate-fadeIn">
                <img
                  src={companion.avatar_url}
                  alt={companion.name}
                  className="w-8 h-8 rounded-full mr-3 mt-1 shadow-md"
                />
                <div className="bg-gray-200 px-4 py-3 rounded-2xl shadow-lg">
                  <div className="flex items-center space-x-2">
                    <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce"></div>
                    <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                    <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                  </div>
                </div>
              </div>
            )}
          </div>
          
          <div className="p-4 border-t border-gray-200 bg-white">
            <div className="flex gap-3">
              <input
                type="text"
                value={newMessage}
                onChange={(e) => setNewMessage(e.target.value)}
                onKeyPress={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault()
                    handleSendMessage()
                  }
                }}
                placeholder={`Type your message to ${companion.name}...`}
                className="flex-1 px-4 py-3 border-2 border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all bg-white text-gray-900 placeholder-gray-500 font-normal"
                style={{ color: '#111827', backgroundColor: '#ffffff' }}
                autoComplete="off"
                autoFocus
                spellCheck="true"
              />
              <button
                onClick={handleSendMessage}
                disabled={!newMessage.trim()}
                className="bg-gradient-to-r from-blue-500 to-blue-600 hover:from-blue-600 hover:to-blue-700 disabled:from-gray-400 disabled:to-gray-500 text-white px-6 py-3 rounded-xl font-semibold transition-all transform hover:scale-105 disabled:transform-none disabled:cursor-not-allowed shadow-lg disabled:opacity-50"
              >
                <Send className="w-5 h-5" />
              </button>
            </div>
            <p className="text-xs text-gray-500 mt-2 text-center">
              Press Enter to send • Powered by Gemini AI • {new Date().toLocaleDateString()}
            </p>
          </div>
        </div>
      )}

      {/* Audio element for sound effects */}
      <audio ref={audioRef} />
    </div>
  )
}

// Custom CSS for animations (add to your global styles)
const styles = `
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.animate-fadeIn {
  animation: fadeIn 0.3s ease-out;
}
`