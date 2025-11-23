import google.generativeai as genai
from flask import current_app

class GeminiService:
    """Service for Google Gemini AI translation"""
    
    def __init__(self):
        self.model = None
        self.api_key = None
    
    def _get_config(self):
        """Lazy load configuration from Flask app context"""
        if not self.model:
            self.api_key = current_app.config['GEMINI_API_KEY']
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(current_app.config['GEMINI_MODEL'])
    
    def translate(self, text, source_lang, target_lang, emotion=None):
        """
        Translate text using Gemini AI
        
        Args:
            text: Text to translate
            source_lang: Source language name
            target_lang: Target language name
            emotion: Optional emotion to preserve in translation
            
        Returns:
            str: Translated text
        """
        self._get_config()
        
        if not text or not text.strip():
            current_app.logger.error("No text provided for translation")
            return ""
        
        try:
            emotion_instruction = ""
            if emotion and emotion != "neutral":
                emotion_instruction = f"The original text has a {emotion} emotional tone. Please preserve this emotional tone in the translation."
            
            prompt = f"""Translate the following text from {source_lang} to {target_lang}.
{emotion_instruction}
Original text: "{text}"

Please provide ONLY the translation without any additional explanation or commentary."""
            
            current_app.logger.info(f"Translating from {source_lang} to {target_lang}")
            
            response = self.model.generate_content(prompt)
            translated = response.text.strip()
            
            current_app.logger.info("Translation successful")
            
            return translated
            
        except Exception as e:
            current_app.logger.error(f"Translation error: {e}")
            return text  # Return original text on failure
    
    def translate_batch(self, texts, source_lang, target_lang):
        """
        Translate multiple texts in batch
        
        Args:
            texts: List of texts to translate
            source_lang: Source language name
            target_lang: Target language name
            
        Returns:
            list: List of translated texts
        """
        self._get_config()
        
        translations = []
        
        for text in texts:
            try:
                translated = self.translate(text, source_lang, target_lang)
                translations.append(translated)
            except Exception as e:
                current_app.logger.error(f"Batch translation error for text '{text[:50]}...': {e}")
                translations.append(text)  # Return original on failure
        
        return translations
    
    def translate_with_context(self, text, source_lang, target_lang, context=None):
        """
        Translate with additional context
        
        Args:
            text: Text to translate
            source_lang: Source language
            target_lang: Target language
            context: Additional context for better translation
            
        Returns:
            str: Translated text
        """
        self._get_config()
        
        try:
            context_instruction = ""
            if context:
                context_instruction = f"Context: {context}\n\n"
            
            prompt = f"""{context_instruction}Translate the following text from {source_lang} to {target_lang}.

Original text: "{text}"

Please provide ONLY the translation without any additional explanation."""
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            current_app.logger.error(f"Context translation error: {e}")
            return text
