'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { Video, Users, MessageCircle } from 'lucide-react'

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
  const router = useRouter()

  useEffect(() => {
    fetchCompanions()
  }, [])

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

  const startCall = (companion: Companion) => {
    const userId = `user_${Date.now()}`
    router.push(`/call?companion=${companion.id}&user=${userId}`)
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

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            AI Companion Video Calls
          </h1>
          <p className="text-xl text-gray-600 mb-8">
            Choose your AI companion and start a real-time video conversation
          </p>
          
          <div className="flex justify-center gap-8 mb-12">
            <div className="flex items-center gap-2 text-gray-600">
              <Video className="w-5 h-5" />
              <span>Real-time Video</span>
            </div>
            <div className="flex items-center gap-2 text-gray-600">
              <Users className="w-5 h-5" />
              <span>AI Companions</span>
            </div>
            <div className="flex items-center gap-2 text-gray-600">
              <MessageCircle className="w-5 h-5" />
              <span>Live Chat</span>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8 max-w-6xl mx-auto">
          {companions.map((companion) => (
            <div
              key={companion.id}
              className="bg-white rounded-xl shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-2"
            >
              <div className="p-6">
                <div className="flex flex-col items-center text-center">
                  <div className="relative mb-4">
                    <img
                      src={companion.avatar_url}
                      alt={companion.name}
                      className="w-24 h-24 rounded-full object-cover border-4 border-blue-100"
                    />
                    <div className="absolute -bottom-2 -right-2 w-8 h-8 bg-green-500 rounded-full border-4 border-white flex items-center justify-center">
                      <div className="w-3 h-3 bg-white rounded-full"></div>
                    </div>
                  </div>
                  
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">
                    {companion.name}
                  </h3>
                  
                  <p className="text-gray-600 mb-6 text-sm">
                    {companion.description}
                  </p>
                  
                  <button
                    onClick={() => startCall(companion)}
                    className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 px-6 rounded-lg transition-colors duration-200 flex items-center justify-center gap-2"
                  >
                    <Video className="w-5 h-5" />
                    Start Video Call
                  </button>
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


