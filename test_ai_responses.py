#!/usr/bin/env python3
"""
Test script to demonstrate AI responses from different companions
"""

import requests
import json

def test_ai_responses():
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
        },
        {
            "companion_id": "4",
            "companion_name": "Emma (Creative)",
            "message": "I'm working on an art project"
        },
        {
            "companion_id": "5",
            "companion_name": "David (Business)",
            "message": "I need business advice"
        },
        {
            "companion_id": "6",
            "companion_name": "Luna (Wellness)",
            "message": "I'm feeling stressed today"
        }
    ]
    
    print("Testing AI Companion Responses")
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
                print(f"AI: {data.get('ai_response', 'No response')}")
            else:
                print(f"Error for {test['companion_name']}: {response.status_code}")
                
        except Exception as e:
            print(f"Error testing {test['companion_name']}: {e}")
    
    print("\n" + "=" * 50)
    print("AI Response Testing Complete!")

if __name__ == "__main__":
    test_ai_responses()
