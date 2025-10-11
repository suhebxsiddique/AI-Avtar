"""
Simple backend server starter for AI Avatar application
"""
import uvicorn
import os

if __name__ == "__main__":
    # Get environment variables with defaults
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8001"))
    
    print("="*60)
    print("AI Avatar Backend Server")
    print("="*60)
    print(f"Starting server at http://{host}:{port}")
    print(f"API Docs at http://{host}:{port}/docs")
    print("="*60)
    print()
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
