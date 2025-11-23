#!/usr/bin/env python3
"""
Voice Translator API - Application Entry Point
"""
import os
from app import create_app

# Get environment from ENV variable or default to development
env = os.getenv('FLASK_ENV', 'development')

# Create Flask app
app = create_app(env)

if __name__ == '__main__':
    # Get host and port from config
    host = app.config.get('HOST', '0.0.0.0')
    port = app.config.get('PORT', 5000)
    debug = app.config.get('DEBUG', True)
    
    print("="*60)
    print("🌍 Voice Translator API")
    print("="*60)
    print(f"Environment: {env}")
    print(f"Server: http://{host}:{port}")
    print(f"Health Check: http://{host}:{port}/health")
    print(f"API Documentation: http://{host}:{port}/api/docs")
    print("="*60)
    
    # Run app
    app.run(
        host=host,
        port=port,
        debug=debug,
        threaded=True
    )
