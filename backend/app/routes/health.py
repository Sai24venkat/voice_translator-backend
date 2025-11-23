from flask import current_app, jsonify
from app.routes import health_bp
import os

@health_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    
    # Check if API keys are configured
    deepgram_configured = bool(current_app.config.get('DEEPGRAM_API_KEY'))
    gemini_configured = bool(current_app.config.get('GEMINI_API_KEY'))
    
    # Check if upload directory is writable
    upload_dir_writable = os.access(current_app.config['UPLOAD_FOLDER'], os.W_OK)
    
    health_status = {
        'status': 'healthy',
        'service': 'Voice Translator API',
        'version': '1.0.0',
        'checks': {
            'deepgram_api': 'configured' if deepgram_configured else 'not configured',
            'gemini_api': 'configured' if gemini_configured else 'not configured',
            'upload_directory': 'writable' if upload_dir_writable else 'not writable',
        },
        'supported_languages': len(current_app.config['SUPPORTED_LANGUAGES']),
        'max_file_size_mb': current_app.config['MAX_CONTENT_LENGTH'] / (1024 * 1024)
    }
    
    # Determine overall health
    all_healthy = deepgram_configured and gemini_configured and upload_dir_writable
    health_status['status'] = 'healthy' if all_healthy else 'degraded'
    
    status_code = 200 if all_healthy else 503
    
    return jsonify(health_status), status_code

@health_bp.route('/languages', methods=['GET'])
def get_languages():
    """Get list of supported languages"""
    
    languages = [
        {'code': code, 'name': name}
        for name, code in current_app.config['SUPPORTED_LANGUAGES'].items()
    ]
    
    return jsonify({
        'total': len(languages),
        'languages': sorted(languages, key=lambda x: x['name'])
    }), 200
