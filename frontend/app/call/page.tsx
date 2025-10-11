'use client'

import { useState, useEffect } from 'react'
import { useSearchParams, useRouter } from 'next/navigation'
import EnhancedVideoCallModal from '@/components/EnhancedVideoCallModal'

interface Companion {
  id: string
  name: string
  avatar_url: string
  voice_id: string
  description: string
}

export default function CallPage() {
  const searchParams = useSearchParams()
  const router = useRouter()
  const [companion, setCompanion] = useState<Companion | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const companionId = searchParams.get('companion')
  const userId = searchParams.get('user')
  const roomId = `room_${Date.now()}`

  useEffect(() => {
    if (!companionId || !userId) {
      setError('Missing required parameters')
      setLoading(false)
      return
    }

    fetchCompanion()
  }, [companionId])

  const fetchCompanion = async () => {
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/companions`)
      const companions = await response.json()
      const selectedCompanion = companions.find((c: Companion) => c.id === companionId)
      
      if (selectedCompanion) {
        setCompanion(selectedCompanion)
      } else {
        setError('Companion not found')
      }
    } catch (err) {
      console.error('Error fetching companion:', err)
      setError('Failed to load companion data')
    } finally {
      setLoading(false)
    }
  }

  const handleCallEnd = (recordingBlob?: Blob) => {
    if (recordingBlob) {
      console.log('Call recorded:', recordingBlob)
      // Here you could upload the recording to your backend
    }
    router.push('/')
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-black flex items-center justify-center">
        <div className="text-center text-white">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-white mx-auto mb-4"></div>
          <p>Loading call...</p>
        </div>
      </div>
    )
  }

  if (error || !companion) {
    return (
      <div className="min-h-screen bg-black flex items-center justify-center">
        <div className="text-center text-white">
          <h2 className="text-2xl font-bold mb-4">Call Error</h2>
          <p className="mb-6">{error || 'Companion not found'}</p>
          <button
            onClick={() => router.push('/')}
            className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg"
          >
            Return Home
          </button>
        </div>
      </div>
    )
  }

  return (
    <EnhancedVideoCallModal
      roomId={roomId}
      userId={userId!}
      companion={companion}
      onEnd={handleCallEnd}
      captions={false}
    />
  )
}


