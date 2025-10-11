import { useState, useCallback, useRef } from 'react'

interface VoiceOptions {
  companionId: string
  enabled: boolean
}

export const useVoice = () => {
  const [isSpeaking, setIsSpeaking] = useState(false)
  const [isSupported, setIsSupported] = useState(false)
  const speechSynthesisRef = useRef<SpeechSynthesis | null>(null)

  // Check if speech synthesis is supported
  const checkSupport = useCallback(() => {
    const supported = 'speechSynthesis' in window
    setIsSupported(supported)
    if (supported) {
      speechSynthesisRef.current = window.speechSynthesis
    }
    return supported
  }, [])

  // Speak text using browser's speech synthesis
  const speak = useCallback(async (text: string, companionId: string) => {
    if (!isSupported || !speechSynthesisRef.current) {
      console.log('Speech synthesis not supported')
      return false
    }

    try {
      setIsSpeaking(true)
      
      // Stop any current speech
      speechSynthesisRef.current.cancel()

      // Create utterance
      const utterance = new SpeechSynthesisUtterance(text)
      
      // Voice configurations for different companions
      const voiceConfigs = {
        "1": { rate: 1.1, pitch: 1.0, volume: 0.9 },  // Alex - enthusiastic
        "2": { rate: 0.9, pitch: 0.9, volume: 0.8 },  // Sarah - professional
        "3": { rate: 1.0, pitch: 1.1, volume: 0.8 },  // Marcus - tech-savvy
        "4": { rate: 0.8, pitch: 1.2, volume: 0.7 },  // Luna - creative
        "5": { rate: 0.7, pitch: 0.8, volume: 0.8 },  // Dr. Chen - wise
      }

      const config = voiceConfigs[companionId as keyof typeof voiceConfigs] || voiceConfigs["1"]
      
      utterance.rate = config.rate
      utterance.pitch = config.pitch
      utterance.volume = config.volume

      // Try to select appropriate voice
      const voices = speechSynthesisRef.current.getVoices()
      const femaleVoices = voices.filter(voice => 
        voice.name.toLowerCase().includes('female') || 
        voice.name.toLowerCase().includes('zira') ||
        voice.name.toLowerCase().includes('susan') ||
        voice.name.toLowerCase().includes('karen')
      )
      const maleVoices = voices.filter(voice => 
        voice.name.toLowerCase().includes('male') || 
        voice.name.toLowerCase().includes('david') ||
        voice.name.toLowerCase().includes('alex') ||
        voice.name.toLowerCase().includes('daniel')
      )

      // Set voice based on companion
      if (['1', '2', '4'].includes(companionId) && femaleVoices.length > 0) {
        utterance.voice = femaleVoices[0]
      } else if (['3', '5'].includes(companionId) && maleVoices.length > 0) {
        utterance.voice = maleVoices[0]
      }

      // Handle speech events
      utterance.onend = () => {
        setIsSpeaking(false)
      }

      utterance.onerror = (event) => {
        console.error('Speech synthesis error:', event.error)
        setIsSpeaking(false)
      }

      // Speak the text
      speechSynthesisRef.current.speak(utterance)
      
      return true
    } catch (error) {
      console.error('Error in speech synthesis:', error)
      setIsSpeaking(false)
      return false
    }
  }, [isSupported])

  // Stop current speech
  const stop = useCallback(() => {
    if (speechSynthesisRef.current) {
      speechSynthesisRef.current.cancel()
      setIsSpeaking(false)
    }
  }, [])

  // Execute speech script from backend
  const executeSpeechScript = useCallback((script: string) => {
    try {
      // Create a function from the script and execute it
      const func = new Function(script)
      func()
    } catch (error) {
      console.error('Error executing speech script:', error)
    }
  }, [])

  return {
    isSpeaking,
    isSupported,
    checkSupport,
    speak,
    stop,
    executeSpeechScript
  }
}
