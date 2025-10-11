#!/usr/bin/env python3
"""
Simple test to verify Gemini API integration
"""

import os

try:
    import google.generativeai as genai
    print("SUCCESS: Google Generative AI imported successfully")
    
    # Configure Gemini AI with your API key from environment
    api_key = os.getenv("GEMINI_API_KEY", "")
    if api_key:
        print(f"SUCCESS: API Key found: {api_key[:10]}...")
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # List available models
        print("Checking available models...")
        models = genai.list_models()
        for m in models:
            if 'generateContent' in m.supported_generation_methods:
                print(f"Available model: {m.name}")
        
        # Test a simple request
        print("Testing Gemini AI...")
        model = genai.GenerativeModel('gemini-2.0-flash')
        response = model.generate_content("Hello! Please respond with a friendly greeting.")
        print(f"SUCCESS: Gemini Response: {response.text.encode('ascii', 'ignore').decode('ascii')}")
        
        print("\nSUCCESS: Gemini AI integration is working!")
        
    else:
        print("ERROR: GEMINI_API_KEY not found in environment; set GEMINI_API_KEY in backend/.env or your shell before running this test.")
        
except ImportError as e:
    print(f"ERROR: Failed to import google.generativeai: {e}")
except Exception as e:
    print(f"ERROR: Error testing Gemini AI: {e}")

print("\n" + "="*50)
print("Next steps:")
print("1. If Gemini is working, we can start the frontend")
print("2. Visit http://localhost:3000 to test the app")
print("3. The backend will be handled by the frontend's API calls")
