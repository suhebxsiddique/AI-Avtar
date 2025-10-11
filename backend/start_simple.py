"""Simple backend server without reload"""
import os
import uvicorn

# Set environment variables
os.environ['GEMINI_API_KEY'] = 'AIzaSyABXUDRaxzT8A0t5Vro1ZMkCc8OHxuY_7Y'
os.environ['REDIS_URL'] = 'redis://localhost:6379'

print("="*60)
print("AI Avatar Backend Server - Starting...")
print("="*60)
print("Companions: Suheb, Rohit, Arif")
print("Gemini AI: Enabled ✓")
print("="*60)
print()

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8001,
        log_level="info"
    )
