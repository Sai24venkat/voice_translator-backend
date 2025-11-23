import requests
import os
from flask import current_app

class DeepgramService:
    """Service for Deepgram speech-to-text API"""
    
    def __init__(self):
        self.api_key = None
        self.api_url = None
        self.model = None
    
    def _get_config(self):
        """Lazy load configuration from Flask app context"""
        if not self.api_key:
            self.api_key = current_app.config['DEEPGRAM_API_KEY']
            self.api_url = current_app.config['DEEPGRAM_URL']
            self.model = current_app.config['DEEPGRAM_MODEL']
    
    def transcribe(self, audio_file_path):
        """
        Transcribe audio file to text using Deepgram API
        
        Args:
            audio_file_path: Path to audio file
            
        Returns:
            str: Transcribed text or empty string if failed
        """
        self._get_config()
        
        if not os.path.exists(audio_file_path):
            current_app.logger.error(f"Audio file not found: {audio_file_path}")
            return ""
        
        file_size = os.path.getsize(audio_file_path)
        if file_size < 100:
            current_app.logger.error("Audio file too small or empty")
            return ""
        
        try:
            # Read audio file
            with open(audio_file_path, 'rb') as audio:
                audio_data = audio.read()
            
            # Prepare headers
            headers = {
                'Authorization': f'Token {self.api_key}',
                'Content-Type': self._get_content_type(audio_file_path)
            }
            
            # API parameters
            params = {
                'model': self.model,
                'smart_format': 'true',
                'punctuate': 'true',
                'language': 'en'  # Can be made dynamic
            }
            
            # Make API request
            current_app.logger.info(f"Transcribing audio file ({file_size} bytes)")
            
            response = requests.post(
                self.api_url,
                headers=headers,
                params=params,
                data=audio_data,
                timeout=30
            )
            
            # Check response
            if response.status_code != 200:
                current_app.logger.error(f"Deepgram API error: {response.status_code} - {response.text}")
                return ""
            
            # Parse response
            result = response.json()
            
            # Extract transcript
            transcript = result['results']['channels'][0]['alternatives'][0]['transcript']
            confidence = result['results']['channels'][0]['alternatives'][0]['confidence']
            
            current_app.logger.info(f"Transcription successful (confidence: {confidence:.2%})")
            
            return transcript
            
        except requests.exceptions.RequestException as e:
            current_app.logger.error(f"Network error during transcription: {str(e)}")
            return ""
        except KeyError as e:
            current_app.logger.error(f"Response parsing error: {str(e)}")
            return ""
        except Exception as e:
            current_app.logger.error(f"Transcription error: {str(e)}")
            return ""
    
    def _get_content_type(self, filename):
        """Get content type based on file extension"""
        ext = filename.lower().split('.')[-1]
        content_types = {
            'wav': 'audio/wav',
            'mp3': 'audio/mpeg',
            'ogg': 'audio/ogg',
            'flac': 'audio/flac',
            'm4a': 'audio/mp4'
        }
        return content_types.get(ext, 'audio/wav')
    
    def transcribe_with_language(self, audio_file_path, language='en'):
        """
        Transcribe audio with specific language
        
        Args:
            audio_file_path: Path to audio file
            language: Language code (e.g., 'en', 'es', 'fr')
            
        Returns:
            dict: {'transcript': str, 'confidence': float} or None if failed
        """
        self._get_config()
        
        try:
            with open(audio_file_path, 'rb') as audio:
                audio_data = audio.read()
            
            headers = {
                'Authorization': f'Token {self.api_key}',
                'Content-Type': self._get_content_type(audio_file_path)
            }
            
            params = {
                'model': self.model,
                'smart_format': 'true',
                'punctuate': 'true',
                'language': language
            }
            
            response = requests.post(
                self.api_url,
                headers=headers,
                params=params,
                data=audio_data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                transcript = result['results']['channels'][0]['alternatives'][0]['transcript']
                confidence = result['results']['channels'][0]['alternatives'][0]['confidence']
                
                return {
                    'transcript': transcript,
                    'confidence': confidence
                }
            
            return None
            
        except Exception as e:
            current_app.logger.error(f"Transcription with language error: {e}")
            return None
