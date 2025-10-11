"""
Quick test script to verify Gemini API integration
"""
import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from gemini_service import get_gemini_service
from dotenv import load_dotenv

async def test_gemini():
    print("=" * 60)
    print("Testing Gemini AI Integration")
    print("=" * 60)
    print()
    
    # Load environment variables
    load_dotenv('backend/.env')
    api_key = os.getenv('GEMINI_API_KEY')
    
    if not api_key:
        print("❌ ERROR: GEMINI_API_KEY not found in .env file")
        print("Please add your Gemini API key to backend/.env")
        return False
    
    print(f"✓ API Key found: {api_key[:20]}...")
    print()
    
    try:
        # Initialize service
        print("Initializing Gemini service...")
        gemini_service = get_gemini_service()
        print("✓ Gemini service initialized")
        print()
        
        # Test companions
        companions = ["1", "2", "3"]
        companion_names = ["Suheb", "Rohit", "Arif"]
        
        for comp_id, comp_name in zip(companions, companion_names):
            print(f"Testing {comp_name} (ID: {comp_id}):")
            print("-" * 60)
            
            # Test greeting
            print(f"  Getting greeting...")
            greeting = await gemini_service.generate_greeting(comp_id, "chat")
            print(f"  ✓ Greeting: {greeting}")
            print()
            
            # Test chat response
            test_message = "Hello! How are you today?"
            print(f"  Testing chat response to: '{test_message}'")
            response = await gemini_service.generate_chat_response(
                test_message, 
                comp_id, 
                "Test conversation"
            )
            print(f"  ✓ Response: {response}")
            print()
            
            # Test video call response
            video_message = "Tell me about yourself"
            print(f"  Testing video call response to: '{video_message}'")
            video_response = await gemini_service.generate_video_call_response(
                video_message,
                comp_id,
                "Test video call"
            )
            print(f"  ✓ Video Response: {video_response['text']}")
            print()
        
        print("=" * 60)
        print("✅ All tests passed! Gemini AI is working correctly!")
        print("=" * 60)
        print()
        print("Next steps:")
        print("1. Run: cd backend && python main.py")
        print("2. Run: cd frontend && npm run dev")
        print("3. Open: http://localhost:3000")
        print()
        return True
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        print()
        print("Troubleshooting:")
        print("1. Verify your Gemini API key is correct")
        print("2. Check your internet connection")
        print("3. Ensure google-generativeai package is installed")
        print("4. Run: pip install -r backend/requirements.txt")
        return False

if __name__ == "__main__":
    print()
    success = asyncio.run(test_gemini())
    print()
    sys.exit(0 if success else 1)
