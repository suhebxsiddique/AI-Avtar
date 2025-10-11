'use client'

import { useState, useEffect, useRef } from 'react'
import { ArrowLeft, Send, Bot, User, Volume2, VolumeX } from 'lucide-react'
import { useRouter } from 'next/navigation'
import { useVoice } from '@/hooks/useVoice'

interface Companion {
  id: string
  name: string
  avatar_url: string
  voice_id: string
  description: string
}

interface ChatMessage {
  from: 'user' | 'companion'
  text: string
  timestamp: string
  isTyping?: boolean
}

export default function ChatPage() {
  const [companions, setCompanions] = useState<Companion[]>([])
  const [selectedCompanion, setSelectedCompanion] = useState<Companion | null>(null)
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [newMessage, setNewMessage] = useState('')
  const [loading, setLoading] = useState(true)
  const [sending, setSending] = useState(false)
  const [voiceEnabled, setVoiceEnabled] = useState(true)
  const chatContainerRef = useRef<HTMLDivElement>(null)
  const router = useRouter()
  
  const { speak, checkSupport } = useVoice()

  useEffect(() => {
    fetchCompanions()
    checkSupport() // Check voice support
  }, [])

  useEffect(() => {
    if (chatContainerRef.current) {
      chatContainerRef.current.scrollTop = chatContainerRef.current.scrollHeight
    }
  }, [messages])

  const fetchCompanions = async () => {
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/companions`)
      const data = await response.json()
      setCompanions(data)
    } catch (error) {
      console.error('Error fetching companions:', error)
    } finally {
      setLoading(false)
    }
  }

  const selectCompanion = async (companion: Companion) => {
    setSelectedCompanion(companion)
    setMessages([])
    
    // Get initial greeting
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/ai/greeting/${companion.id}?call_type=chat`)
      const data = await response.json()
      
      if (data.greeting) {
        const greetingMessage = {
          from: 'companion' as const,
          text: data.greeting,
          timestamp: new Date().toISOString()
        }
        setMessages([greetingMessage])
        
        // Speak the greeting if voice is enabled
        if (voiceEnabled) {
          speak(data.greeting, companion.id)
        }
      }
    } catch (error) {
      console.error('Error getting greeting:', error)
      const greetingMessage = {
        from: 'companion' as const,
        text: `Hello! I'm ${companion.name}. How can I help you today?`,
        timestamp: new Date().toISOString()
      }
      setMessages([greetingMessage])
    }
  }

  const sendMessage = async () => {
    if (!newMessage.trim() || !selectedCompanion || sending) return

    const userMessage = {
      from: 'user' as const,
      text: newMessage.trim(),
      timestamp: new Date().toISOString()
    }

    setMessages(prev => [...prev, userMessage])
    setNewMessage('')
    setSending(true)

    // Show typing indicator
    const typingMessage = {
      from: 'companion' as const,
      text: '...',
      timestamp: new Date().toISOString(),
      isTyping: true
    }
    setMessages(prev => [...prev, typingMessage])

    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/chat/messages`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          room_id: `chat_${selectedCompanion.id}_${Date.now()}`,
          from_user: 'user',
          text: userMessage.text,
          timestamp: userMessage.timestamp,
          companion_id: selectedCompanion.id
        })
      })

      const data = await response.json()

      // Remove typing indicator
      setMessages(prev => prev.filter(msg => !msg.isTyping))

      // Add AI response
      if (data.ai_response) {
        const aiMessage = {
          from: 'companion' as const,
          text: data.ai_response,
          timestamp: new Date().toISOString()
        }
        setMessages(prev => [...prev, aiMessage])
        
        // Speak the AI response if voice is enabled
        if (voiceEnabled) {
          speak(data.ai_response, selectedCompanion.id)
        }
      }
    } catch (error) {
      console.error('Error sending message:', error)
      // Remove typing indicator
      setMessages(prev => prev.filter(msg => !msg.isTyping))
      
      // Add error message
      const errorMessage = {
        from: 'companion' as const,
        text: "I'm having trouble processing that right now. Could you try again?",
        timestamp: new Date().toISOString()
      }
      setMessages(prev => [...prev, errorMessage])
    } finally {
      setSending(false)
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading companions...</p>
        </div>
      </div>
    )
  }

  if (!selectedCompanion) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
        <div className="container mx-auto px-4 py-8">
          <div className="flex items-center gap-4 mb-8">
            <button
              onClick={() => router.push('/')}
              className="p-2 hover:bg-white rounded-lg transition-colors"
            >
              <ArrowLeft className="w-6 h-6" />
            </button>
            <h1 className="text-3xl font-bold text-gray-900">AI Chat</h1>
          </div>

          <div className="text-center mb-8">
            <h2 className="text-2xl font-semibold text-gray-800 mb-4">
              Choose Your AI Companion
            </h2>
            <p className="text-gray-600">
              Select a companion to start chatting with AI
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 max-w-4xl mx-auto">
            {companions.map((companion) => (
              <div
                key={companion.id}
                onClick={() => selectCompanion(companion)}
                className="bg-white rounded-xl shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-2 cursor-pointer"
              >
                <div className="p-6">
                  <div className="flex flex-col items-center text-center">
                    <div className="relative mb-4">
                      <img
                        src={companion.avatar_url}
                        alt={companion.name}
                        className="w-20 h-20 rounded-full object-cover border-4 border-blue-100"
                      />
                      <div className="absolute -bottom-2 -right-2 w-6 h-6 bg-green-500 rounded-full border-2 border-white flex items-center justify-center">
                        <Bot className="w-3 h-3 text-white" />
                      </div>
                    </div>
                    
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">
                      {companion.name}
                    </h3>
                    
                    <p className="text-gray-600 text-sm mb-4">
                      {companion.description}
                    </p>
                    
                    <div className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded-lg transition-colors duration-200 text-center">
                      Start Chat
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex flex-col">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center gap-4">
            <button
              onClick={() => setSelectedCompanion(null)}
              className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
            >
              <ArrowLeft className="w-5 h-5" />
            </button>
            
            <div className="flex items-center gap-3">
              <img
                src={selectedCompanion.avatar_url}
                alt={selectedCompanion.name}
                className="w-10 h-10 rounded-full"
              />
              <div>
                <h1 className="font-semibold text-gray-900">{selectedCompanion.name}</h1>
                <p className="text-sm text-gray-500">AI Companion</p>
              </div>
            </div>
            
            <button
              onClick={() => setVoiceEnabled(!voiceEnabled)}
              className={`p-2 rounded-lg transition-colors ${
                voiceEnabled ? 'bg-green-600 hover:bg-green-700 text-white' : 'bg-gray-200 hover:bg-gray-300 text-gray-600'
              }`}
              title={voiceEnabled ? 'Disable voice' : 'Enable voice'}
            >
              {voiceEnabled ? <Volume2 className="w-5 h-5" /> : <VolumeX className="w-5 h-5" />}
            </button>
          </div>
        </div>
      </div>

      {/* Chat Messages */}
      <div
        ref={chatContainerRef}
        className="flex-1 overflow-y-auto p-4 space-y-4"
      >
        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex ${message.from === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div className={`flex items-start gap-3 max-w-xs lg:max-w-md`}>
              {message.from === 'companion' && (
                <div className="flex-shrink-0">
                  <img
                    src={selectedCompanion.avatar_url}
                    alt={selectedCompanion.name}
                    className="w-8 h-8 rounded-full"
                  />
                </div>
              )}
              
              <div
                className={`px-4 py-2 rounded-lg ${
                  message.from === 'user'
                    ? 'bg-blue-600 text-white'
                    : 'bg-white text-gray-900 border border-gray-200'
                }`}
              >
                {message.isTyping ? (
                  <div className="flex items-center space-x-1">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                  </div>
                ) : (
                  <p className="text-sm">{message.text}</p>
                )}
                <p className={`text-xs mt-1 ${
                  message.from === 'user' ? 'text-blue-100' : 'text-gray-500'
                }`}>
                  {new Date(message.timestamp).toLocaleTimeString()}
                </p>
              </div>
              
              {message.from === 'user' && (
                <div className="flex-shrink-0">
                  <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center">
                    <User className="w-4 h-4 text-white" />
                  </div>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      {/* Message Input */}
      <div className="bg-white border-t p-4">
        <div className="container mx-auto">
          <div className="flex gap-3">
            <input
              type="text"
              value={newMessage}
              onChange={(e) => setNewMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder={`Message ${selectedCompanion.name}...`}
              className="flex-1 px-4 py-3 border-2 border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white text-gray-900 placeholder-gray-500 font-normal"
              style={{ color: '#111827', backgroundColor: '#ffffff' }}
              disabled={sending}
              autoComplete="off"
              spellCheck="true"
            />
            <button
              onClick={sendMessage}
              disabled={!newMessage.trim() || sending}
              className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white px-6 py-3 rounded-lg transition-colors flex items-center gap-2"
            >
              <Send className="w-4 h-4" />
            </button>
          </div>
          <p className="text-xs text-gray-500 mt-2 text-center">
            Press Enter to send • Current date: {new Date().toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
          </p>
        </div>
      </div>
    </div>
  )
}
