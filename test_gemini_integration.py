#!/usr/bin/env python3
"""
Test script to verify complete Gemini AI integration
"""

import requests
import json
import time

def test_gemini_integration():
    base_url = "http://localhost:8000"
    
    print("🚀 Testing Gemini AI Integration")
    print("=" * 50)
    
    # Test 1: Check if API is running
    print("\n1. Testing API Health...")
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("✅ API is running")
        else:
            print("❌ API is not responding")
            return
    except Exception as e:
        print(f"❌ Cannot connect to API: {e}")
        return
    
    # Test 2: Test AI Greeting
    print("\n2. Testing AI Greetings...")
    companions = ["1", "2", "3", "4", "5"]
    for companion_id in companions:
        try:
            response = requests.get(f"{base_url}/api/ai/greeting/{companion_id}?call_type=chat")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ {companion_id}: {data.get('greeting', 'No greeting')[:50]}...")
            else:
                print(f"❌ {companion_id}: Failed to get greeting")
        except Exception as e:
            print(f"❌ {companion_id}: Error - {e}")
    
    # Test 3: Test Chat Messages with AI Responses
    print("\n3. Testing Chat Messages with AI Responses...")
    test_messages = [
        {"companion_id": "1", "message": "Hello! How are you today?"},
        {"companion_id": "2", "message": "I need help with a business project"},
        {"companion_id": "3", "message": "What's the latest in AI technology?"},
        {"companion_id": "4", "message": "Tell me something creative and inspiring"},
        {"companion_id": "5", "message": "What is the meaning of life?"}
    ]
    
    for test in test_messages:
        try:
            response = requests.post(
                f"{base_url}/api/chat/messages",
                json={
                    "room_id": f"test_{test['companion_id']}_{int(time.time())}",
                    "from_user": "user",
                    "text": test["message"],
                    "timestamp": "2024-01-01T00:00:00Z",
                    "companion_id": test["companion_id"]
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                ai_response = data.get('ai_response', 'No response')
                print(f"✅ Companion {test['companion_id']}: {ai_response[:60]}...")
            else:
                print(f"❌ Companion {test['companion_id']}: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"❌ Companion {test['companion_id']}: Error - {e}")
    
    # Test 4: Test Video Call AI Response
    print("\n4. Testing Video Call AI Response...")
    try:
        response = requests.post(
            f"{base_url}/api/ai/video-response",
            json={
                "room_id": "test_video_call",
                "from_user": "user",
                "text": "I can see you in the video call!",
                "timestamp": "2024-01-01T00:00:00Z",
                "companion_id": "1"
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Video Call Response: {data.get('text', 'No response')[:60]}...")
        else:
            print(f"❌ Video Call Response: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"❌ Video Call Response: Error - {e}")
    
    # Test 5: Test Voice Service
    print("\n5. Testing Voice Service...")
    try:
        response = requests.post(
            f"{base_url}/api/voice/speak",
            json={
                "text": "Hello, this is a test of the voice service!",
                "companion_id": "1",
                "voice_enabled": True
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print("✅ Voice service is working")
            else:
                print(f"❌ Voice service error: {data.get('message')}")
        else:
            print(f"❌ Voice service: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"❌ Voice service: Error - {e}")
    
    # Test 6: Test Available Voices
    print("\n6. Testing Available Voices...")
    try:
        response = requests.get(f"{base_url}/api/voice/available")
        if response.status_code == 200:
            data = response.json()
            voices = data.get('voices', [])
            print(f"✅ Found {len(voices)} available voices")
            for voice in voices[:3]:  # Show first 3 voices
                print(f"   - {voice.get('name', 'Unknown')}")
        else:
            print(f"❌ Available voices: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"❌ Available voices: Error - {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Gemini AI Integration Test Complete!")
    print("\nNext Steps:")
    print("1. Make sure your GEMINI_API_KEY is set in backend/.env")
    print("2. Start the frontend: cd frontend && npm run dev")
    print("3. Visit http://localhost:3000 to test the full application")
    print("4. Try both chat and video call features")

if __name__ == "__main__":
    test_gemini_integration()
