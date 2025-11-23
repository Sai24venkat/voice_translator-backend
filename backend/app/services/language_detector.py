import re
from flask import current_app

class LanguageDetector:
    """Service for automatic language detection"""
    
    def detect(self, text):
        """
        Auto-detect language from text
        
        Args:
            text: Input text
            
        Returns:
            str: Detected language name
        """
        if not text or not text.strip():
            return 'english'
        
        try:
            # Check for specific character sets
            if re.search('[\u0C00-\u0C7F]', text):  # Telugu
                return 'telugu'
            elif re.search('[\u0600-\u06FF]', text):  # Arabic
                return 'arabic'
            elif re.search('[\u4E00-\u9FFF]', text):  # Chinese
                return 'chinese'
            elif re.search('[\u3040-\u309F\u30A0-\u30FF]', text):  # Japanese
                return 'japanese'
            elif re.search('[\uAC00-\uD7AF]', text):  # Korean
                return 'korean'
            elif re.search('[\u0400-\u04FF]', text):  # Russian
                return 'russian'
            elif re.search('[\u0900-\u097F]', text):  # Hindi (Devanagari)
                return 'hindi'
            elif re.search('[\u0980-\u09FF]', text):  # Bengali
                return 'bengali'
            elif re.search('[\u0B80-\u0BFF]', text):  # Tamil
                return 'tamil'
            elif re.search('[\u0900-\u097F]', text):  # Marathi (Devanagari)
                return 'marathi'
            
            # Check for common words in major languages
            text_lower = text.lower()
            
            # Spanish indicators
            if self._contains_spanish_words(text_lower):
                return 'spanish'
            # French indicators
            elif self._contains_french_words(text_lower):
                return 'french'
            # German indicators
            elif self._contains_german_words(text_lower):
                return 'german'
            # Italian indicators
            elif self._contains_italian_words(text_lower):
                return 'italian'
            # Portuguese indicators
            elif self._contains_portuguese_words(text_lower):
                return 'portuguese'
            
            # Default to English
            return 'english'
            
        except Exception as e:
            current_app.logger.error(f"Language detection error: {e}")
            return 'english'
    
    def _contains_spanish_words(self, text):
        """Check for Spanish indicators"""
        spanish_words = ['el', 'la', 'los', 'las', 'de', 'que', 'es', 'está', 'hola', 'gracias', 'por', 'para']
        return any(f' {word} ' in f' {text} ' for word in spanish_words)
    
    def _contains_french_words(self, text):
        """Check for French indicators"""
        french_words = ['le', 'la', 'les', 'de', 'que', 'est', 'je', 'tu', 'bonjour', 'merci', 'avec', 'pour']
        return any(f' {word} ' in f' {text} ' for word in french_words)
    
    def _contains_german_words(self, text):
        """Check for German indicators"""
        german_words = ['der', 'die', 'das', 'und', 'ist', 'ich', 'du', 'guten', 'danke', 'mit', 'für']
        return any(f' {word} ' in f' {text} ' for word in german_words)
    
    def _contains_italian_words(self, text):
        """Check for Italian indicators"""
        italian_words = ['il', 'la', 'lo', 'gli', 'di', 'che', 'è', 'sono', 'ciao', 'grazie', 'per', 'con']
        return any(f' {word} ' in f' {text} ' for word in italian_words)
    
    def _contains_portuguese_words(self, text):
        """Check for Portuguese indicators"""
        portuguese_words = ['o', 'a', 'os', 'as', 'de', 'que', 'é', 'está', 'olá', 'obrigado', 'com', 'para']
        return any(f' {word} ' in f' {text} ' for word in portuguese_words)
    
    def detect_with_confidence(self, text):
        """
        Detect language with confidence score
        
        Args:
            text: Input text
            
        Returns:
            dict: {'language': str, 'confidence': float}
        """
        detected = self.detect(text)
        
        # Simple confidence based on character set detection vs word detection
        confidence = 0.95 if re.search('[\u0C00-\uD7AF]', text) else 0.75
        
        return {
            'language': detected,
            'confidence': confidence
        }
