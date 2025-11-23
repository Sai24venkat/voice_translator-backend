from transformers import pipeline
import torch
import librosa
import numpy as np
from flask import current_app

class EmotionService:
    """Service for emotion detection from text and audio"""
    
    def __init__(self):
        self.emotion_classifier = None
    
    def _initialize_classifier(self):
        """Lazy load emotion classifier"""
        if self.emotion_classifier is None:
            try:
                model_name = current_app.config['EMOTION_MODEL']
                # Force CPU usage
                current_app.logger.info(f"Loading emotion model: {model_name}")
                
                self.emotion_classifier = pipeline(
                    "text-classification",
                    model=model_name,
                    device=-1
                )
                
                current_app.logger.info("Emotion model loaded successfully")
                
            except Exception as e:
                current_app.logger.error(f"Failed to load emotion model: {e}")
                self.emotion_classifier = None
    
    def detect_text_emotion(self, text):
        """
        Detect emotion from text
        
        Args:
            text: Input text
            
        Returns:
            str: Detected emotion label
        """
        self._initialize_classifier()
        
        if self.emotion_classifier is None:
            return "neutral"
        
        try:
            # Limit text length to avoid model issues
            text_sample = text[:512]
            
            result = self.emotion_classifier(text_sample)
            emotion = result[0]['label'].lower()
            
            current_app.logger.info(f"Detected text emotion: {emotion}")
            
            return emotion
            
        except Exception as e:
            current_app.logger.error(f"Text emotion detection error: {e}")
            return "neutral"
    
    def detect_audio_emotion(self, audio_file_path):
        """
        Calculate emotion intensity from audio features
        
        Args:
            audio_file_path: Path to audio file
            
        Returns:
            float: Emotion intensity (0.3 to 1.0)
        """
        try:
            # Load audio
            audio_data, sample_rate = librosa.load(
                audio_file_path,
                sr=current_app.config['AUDIO_SAMPLE_RATE']
            )
            
            # Calculate spectral centroid (brightness/intensity)
            spectral_centroid = librosa.feature.spectral_centroid(
                y=audio_data,
                sr=sample_rate
            )
            
            # Normalize intensity
            intensity = np.mean(spectral_centroid) / 1000.0
            intensity = max(0.3, min(1.0, intensity))
            
            current_app.logger.info(f"Audio emotion intensity: {intensity:.2f}")
            
            return intensity
            
        except Exception as e:
            current_app.logger.error(f"Audio emotion detection error: {e}")
            return 0.7  # Default intensity
    
    def get_emotion_with_confidence(self, text):
        """
        Get emotion with confidence score
        
        Args:
            text: Input text
            
        Returns:
            dict: {'emotion': str, 'confidence': float}
        """
        self._initialize_classifier()
        
        if self.emotion_classifier is None:
            return {'emotion': 'neutral', 'confidence': 0.0}
        
        try:
            text_sample = text[:512]
            result = self.emotion_classifier(text_sample)
            
            return {
                'emotion': result[0]['label'].lower(),
                'confidence': result[0]['score']
            }
            
        except Exception as e:
            current_app.logger.error(f"Emotion detection with confidence error: {e}")
            return {'emotion': 'neutral', 'confidence': 0.0}
