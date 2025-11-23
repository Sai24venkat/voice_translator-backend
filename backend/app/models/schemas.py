from typing import Dict, Any, Optional, List
from pydantic import BaseModel, validator, Field

class TextTranslationRequest(BaseModel):
    """Schema for text translation request"""
    text: str = Field(..., min_length=1, max_length=5000)
    source_language: str = Field(default='english')
    target_language: str
    detect_emotion: bool = Field(default=False)
    generate_audio: bool = Field(default=False)
    
    @validator('text')
    def text_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Text cannot be empty')
        return v
    
    @validator('source_language', 'target_language')
    def validate_language(cls, v):
        if not v or not v.strip():
            raise ValueError('Language cannot be empty')
        return v.lower().strip()

class AudioTranslationRequest(BaseModel):
    """Schema for audio translation request"""
    source_language: str = Field(default='english')
    target_language: str
    detect_emotion: bool = Field(default=False)
    generate_audio: bool = Field(default=False)

class BatchTranslationItem(BaseModel):
    """Schema for single batch translation item"""
    text: str = Field(..., min_length=1, max_length=5000)
    source_language: str = Field(default='auto')
    target_language: str

class BatchTranslationRequest(BaseModel):
    """Schema for batch translation request"""
    items: List[BatchTranslationItem] = Field(..., min_items=1, max_items=20)

class LanguageDetectionRequest(BaseModel):
    """Schema for language detection request"""
    text: str = Field(..., min_length=1, max_length=5000)

def validate_request(data: Dict[str, Any], schema: type[BaseModel]) -> Dict[str, Any]:
    """
    Validate request data against schema
    
    Args:
        data: Request data dictionary
        schema: Pydantic schema class
        
    Returns:
        dict: Validated data
        
    Raises:
        ValueError: If validation fails
    """
    try:
        validated = schema(**data)
        return validated.dict()
    except Exception as e:
        raise ValueError(f"Validation error: {str(e)}")
