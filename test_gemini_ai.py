#!/usr/bin/env python3
"""
Test script to verify Gemini AI responses
"""

import requests
import json

def test_gemini_ai():
    base_url = "http://localhost:8000"
    
    # Test messages for different companions
    test_cases = [
        {
            "companion_id": "1",
            "companion_name": "Alex (Friendly)",
            "message": "Hello! How are you today?"
        },
        {
            "companion_id": "2", 
            "companion_name": "Sarah (Professional)",
            "message": "I need help with a business project"
        },
        {
            "companion_id": "3",
            "companion_name": "Marcus (Tech-savvy)",
            "message": "What's the latest in AI technology?"
        }
    ]
    
    print("Testing Gemini AI Companion Responses")
    print("=" * 50)
    
    for test in test_cases:
        try:
            response = requests.post(
                f"{base_url}/api/chat/messages",
                json={
                    "text": test["message"],
                    "companion_id": test["companion_id"],
                    "room_id": "test"
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"\n{test['companion_name']}")
                print(f"User: {test['message']}")
                print(f"AI Response: {data.get('ai_response', 'No response')}")
                print("-" * 30)
            else:
                print(f"Error for {test['companion_name']}: {response.status_code}")
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"Error testing {test['companion_name']}: {e}")
    
    print("\n" + "=" * 50)
    print("Gemini AI Response Testing Complete!")

if __name__ == "__main__":
    test_gemini_ai()


