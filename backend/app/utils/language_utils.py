from flask import current_app

class LanguageUtils:
    """Utility functions for language handling"""
    
    @staticmethod
    def get_language_code(language_name):
        """
        Get language code from language name
        
        Args:
            language_name: Language name (e.g., 'english', 'spanish')
            
        Returns:
            str: Language code (e.g., 'en', 'es')
        """
        languages = current_app.config['SUPPORTED_LANGUAGES']
        return languages.get(language_name.lower(), 'en')
    
    @staticmethod
    def get_language_name(language_code):
        """
        Get language name from language code
        
        Args:
            language_code: Language code (e.g., 'en', 'es')
            
        Returns:
            str: Language name (e.g., 'english', 'spanish')
        """
        languages = current_app.config['SUPPORTED_LANGUAGES']
        
        for name, code in languages.items():
            if code == language_code:
                return name
        
        return 'english'
    
    @staticmethod
    def is_supported_language(language_name):
        """
        Check if language is supported
        
        Args:
            language_name: Language name to check
            
        Returns:
            bool: True if supported, False otherwise
        """
        languages = current_app.config['SUPPORTED_LANGUAGES']
        return language_name.lower() in languages
    
    @staticmethod
    def get_all_languages():
        """
        Get all supported languages
        
        Returns:
            dict: Dictionary of language names and codes
        """
        return current_app.config['SUPPORTED_LANGUAGES'].copy()
    
    @staticmethod
    def validate_language_pair(source_lang, target_lang):
        """
        Validate source and target language pair
        
        Args:
            source_lang: Source language name
            target_lang: Target language name
            
        Returns:
            tuple: (bool, str) - (is_valid, error_message)
        """
        if source_lang != 'auto' and not LanguageUtils.is_supported_language(source_lang):
            return False, f"Source language '{source_lang}' not supported"
        
        if not LanguageUtils.is_supported_language(target_lang):
            return False, f"Target language '{target_lang}' not supported"
        
        return True, None
