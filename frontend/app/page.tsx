'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { Video, Users, MessageCircle, MessageSquare, AlertCircle } from 'lucide-react'

interface Companion {
  id: string
  name: string
  avatar_url: string
  voice_id: string
  description: string
}

export default function Home() {
  const [companions, setCompanions] = useState<Companion[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [apiUrl, setApiUrl] = useState<string>('')
  const router = useRouter()

  useEffect(() => {
    fetchCompanions()
  }, [])

  const fetchCompanions = async () => {
    try {
      setLoading(true)
      setError(null)
      
      // Get API URL with fallback
  // Use NEXT_PUBLIC_API_URL; only fall back to localhost in development
  const baseUrl = process.env.NEXT_PUBLIC_API_URL || (process.env.NODE_ENV === 'development' ? 'http://localhost:8001' : '')
      setApiUrl(baseUrl)
      
      console.log('Fetching companions from:', `${baseUrl}/api/companions`)
      
      const response = await fetch(`${baseUrl}/api/companions`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
        cache: 'no-cache'
      })
      
      console.log('Response status:', response.status)
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }
      
      const data = await response.json()
      console.log('Fetched companions:', data)
      
      if (Array.isArray(data) && data.length > 0) {
        setCompanions(data)
        setError(null)
      } else {
        throw new Error('No companions data received')
      }
    } catch (error) {
      console.error('Error fetching companions:', error)
      setError(error instanceof Error ? error.message : 'Failed to fetch companions')
      setCompanions([])
    } finally {
      setLoading(false)
    }
  }

  const startCall = (companion: Companion) => {
    const userId = `user_${Date.now()}`
    router.push(`/call?companion=${companion.id}&user=${userId}`)
  }

  const startChat = (companion: Companion) => {
    router.push(`/chat?companion=${companion.id}`)
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading companions...</p>
          <p className="mt-2 text-sm text-gray-500">API: {apiUrl || 'Loading...'}</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <div className="max-w-md w-full bg-white rounded-lg shadow-lg p-8">
          <div className="flex items-center gap-3 text-red-600 mb-4">
            <AlertCircle className="w-8 h-8" />
            <h2 className="text-xl font-semibold">Connection Error</h2>
          </div>
          <p className="text-gray-600 mb-4">{error}</p>
          <div className="bg-gray-50 p-4 rounded mb-4">
            <p className="text-sm text-gray-500 mb-2">API URL:</p>
            <p className="text-sm font-mono text-gray-700 break-all">{apiUrl}</p>
          </div>
          <button
            onClick={fetchCompanions}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 px-4 rounded-lg transition-colors duration-200"
          >
            Retry Connection
          </button>
          <div className="mt-4 p-4 bg-yellow-50 border border-yellow-200 rounded">
            <p className="text-sm text-yellow-800">
              <strong>Troubleshooting:</strong>
            </p>
            <ul className="text-sm text-yellow-700 mt-2 space-y-1 list-disc list-inside">
              <li>Make sure the backend server is running on port 8001</li>
              <li>Check if NEXT_PUBLIC_API_URL is set correctly</li>
              <li>Verify CORS settings in the backend</li>
            </ul>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-900 via-purple-900 to-blue-900">
      {/* Header */}
      <div className="bg-black bg-opacity-30 backdrop-blur-lg border-b border-white border-opacity-10">
        <div className="container mx-auto px-4 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-purple-500 rounded-xl flex items-center justify-center">
                <Video className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-white">AI Companion Studio</h1>
                <p className="text-sm text-gray-300">Powered by Google Gemini AI</p>
              </div>
            </div>
            <div className="hidden md:flex items-center gap-6">
              <div className="flex items-center gap-2 text-white">
                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                <span className="text-sm">Live</span>
              </div>
              <div className="text-white text-sm">
                {companions.length} Companions Available
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-12">
        {/* Hero Section */}
        <div className="text-center mb-16">
          <h2 className="text-5xl font-bold text-white mb-6 bg-clip-text text-transparent bg-gradient-to-r from-blue-400 via-purple-400 to-pink-400">
            Experience the Future of AI Interaction
          </h2>
          <p className="text-xl text-gray-300 mb-8 max-w-3xl mx-auto">
            Connect with intelligent AI companions through real-time video calls and chat. 
            Powered by advanced Gemini AI for natural, engaging conversations.
          </p>
          
          <div className="flex flex-wrap justify-center gap-8 mb-12">
            <div className="flex items-center gap-3 bg-white bg-opacity-10 backdrop-blur-lg px-6 py-3 rounded-full border border-white border-opacity-20">
              <Video className="w-5 h-5 text-blue-400" />
              <span className="text-white font-medium">HD Video Calls</span>
            </div>
            <div className="flex items-center gap-3 bg-white bg-opacity-10 backdrop-blur-lg px-6 py-3 rounded-full border border-white border-opacity-20">
              <MessageCircle className="w-5 h-5 text-green-400" />
              <span className="text-white font-medium">Smart Chat</span>
            </div>
            <div className="flex items-center gap-3 bg-white bg-opacity-10 backdrop-blur-lg px-6 py-3 rounded-full border border-white border-opacity-20">
              <Users className="w-5 h-5 text-purple-400" />
              <span className="text-white font-medium">Multiple Personalities</span>
            </div>
          </div>
        </div>

        {/* Companions Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8 max-w-7xl mx-auto">
          {companions.map((companion) => (
            <div
              key={companion.id}
              className="group relative bg-white bg-opacity-10 backdrop-blur-lg rounded-2xl shadow-2xl hover:shadow-purple-500/20 transition-all duration-300 transform hover:-translate-y-2 hover:scale-105 border border-white border-opacity-20 overflow-hidden"
            >
              {/* Gradient Overlay */}
              <div className="absolute inset-0 bg-gradient-to-br from-blue-500/20 via-purple-500/20 to-pink-500/20 opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
              
              <div className="relative p-8">
                <div className="flex flex-col items-center text-center">
                  {/* Avatar with Status */}
                  <div className="relative mb-6">
                    <div className="absolute inset-0 bg-gradient-to-r from-blue-500 to-purple-500 rounded-full blur-xl opacity-50 group-hover:opacity-75 transition-opacity"></div>
                    <img
                      src={companion.avatar_url}
                      alt={companion.name}
                      className="relative w-32 h-32 rounded-full object-cover border-4 border-white shadow-2xl"
                    />
                    <div className="absolute -bottom-2 -right-2 w-10 h-10 bg-green-500 rounded-full border-4 border-white flex items-center justify-center shadow-lg">
                      <div className="w-3 h-3 bg-white rounded-full animate-pulse"></div>
                    </div>
                  </div>
                  
                  <h3 className="text-2xl font-bold text-white mb-3">
                    {companion.name}
                  </h3>
                  
                  <p className="text-gray-300 mb-6 text-sm leading-relaxed">
                    {companion.description}
                  </p>
                  
                  {/* Action Buttons */}
                  <div className="w-full space-y-3">
                    <button
                      onClick={() => startCall(companion)}
                      className="w-full bg-gradient-to-r from-blue-500 to-blue-600 hover:from-blue-600 hover:to-blue-700 text-white font-bold py-4 px-6 rounded-xl transition-all duration-200 flex items-center justify-center gap-3 shadow-lg hover:shadow-blue-500/50 transform hover:scale-105"
                    >
                      <Video className="w-5 h-5" />
                      <span>Start Video Call</span>
                    </button>
                    <button
                      onClick={() => startChat(companion)}
                      className="w-full bg-gradient-to-r from-green-500 to-green-600 hover:from-green-600 hover:to-green-700 text-white font-bold py-4 px-6 rounded-xl transition-all duration-200 flex items-center justify-center gap-3 shadow-lg hover:shadow-green-500/50 transform hover:scale-105"
                    >
                      <MessageSquare className="w-5 h-5" />
                      <span>Start Chat</span>
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>

        {companions.length === 0 && !loading && (
          <div className="text-center py-12">
            <p className="text-gray-500 text-lg">No companions available at the moment.</p>
          </div>
        )}
      </div>
    </div>
  )
}



