"""Simple Direct Test of Gemini AI"""
import os
import asyncio

# Set API key directly
os.environ['GEMINI_API_KEY'] = 'AIzaSyABXUDRaxzT8A0t5Vro1ZMkCc8OHxuY_7Y'

# Now import and test
from gemini_service import get_gemini_service

async def test():
    print("\n" + "="*60)
    print("Testing Gemini AI with Suheb, Rohit, and Arif")
    print("="*60 + "\n")
    
    try:
        gemini = get_gemini_service()
        print("✓ Gemini AI Service initialized\n")
        
        # Test each companion
        companions = [
            ("1", "Suheb"),
            ("2", "Rohit"),
            ("3", "Arif")
        ]
        
        for comp_id, name in companions:
            print(f"Testing {name}...")
            print("-" * 40)
            
            # Get greeting
            greeting = await gemini.generate_greeting(comp_id, "chat")
            print(f"Greeting: {greeting}\n")
            
            # Get response
            response = await gemini.generate_chat_response(
                "Tell me about your expertise",
                comp_id,
                "Test"
            )
            print(f"Response: {response}\n")
        
        print("="*60)
        print("✅ SUCCESS! All AI companions are working!")
        print("="*60)
        print("\nYou can now use:")
        print("- Suheb: Friendly tech enthusiast")
        print("- Rohit: Professional AI assistant  ")
        print("- Arif: Tech-savvy innovator")
        print("\nOpen http://localhost:3000 to try it!")
        
        return True
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test())
    exit(0 if success else 1)
