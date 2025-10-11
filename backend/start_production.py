"""
Production startup script with environment configuration
"""
import os
import sys
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def load_env_file():
    """Load environment variables from .env file"""
    env_file = Path(__file__).parent / '.env'
    if env_file.exists():
        logger.info("Loading environment from .env file")
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()
        logger.info("Environment variables loaded")
    else:
        logger.warning(".env file not found")

def validate_config():
    """Validate required configuration"""
    required_vars = ['GEMINI_API_KEY', 'SECRET_KEY']
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        logger.error(f"Missing required environment variables: {', '.join(missing_vars)}")
        logger.error("Please create a .env file with required variables")
        logger.error("See .env.example for reference")
        sys.exit(1)
    
    logger.info("Configuration validated")

def start_server():
    """Start the production server"""
    import uvicorn
    
    # Configuration
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', '8001'))
    workers = int(os.getenv('WORKERS', '4'))
    log_level = os.getenv('LOG_LEVEL', 'info').lower()
    
    logger.info(f"Starting server on {host}:{port}")
    logger.info(f"Workers: {workers}")
    logger.info(f"Environment: {os.getenv('ENVIRONMENT', 'production')}")
    
    try:
        uvicorn.run(
            "main_production:app",
            host=host,
            port=port,
            workers=workers,
            log_level=log_level,
            access_log=True,
            proxy_headers=True,
            forwarded_allow_ips='*'
        )
    except Exception as e:
        logger.error(f"Failed to start server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    logger.info("=" * 50)
    logger.info("AI Avatar API - Production Server")
    logger.info("=" * 50)
    
    # Load environment
    load_env_file()
    
    # Validate configuration
    validate_config()
    
    # Start server
    start_server()
