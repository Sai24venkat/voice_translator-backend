from flask import current_app, request, jsonify, send_file
from werkzeug.utils import secure_filename
from app.routes import translation_bp
from app import limiter
from app.services.deepgram_service import DeepgramService
from app.services.gemini_service import GeminiService
from app.services.emotion_service import EmotionService
from app.services.language_detector import LanguageDetector
from app.utils.audio_utils import AudioUtils
from app.models.schemas import (
    TextTranslationRequest,
    AudioTranslationRequest,
    BatchTranslationRequest,
    validate_request
)
import os
import time

# Initialize services
deepgram_service = DeepgramService()
gemini_service = GeminiService()
emotion_service = EmotionService()
language_detector = LanguageDetector()
audio_utils = AudioUtils()

@translation_bp.route('/translate/text', methods=['POST'])
@limiter.limit("20 per minute")
def translate_text():
    """
    Translate text with optional emotion detection
    
    Request body:
    {
        "text": "Hello world",
        "source_language": "english" or "auto",
        "target_language": "spanish",
        "detect_emotion": true,
        "generate_audio": true
    }
    """
    try:
        # Validate request
        data = validate_request(request.json, TextTranslationRequest)
        
        text = data['text']
        source_lang = data.get('source_language', 'english')
        target_lang = data['target_language']
        detect_emotion = data.get('detect_emotion', False)
        generate_audio = data.get('generate_audio', False)
        
        # Auto-detect source language if needed
        if source_lang == 'auto':
            source_lang = language_detector.detect(text)
            current_app.logger.info(f"Auto-detected language: {source_lang}")
        
        # Detect emotion if requested
        emotion = None
        emotion_intensity = 0.7
        if detect_emotion:
            emotion = emotion_service.detect_text_emotion(text)
            current_app.logger.info(f"Detected emotion: {emotion}")
        
        # Translate text
        translated_text = gemini_service.translate(
            text=text,
            source_lang=source_lang,
            target_lang=target_lang,
            emotion=emotion
        )
        
        response_data = {
            'success': True,
            'original_text': text,
            'translated_text': translated_text,
            'source_language': source_lang,
            'target_language': target_lang,
        }
        
        if detect_emotion:
            response_data['emotion'] = {
                'label': emotion,
                'intensity': emotion_intensity
            }
        
        # Generate audio if requested
        if generate_audio:
            audio_file = audio_utils.text_to_speech(
                text=translated_text,
                language=target_lang
            )
            response_data['audio_url'] = f"/api/audio/{os.path.basename(audio_file)}"
        
        return jsonify(response_data), 200
        
    except ValueError as e:
        current_app.logger.error(f"Validation error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        current_app.logger.error(f"Translation error: {e}")
        return jsonify({'success': False, 'error': 'Translation failed'}), 500

@translation_bp.route('/translate/audio', methods=['POST'])
@limiter.limit("10 per minute")
def translate_audio():
    """
    Translate audio file
    
    Form data:
    - file: audio file (wav, mp3, etc.)
    - source_language: source language
    - target_language: target language
    - detect_emotion: true/false
    - generate_audio: true/false
    """
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'success': False, 'error': 'Empty filename'}), 400
        
        # Validate file extension
        if not audio_utils.allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': f'File type not allowed. Allowed types: {", ".join(current_app.config["ALLOWED_EXTENSIONS"])}'
            }), 400
        
        # Save uploaded file
        filename = secure_filename(f"{int(time.time())}_{file.filename}")
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        current_app.logger.info(f"File uploaded: {filename}")
        
        # Get parameters
        source_lang = request.form.get('source_language', 'english')
        target_lang = request.form.get('target_language', 'spanish')
        detect_emotion = request.form.get('detect_emotion', 'false').lower() == 'true'
        generate_audio = request.form.get('generate_audio', 'false').lower() == 'true'
        
        # Transcribe audio
        transcript = deepgram_service.transcribe(filepath)
        
        if not transcript:
            os.remove(filepath)
            return jsonify({'success': False, 'error': 'No speech detected in audio'}), 400
        
        current_app.logger.info(f"Transcription: {transcript}")
        
        # Detect emotion if requested
        emotion = None
        emotion_intensity = 0.7
        if detect_emotion:
            # Emotion from text
            emotion = emotion_service.detect_text_emotion(transcript)
            
            # Emotion intensity from audio features
            emotion_intensity = emotion_service.detect_audio_emotion(filepath)
            
            current_app.logger.info(f"Emotion: {emotion}, Intensity: {emotion_intensity}")
        
        # Translate
        translated_text = gemini_service.translate(
            text=transcript,
            source_lang=source_lang,
            target_lang=target_lang,
            emotion=emotion
        )
        
        response_data = {
            'success': True,
            'original_text': transcript,
            'translated_text': translated_text,
            'source_language': source_lang,
            'target_language': target_lang,
        }
        
        if detect_emotion:
            response_data['emotion'] = {
                'label': emotion,
                'intensity': emotion_intensity
            }
        
        # Generate audio if requested
        if generate_audio:
            audio_file = audio_utils.text_to_speech(
                text=translated_text,
                language=target_lang,
                emotion_intensity=emotion_intensity
            )
            response_data['audio_url'] = f"/api/audio/{os.path.basename(audio_file)}"
        
        # Clean up uploaded file
        os.remove(filepath)
        
        return jsonify(response_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Audio translation error: {e}")
        if 'filepath' in locals() and os.path.exists(filepath):
            os.remove(filepath)
        return jsonify({'success': False, 'error': 'Audio translation failed'}), 500

@translation_bp.route('/translate/batch', methods=['POST'])
@limiter.limit("5 per minute")
def batch_translate():
    """
    Batch translate multiple texts
    
    Request body:
    {
        "items": [
            {"text": "Hello", "source_language": "english", "target_language": "spanish"},
            {"text": "World", "source_language": "english", "target_language": "french"}
        ]
    }
    """
    try:
        data = request.json
        
        if 'items' not in data or not isinstance(data['items'], list):
            return jsonify({'success': False, 'error': 'Invalid request format'}), 400
        
        if len(data['items']) > 20:
            return jsonify({'success': False, 'error': 'Maximum 20 items per batch'}), 400
        
        results = []
        
        for idx, item in enumerate(data['items']):
            try:
                text = item.get('text')
                source_lang = item.get('source_language', 'auto')
                target_lang = item.get('target_language')
                
                if not text or not target_lang:
                    results.append({
                        'index': idx,
                        'success': False,
                        'error': 'Missing text or target_language'
                    })
                    continue
                
                # Auto-detect if needed
                if source_lang == 'auto':
                    source_lang = language_detector.detect(text)
                
                # Translate
                translated_text = gemini_service.translate(
                    text=text,
                    source_lang=source_lang,
                    target_lang=target_lang
                )
                
                results.append({
                    'index': idx,
                    'success': True,
                    'original_text': text,
                    'translated_text': translated_text,
                    'source_language': source_lang,
                    'target_language': target_lang
                })
                
            except Exception as e:
                current_app.logger.error(f"Batch item {idx} error: {e}")
                results.append({
                    'index': idx,
                    'success': False,
                    'error': str(e)
                })
        
        return jsonify({
            'success': True,
            'total': len(data['items']),
            'successful': len([r for r in results if r.get('success')]),
            'results': results
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Batch translation error: {e}")
        return jsonify({'success': False, 'error': 'Batch translation failed'}), 500

@translation_bp.route('/audio/<filename>', methods=['GET'])
def serve_audio(filename):
    """Serve generated audio files"""
    try:
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], secure_filename(filename))
        
        if not os.path.exists(filepath):
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(filepath, mimetype='audio/mpeg')
        
    except Exception as e:
        current_app.logger.error(f"Audio serve error: {e}")
        return jsonify({'error': 'Failed to serve audio'}), 500

@translation_bp.route('/detect-language', methods=['POST'])
@limiter.limit("30 per minute")
def detect_language():
    """
    Auto-detect language from text
    
    Request body:
    {
        "text": "Hello world"
    }
    """
    try:
        data = request.json
        
        if 'text' not in data:
            return jsonify({'success': False, 'error': 'No text provided'}), 400
        
        text = data['text']
        detected_lang = language_detector.detect(text)
        
        return jsonify({
            'success': True,
            'text': text,
            'detected_language': detected_lang,
            'confidence': 'high'  # You can implement confidence scoring
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Language detection error: {e}")
        return jsonify({'success': False, 'error': 'Language detection failed'}), 500
