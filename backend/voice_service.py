"""
Voice Service for AI Companion Text-to-Speech
"""

import pyttsx3
import io
import base64
import os
from typing import Optional
import threading
import queue

class VoiceService:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.setup_voice_properties()
        self.audio_queue = queue.Queue()
        self.is_speaking = False
        
    def setup_voice_properties(self):
        """Configure voice properties for different companions"""
        voices = self.engine.getProperty('voices')
        
        # Set default voice properties
        self.engine.setProperty('rate', 150)  # Speed of speech
        self.engine.setProperty('volume', 0.8)  # Volume level (0.0 to 1.0)
        
        # Try to set a female voice if available
        for voice in voices:
            if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                self.engine.setProperty('voice', voice.id)
                break
    
    def set_companion_voice(self, companion_id: str):
        """Set voice properties based on companion personality"""
        voices = self.engine.getProperty('voices')
        
        # Voice configurations for different companions
        voice_configs = {
            "1": {"rate": 160, "volume": 0.9, "voice_type": "male"},    # Suheb - enthusiastic
            "2": {"rate": 140, "volume": 0.8, "voice_type": "male"},    # Rohit - professional
            "3": {"rate": 150, "volume": 0.8, "voice_type": "male"},    # Arif - tech-savvy
        }
        
        config = voice_configs.get(companion_id, voice_configs["1"])
        
        # Set rate and volume
        self.engine.setProperty('rate', config["rate"])
        self.engine.setProperty('volume', config["volume"])
        
        # Try to set appropriate voice gender
        if config["voice_type"] == "female":
            for voice in voices:
                if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    break
        else:  # male
            for voice in voices:
                if 'male' in voice.name.lower() or 'david' in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    break
    
    def speak_text(self, text: str, companion_id: str = "1") -> bool:
        """Convert text to speech and play it"""
        try:
            self.set_companion_voice(companion_id)
            self.engine.say(text)
            self.engine.runAndWait()
            return True
        except Exception as e:
            print(f"Error in text-to-speech: {e}")
            return False
    
    def speak_async(self, text: str, companion_id: str = "1"):
        """Speak text asynchronously"""
        def speak():
            self.is_speaking = True
            try:
                self.speak_text(text, companion_id)
            finally:
                self.is_speaking = False
        
        thread = threading.Thread(target=speak)
        thread.daemon = True
        thread.start()
        return thread
    
    def stop_speaking(self):
        """Stop current speech"""
        try:
            self.engine.stop()
            self.is_speaking = False
        except Exception as e:
            print(f"Error stopping speech: {e}")
    
    def get_available_voices(self):
        """Get list of available voices"""
        voices = self.engine.getProperty('voices')
        return [{"id": voice.id, "name": voice.name} for voice in voices]

# Global voice service instance
voice_service = None

def get_voice_service() -> VoiceService:
    """Get or create the global voice service instance"""
    global voice_service
    if voice_service is None:
        voice_service = VoiceService()
    return voice_service

# Web-based TTS alternative (for browser compatibility)
class WebVoiceService:
    """Web-based voice service using browser's speech synthesis"""
    
    def __init__(self):
        self.supported = True
    
    def generate_speech_script(self, text: str, companion_id: str = "1") -> str:
        """Generate JavaScript code for browser speech synthesis"""
        
        # Voice configurations for different companions
        voice_configs = {
            "1": {"rate": 1.1, "pitch": 1.0, "volume": 0.9},  # Alex - enthusiastic
            "2": {"rate": 0.9, "pitch": 0.9, "volume": 0.8},  # Sarah - professional
            "3": {"rate": 1.0, "pitch": 1.1, "volume": 0.8},  # Marcus - tech-savvy
            "4": {"rate": 0.8, "pitch": 1.2, "volume": 0.7},  # Luna - creative
            "5": {"rate": 0.7, "pitch": 0.8, "volume": 0.8},  # Dr. Chen - wise
        }
        
        config = voice_configs.get(companion_id, voice_configs["1"])
        
        # Escape text for JavaScript
        escaped_text = text.replace("'", "\\'").replace('"', '\\"').replace('\n', ' ')
        
        script = f"""
        if ('speechSynthesis' in window) {{
            const utterance = new SpeechSynthesisUtterance('{escaped_text}');
            utterance.rate = {config['rate']};
            utterance.pitch = {config['pitch']};
            utterance.volume = {config['volume']};
            
            // Try to select appropriate voice
            const voices = speechSynthesis.getVoices();
            const femaleVoices = voices.filter(voice => 
                voice.name.toLowerCase().includes('female') || 
                voice.name.toLowerCase().includes('zira') ||
                voice.name.toLowerCase().includes('susan')
            );
            const maleVoices = voices.filter(voice => 
                voice.name.toLowerCase().includes('male') || 
                voice.name.toLowerCase().includes('david') ||
                voice.name.toLowerCase().includes('alex')
            );
            
            // Set voice based on companion
            const companionId = '{companion_id}';
            if (['1', '2', '4'].includes(companionId) && femaleVoices.length > 0) {{
                utterance.voice = femaleVoices[0];
            }} else if (['3', '5'].includes(companionId) && maleVoices.length > 0) {{
                utterance.voice = maleVoices[0];
            }}
            
            speechSynthesis.speak(utterance);
        }} else {{
            console.log('Speech synthesis not supported');
        }}
        """
        
        return script

# Global web voice service instance
web_voice_service = None

def get_web_voice_service() -> WebVoiceService:
    """Get or create the global web voice service instance"""
    global web_voice_service
    if web_voice_service is None:
        web_voice_service = WebVoiceService()
    return web_voice_service
