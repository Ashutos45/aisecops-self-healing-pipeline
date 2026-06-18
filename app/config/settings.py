import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Secure Self-Healing AI Inference Platform"
    VERSION: str = "1.0.0"
    
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    
    USE_MOCK_MODEL: bool = os.getenv("USE_MOCK_MODEL", "false").lower() == "true"
    MODEL_NAME: str = "distilbert-base-uncased-finetuned-sst-2-english"
    
    THREAT_THRESHOLD: float = 0.60
    
    # Remediation Thresholds (attacks per minute)
    REMEDIATION_ISOLATE_THRESHOLD: int = 10
    REMEDIATION_ROLLBACK_THRESHOLD: int = 25
    REMEDIATION_EMERGENCY_THRESHOLD: int = 50
    
    class Config:
        case_sensitive = True

settings = Settings()
