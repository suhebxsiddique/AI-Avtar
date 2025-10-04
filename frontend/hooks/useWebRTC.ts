import { useState, useRef, useCallback, useEffect } from 'react'

interface WebRTCConfig {
  ice_servers: Array<{
    urls: string[]
    username?: string
    credential?: string
  }>
}

interface UseWebRTCReturn {
  localStream: MediaStream | null
  remoteStream: MediaStream | null
  isConnected: boolean
  isMuted: boolean
  isVideoEnabled: boolean
  isRecording: boolean
  callDuration: number
  createRoom: () => Promise<{ roomId: string }>
  joinRoom: (roomId: string, role: 'user' | 'companion') => Promise<void>
  startLocalMedia: (constraints?: MediaStreamConstraints) => Promise<MediaStream>
  toggleMic: (enabled: boolean) => void
  toggleCamera: (enabled: boolean) => void
  startRecording: () => void
  stopRecording: () => Promise<Blob>
  endCall: () => Promise<void>
}

export const useWebRTC = (): UseWebRTCReturn => {
  const [localStream, setLocalStream] = useState<MediaStream | null>(null)
  const [remoteStream, setRemoteStream] = useState<MediaStream | null>(null)
  const [isConnected, setIsConnected] = useState(false)
  const [isMuted, setIsMuted] = useState(false)
  const [isVideoEnabled, setIsVideoEnabled] = useState(true)
  const [isRecording, setIsRecording] = useState(false)
  const [callDuration, setCallDuration] = useState(0)

  const peerConnectionRef = useRef<RTCPeerConnection | null>(null)
  const localVideoRef = useRef<HTMLVideoElement | null>(null)
  const remoteVideoRef = useRef<HTMLVideoElement | null>(null)
  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const recordedChunksRef = useRef<Blob[]>([])
  const roomIdRef = useRef<string | null>(null)
  const userIdRef = useRef<string | null>(null)
  const callStartTimeRef = useRef<number | null>(null)

  // Timer effect
  useEffect(() => {
    let interval: NodeJS.Timeout
    if (isConnected && callStartTimeRef.current) {
      interval = setInterval(() => {
        setCallDuration(Math.floor((Date.now() - callStartTimeRef.current!) / 1000))
      }, 1000)
    }
    return () => {
      if (interval) clearInterval(interval)
    }
  }, [isConnected])

  const getWebRTCConfig = async (): Promise<WebRTCConfig> => {
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/webrtc/config`)
      return await response.json()
    } catch (error) {
      console.error('Error fetching WebRTC config:', error)
      return {
        ice_servers: [{ urls: ['stun:stun.l.google.com:19302'] }]
      }
    }
  }

  const createRoom = async (): Promise<{ roomId: string }> => {
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/video/rooms`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          companion_id: 'ai_companion',
          user_id: `user_${Date.now()}`
        })
      })
      const data = await response.json()
      return { roomId: data.room_id }
    } catch (error) {
      console.error('Error creating room:', error)
      throw error
    }
  }

  const joinRoom = async (roomId: string, role: 'user' | 'companion'): Promise<void> => {
    roomIdRef.current = roomId
    userIdRef.current = `user_${Date.now()}`
    
    // For demo purposes, simulate a successful connection
    // In a real implementation, this would handle WebSocket signaling
    console.log('Joining room:', roomId, 'as', role)
    
    // Simulate connection after a short delay
    setTimeout(() => {
      setIsConnected(true)
      callStartTimeRef.current = Date.now()
    }, 1000)
  }

  const createPeerConnection = async () => {
    const config = await getWebRTCConfig()
    const peerConnection = new RTCPeerConnection({
      iceServers: config.ice_servers.map(server => ({
        urls: server.urls,
        username: server.username,
        credential: server.credential
      }))
    })

    peerConnectionRef.current = peerConnection

    peerConnection.onicecandidate = (event) => {
      if (event.candidate && roomIdRef.current) {
        console.log('ICE candidate:', event.candidate)
        // In a real implementation, this would send the candidate via WebSocket
      }
    }

    peerConnection.ontrack = (event) => {
      const [remoteStream] = event.streams
      setRemoteStream(remoteStream)
      setIsConnected(true)
      callStartTimeRef.current = Date.now()
    }

    // Add local stream to peer connection
    if (localStream) {
      localStream.getTracks().forEach(track => {
        peerConnection.addTrack(track, localStream)
      })
    }
  }

  const startLocalMedia = async (constraints: MediaStreamConstraints = {
    video: true,
    audio: true
  }): Promise<MediaStream> => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia(constraints)
      setLocalStream(stream)
      
      if (peerConnectionRef.current) {
        stream.getTracks().forEach(track => {
          peerConnectionRef.current!.addTrack(track, stream)
        })
      }
      
      return stream
    } catch (error) {
      console.error('Error accessing media devices:', error)
      throw error
    }
  }

  const toggleMic = useCallback((enabled: boolean) => {
    if (localStream) {
      const audioTrack = localStream.getAudioTracks()[0]
      if (audioTrack) {
        audioTrack.enabled = enabled
        setIsMuted(!enabled)
      }
    }
  }, [localStream])

  const toggleCamera = useCallback((enabled: boolean) => {
    if (localStream) {
      const videoTrack = localStream.getVideoTracks()[0]
      if (videoTrack) {
        videoTrack.enabled = enabled
        setIsVideoEnabled(enabled)
      }
    }
  }, [localStream])

  const startRecording = useCallback(() => {
    if (localStream && !isRecording) {
      const mediaRecorder = new MediaRecorder(localStream, {
        mimeType: 'video/webm'
      })
      
      mediaRecorderRef.current = mediaRecorder
      recordedChunksRef.current = []
      
      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          recordedChunksRef.current.push(event.data)
        }
      }
      
      mediaRecorder.start()
      setIsRecording(true)
    }
  }, [localStream, isRecording])

  const stopRecording = useCallback((): Promise<Blob> => {
    return new Promise((resolve) => {
      if (mediaRecorderRef.current && isRecording) {
        mediaRecorderRef.current.onstop = () => {
          const blob = new Blob(recordedChunksRef.current, { type: 'video/webm' })
          setIsRecording(false)
          resolve(blob)
        }
        mediaRecorderRef.current.stop()
      } else {
        resolve(new Blob())
      }
    })
  }, [isRecording])

  const endCall = useCallback(async (): Promise<void> => {
    if (peerConnectionRef.current) {
      peerConnectionRef.current.close()
    }
    
    if (localStream) {
      localStream.getTracks().forEach(track => track.stop())
    }
    
    setIsConnected(false)
    setCallDuration(0)
    callStartTimeRef.current = null
  }, [localStream])

  return {
    localStream,
    remoteStream,
    isConnected,
    isMuted,
    isVideoEnabled,
    isRecording,
    callDuration,
    createRoom,
    joinRoom,
    startLocalMedia,
    toggleMic,
    toggleCamera,
    startRecording,
    stopRecording,
    endCall
  }
}
