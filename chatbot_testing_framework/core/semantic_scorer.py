"""
Semantic similarity scoring module for chatbot testing.
"""

import re
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from loguru import logger

from ..models.test_config import SemanticConfig
from ..models.test_result import SemanticScore


class SemanticScorer:
    """Semantic similarity scorer for chatbot responses."""
    
    def __init__(self, config: SemanticConfig):
        """Initialize semantic scorer with configuration."""
        self.config = config
        self.model = None
        self._load_model()
        
    def _load_model(self):
        """Load the sentence transformer model."""
        try:
            logger.info(f"Loading sentence transformer model: {self.config.model_name}")
            self.model = SentenceTransformer(self.config.model_name)
            logger.info("Model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load model {self.config.model_name}: {e}")
            # Fallback to a more basic model
            try:
                self.model = SentenceTransformer('all-MiniLM-L6-v2')
                logger.info("Fallback model loaded")
            except Exception as e2:
                logger.error(f"Failed to load fallback model: {e2}")
                raise
                
    def calculate_similarity(self, response: str, reference_answers: List[str]) -> SemanticScore:
        """
        Calculate semantic similarity between response and reference answers.
        
        Args:
            response: Bot response to evaluate
            reference_answers: List of reference answers
            
        Returns:
            SemanticScore object with similarity details
        """
        if not self.model:
            raise RuntimeError("Model not loaded")
            
        if not reference_answers:
            return SemanticScore(
                score=0.0,
                reference_answer="",
                model_used=self.config.model_name,
                threshold=self.config.similarity_threshold
            )
            
        try:
            # Clean and preprocess texts
            response_clean = self._preprocess_text(response)
            references_clean = [self._preprocess_text(ref) for ref in reference_answers]
            
            # Calculate embeddings
            response_embedding = self.model.encode([response_clean])
            reference_embeddings = self.model.encode(references_clean)
            
            # Calculate cosine similarities
            similarities = cosine_similarity(response_embedding, reference_embeddings)[0]
            
            # Find best match
            best_idx = np.argmax(similarities)
            best_score = similarities[best_idx]
            best_reference = reference_answers[best_idx]
            
            logger.info(f"Similarity score: {best_score:.3f} (threshold: {self.config.similarity_threshold})")
            
            return SemanticScore(
                score=float(best_score),
                reference_answer=best_reference,
                model_used=self.config.model_name,
                threshold=self.config.similarity_threshold
            )
            
        except Exception as e:
            logger.error(f"Error calculating similarity: {e}")
            return SemanticScore(
                score=0.0,
                reference_answer="",
                model_used=self.config.model_name,
                threshold=self.config.similarity_threshold
            )
            
    def _preprocess_text(self, text: str) -> str:
        """Preprocess text for better similarity calculation."""
        if not text:
            return ""
            
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,!?;:]', '', text)
        
        # Remove multiple consecutive punctuation
        text = re.sub(r'[.,!?;:]{2,}', '.', text)
        
        return text.strip()
        
    def evaluate_response_quality(self, response: str, reference_answers: List[str], 
                                 context: Optional[str] = None) -> Dict[str, Any]:
        """
        Comprehensive evaluation of response quality.
        
        Args:
            response: Bot response to evaluate
            reference_answers: List of reference answers
            context: Optional conversation context
            
        Returns:
            Dictionary with quality metrics
        """
        try:
            # Basic semantic similarity
            semantic_score = self.calculate_similarity(response, reference_answers)
            
            # Additional quality metrics
            metrics = {
                "semantic_similarity": semantic_score.score,
                "passes_threshold": semantic_score.score >= self.config.similarity_threshold,
                "response_length": len(response),
                "reference_length": len(reference_answers[0]) if reference_answers else 0,
                "length_ratio": len(response) / len(reference_answers[0]) if reference_answers and reference_answers[0] else 0,
                "has_content": bool(response.strip()),
                "is_complete": self._is_complete_response(response),
                "contains_structured_data": self._contains_structured_data(response),
                "context_relevance": self._calculate_context_relevance(response, context) if context else 0.0
            }
            
            # Overall quality score (weighted combination)
            quality_score = self._calculate_overall_quality(metrics)
            metrics["overall_quality"] = quality_score
            
            logger.info(f"Response quality evaluation completed. Overall score: {quality_score:.3f}")
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error evaluating response quality: {e}")
            return {
                "semantic_similarity": 0.0,
                "passes_threshold": False,
                "overall_quality": 0.0,
                "error": str(e)
            }
            
    def _is_complete_response(self, response: str) -> bool:
        """Check if response appears complete."""
        if not response.strip():
            return False
            
        # Check for common incomplete indicators
        incomplete_indicators = [
            "I'm sorry, I can't",
            "I don't understand",
            "I need more information",
            "Could you please",
            "I'm not sure",
            "..."
        ]
        
        response_lower = response.lower()
        for indicator in incomplete_indicators:
            if indicator in response_lower:
                return False
                
        # Check if response ends with proper punctuation
        return response.strip()[-1] in ".!?"
        
    def _contains_structured_data(self, response: str) -> bool:
        """Check if response contains structured data (dates, numbers, URLs, etc.)."""
        patterns = [
            r'\d{4}-\d{2}-\d{2}',  # Dates
            r'\d+\.\d+',  # Decimal numbers
            r'https?://\S+',  # URLs
            r'\$\d+',  # Currency
            r'\b\d{3}-\d{3}-\d{4}\b',  # Phone numbers
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'  # Email
        ]
        
        for pattern in patterns:
            if re.search(pattern, response):
                return True
                
        return False
        
    def _calculate_context_relevance(self, response: str, context: str) -> float:
        """Calculate how relevant the response is to the context."""
        if not context:
            return 0.0
            
        try:
            # Calculate similarity between response and context
            response_embedding = self.model.encode([response])
            context_embedding = self.model.encode([context])
            
            similarity = cosine_similarity(response_embedding, context_embedding)[0][0]
            return float(similarity)
            
        except Exception as e:
            logger.warning(f"Error calculating context relevance: {e}")
            return 0.0
            
    def _calculate_overall_quality(self, metrics: Dict[str, Any]) -> float:
        """Calculate overall quality score from individual metrics."""
        weights = {
            "semantic_similarity": 0.4,
            "has_content": 0.2,
            "is_complete": 0.2,
            "context_relevance": 0.1,
            "contains_structured_data": 0.1
        }
        
        score = 0.0
        total_weight = 0.0
        
        for metric, weight in weights.items():
            if metric in metrics:
                value = metrics[metric]
                if isinstance(value, bool):
                    value = 1.0 if value else 0.0
                score += value * weight
                total_weight += weight
                
        return score / total_weight if total_weight > 0 else 0.0
        
    def batch_evaluate(self, test_cases: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Evaluate multiple test cases in batch.
        
        Args:
            test_cases: List of test cases with 'response' and 'reference_answers' keys
            
        Returns:
            List of evaluation results
        """
        results = []
        
        for i, test_case in enumerate(test_cases):
            try:
                logger.info(f"Evaluating test case {i+1}/{len(test_cases)}")
                
                response = test_case.get('response', '')
                reference_answers = test_case.get('reference_answers', [])
                context = test_case.get('context')
                
                evaluation = self.evaluate_response_quality(response, reference_answers, context)
                evaluation['test_case_id'] = i
                results.append(evaluation)
                
            except Exception as e:
                logger.error(f"Error evaluating test case {i}: {e}")
                results.append({
                    'test_case_id': i,
                    'error': str(e),
                    'semantic_similarity': 0.0,
                    'passes_threshold': False
                })
                
        return results
        
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model."""
        if not self.model:
            return {"error": "Model not loaded"}
            
        try:
            return {
                "model_name": self.config.model_name,
                "max_seq_length": getattr(self.model, 'max_seq_length', 'unknown'),
                "embedding_dimension": getattr(self.model, 'get_sentence_embedding_dimension', lambda: 'unknown')(),
                "similarity_threshold": self.config.similarity_threshold,
                "use_multiple_references": self.config.use_multiple_references
            }
        except Exception as e:
            logger.error(f"Error getting model info: {e}")
            return {"error": str(e)}
