"""
Configuration management for the semantic topic mapping system.
"""
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

class Config:
    """Application configuration"""
    
    # API Configuration
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-pro-latest")
    
    # Paths
    BASE_DIR = Path(__file__).parent.parent
    DATA_DIR = BASE_DIR / "data"
    OUTPUT_DIR = BASE_DIR / "output"
    
    # Topic Pattern Configurations
    TOPIC_PATTERNS = [
        # Standard numbered topics: 1, 2, 3, etc.
        r'(?:^|\n)\s*(?:Topic\s+)?(\d+)(?:\.|:|\s)',
        # Decimal topics: 1.1, 1.2, 5.3.2, etc.
        r'(?:^|\n)\s*(?:Topic\s+)?(\d+(?:\.\d+)+)(?:\.|:|\s)',
        # Letter subtopics: 5.1.a, 5.1.b, etc.
        r'(?:^|\n)\s*(?:Topic\s+)?(\d+(?:\.\d+)*\.[a-z])(?:\.|:|\s)',
        # Roman numeral topics: I, II, III, etc.
        r'(?:^|\n)\s*(?:Topic\s+)?([IVX]+)(?:\.|:|\s)',
    ]
    
    # Cross-reference patterns
    CROSS_REF_PATTERNS = [
        r'(?:see|refer to|as in|mentioned in|detailed in|discussed in)\s+(?:Topic\s+)?(\d+(?:\.\d+)*(?:\.[a-z])?)',
        r'(?:Topic\s+)?(\d+(?:\.\d+)*(?:\.[a-z])?)\s+(?:above|below)',
        r'(?:as per|according to)\s+(?:Topic\s+)?(\d+(?:\.\d+)*(?:\.[a-z])?)',
    ]
    
    # Ensure directories exist
    @classmethod
    def ensure_directories(cls):
        """Create necessary directories if they don't exist"""
        cls.DATA_DIR.mkdir(exist_ok=True)
        cls.OUTPUT_DIR.mkdir(exist_ok=True)
    
    @classmethod
    def validate(cls):
        """Validate configuration"""
        if not cls.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not set in .env file")
        
        cls.ensure_directories()

config = Config()
