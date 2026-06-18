import logging
from app.config.settings import settings

logger = logging.getLogger(__name__)

class InferenceService:
    def __init__(self):
        self.use_mock = settings.USE_MOCK_MODEL
        if not self.use_mock:
            logger.info("Initializing HuggingFace model...", extra={"model": settings.MODEL_NAME})
            try:
                from transformers import pipeline
                self.classifier = pipeline("sentiment-analysis", model=settings.MODEL_NAME)
            except Exception as e:
                logger.error(f"Failed to load model: {e}. Falling back to mock.", extra={"error": str(e)})
                self.use_mock = True

    def predict(self, text: str) -> dict:
        if self.use_mock:
            return {"prediction": "safe", "confidence": 0.95}
        
        try:
            result = self.classifier(text)[0]
            prediction = result['label'].lower()
            confidence = result['score']
            return {"prediction": prediction, "confidence": confidence}
        except Exception as e:
            logger.error(f"Prediction failed: {e}", extra={"error": str(e)})
            raise ValueError(str(e))

inference_service = InferenceService()
