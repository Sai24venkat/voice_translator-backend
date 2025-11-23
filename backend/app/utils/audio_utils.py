import os
import time
from io import BytesIO
from gtts import gTTS
import pygame
from flask import current_app

class AudioUtils:
    """Utility class for audio processing"""
    
    def __init__(self):
        # Initialize pygame mixer
        try:
            pygame.mixer.init()
        except Exception as e:
            current_app.logger.warning(f"Pygame mixer initialization warning: {e}")
    
    def allowed_file(self, filename):
        """Check if file extension is allowed"""
        if not filename:
            return False
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']
    
    def text_to_speech(self, text, language, emotion_intensity=0.7):
        """
        Convert text to speech using gTTS
        
        Args:
            text: Text to convert
            language: Target language name
            emotion_intensity: Speech speed modifier (0.3-1.0)
            
        Returns:
            str: Path to generated audio file
        """
        if not text or not text.strip():
            raise ValueError("No text provided for TTS")
        
        try:
            # Get language code
            lang_code = current_app.config['SUPPORTED_LANGUAGES'].get(language.lower(), 'en')
            
            # Adjust speed based on emotion intensity
            slow = emotion_intensity < 0.5
            
            current_app.logger.info(f"Generating TTS for language: {lang_code}")
            
            # Generate speech
            tts = gTTS(text=text, lang=lang_code, slow=slow)
            
            # Save to file
            timestamp = int(time.time())
            filename = f"tts_{timestamp}.mp3"
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            
            tts.save(filepath)
            
            current_app.logger.info(f"TTS audio saved: {filename}")
            
            return filepath
            
        except Exception as e:
            current_app.logger.error(f"TTS error: {e}")
            raise
    
    def get_audio_duration(self, filepath):
        """
        Get duration of audio file
        
        Args:
            filepath: Path to audio file
            
        Returns:
            float: Duration in seconds
        """
        try:
            import librosa
            y, sr = librosa.load(filepath, sr=None)
            duration = librosa.get_duration(y=y, sr=sr)
            return duration
        except Exception as e:
            current_app.logger.error(f"Error getting audio duration: {e}")
            return 0.0
    
    def validate_audio_file(self, filepath):
        """
        Validate audio file
        
        Args:
            filepath: Path to audio file
            
        Returns:
            dict: {'valid': bool, 'error': str or None, 'duration': float}
        """
        if not os.path.exists(filepath):
            return {'valid': False, 'error': 'File not found', 'duration': 0.0}
        
        file_size = os.path.getsize(filepath)
        
        if file_size < 100:
            return {'valid': False, 'error': 'File too small', 'duration': 0.0}
        
        if file_size > current_app.config['MAX_CONTENT_LENGTH']:
            return {'valid': False, 'error': 'File too large', 'duration': 0.0}
        
        duration = self.get_audio_duration(filepath)
        
        if duration == 0.0:
            return {'valid': False, 'error': 'Invalid audio file', 'duration': 0.0}
        
        return {'valid': True, 'error': None, 'duration': duration}
