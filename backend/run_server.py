"""Start backend with environment variables set"""
import os
import uvicorn

# Set environment variables
os.environ['GEMINI_API_KEY'] = 'AIzaSyABXUDRaxzT8A0t5Vro1ZMkCc8OHxuY_7Y'
os.environ['REDIS_URL'] = 'redis://localhost:6379'
os.environ['HOST'] = '127.0.0.1'
os.environ['PORT'] = '8001'

print("="*60)
print("AI Avatar Backend Server")
print("="*60)
print("Companions: Suheb, Rohit, Arif")
print("Gemini AI: Enabled ✓")
print("Server: http://127.0.0.1:8001")
print("API Docs: http://127.0.0.1:8001/docs")
print("="*60)
print()

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8001,
        reload=True,
        log_level="info"
    )
