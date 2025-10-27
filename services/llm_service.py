"""
LLM Service: Local language model for vulnerability analysis and reasoning
"""

import logging
from typing import Dict, List, Optional, Any
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from config.settings import LLM_MODEL, PROMPTS

logger = logging.getLogger(__name__)


class LLMService:
    """Service for local LLM-based vulnerability reasoning"""

    def __init__(self, model_name: str = LLM_MODEL):
        """
        Initialize the LLM

        Args:
            model_name: Name of the model from HuggingFace
        """
        try:
            self.model_name = model_name
            self.device = "mps" if torch.backends.mps.is_available() else "cpu"
            
            logger.info(f"Loading LLM: {model_name}")
            logger.info(f"Using device: {self.device}")
            
            # Load tokenizer and model with optimizations
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                device_map="auto",
                low_cpu_mem_usage=True
            )
            
            self.model.eval()
            logger.info(f"Loaded LLM successfully")
        except Exception as e:
            logger.error(f"Failed to load LLM: {e}")
            raise

    def generate_response(self, prompt: str, max_length: int = 256, 
                         temperature: float = 0.7) -> str:
        """
        Generate text response from the LLM

        Args:
            prompt: Input prompt
            max_length: Maximum length of generated text
            temperature: Sampling temperature

        Returns:
            Generated text
        """
        try:
            inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_length=max_length,
                    temperature=temperature,
                    top_p=0.95,
                    do_sample=True
                )
            
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            # Remove the prompt from the response
            response = response[len(prompt):].strip()
            return response
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return ""

    def analyze_vulnerability(self, code: str, vuln_type: str, 
                            context: List[Dict] = None) -> Dict[str, Any]:
        """
        Analyze code for a specific vulnerability type

        Args:
            code: Code snippet to analyze
            vuln_type: Type of vulnerability to check
            context: Retrieved similar examples from vector DB

        Returns:
            Dictionary with analysis results
        """
        try:
            if vuln_type not in PROMPTS:
                logger.warning(f"Unknown vulnerability type: {vuln_type}")
                return {"error": f"Unknown vulnerability type: {vuln_type}"}

            # Build context string from similar examples
            context_str = ""
            if context:
                context_str = "\n\nSimilar vulnerable examples:\n"
                for i, example in enumerate(context[:3], 1):
                    context_str += f"\nExample {i}:\n"
                    context_str += f"Code: {example.get('payload', {}).get('code', '')}\n"
                    context_str += f"Type: {example.get('payload', {}).get('vulnerability_type', '')}\n"

            # Generate explanation
            explain_prompt = PROMPTS[vuln_type]["explain"].format(code=code) + context_str
            explanation = self.generate_response(explain_prompt, max_length=512)

            # Generate fix suggestion
            fix_prompt = PROMPTS[vuln_type]["fix"].format(code=code)
            fix_suggestion = self.generate_response(fix_prompt, max_length=512)

            # Assess risk level
            risk_prompt = PROMPTS[vuln_type]["risk"].format(code=code)
            risk_response = self.generate_response(risk_prompt, max_length=100)

            return {
                "vulnerability_type": vuln_type,
                "explanation": explanation,
                "fix_suggestion": fix_suggestion,
                "risk_level": self._extract_risk_level(risk_response)
            }
        except Exception as e:
            logger.error(f"Error analyzing vulnerability: {e}")
            return {"error": str(e)}

    def classify_vulnerability(self, code: str) -> Dict[str, Any]:
        """
        Classify what type of vulnerability a code snippet contains

        Args:
            code: Code snippet to classify

        Returns:
            Dictionary with classification results
        """
        try:
            from config.settings import VULNERABILITY_TYPES
            
            classification_prompt = f"""Analyze this code and identify if it contains vulnerabilities.
Code:
{code}

Possible vulnerability types: {', '.join(VULNERABILITY_TYPES)}

Respond with JSON: {{"vulnerability_type": "type or null", "confidence": 0.0-1.0, "reason": "brief explanation"}}
"""
            
            response = self.generate_response(classification_prompt, max_length=200)
            
            # Parse response (simplified - in production use proper JSON parsing)
            return {
                "classification": response,
                "raw_response": response
            }
        except Exception as e:
            logger.error(f"Error classifying vulnerability: {e}")
            return {"error": str(e)}

    def _extract_risk_level(self, response: str) -> str:
        """Extract risk level from LLM response"""
        response_upper = response.upper()
        if "HIGH" in response_upper:
            return "HIGH"
        elif "MEDIUM" in response_upper:
            return "MEDIUM"
        elif "LOW" in response_upper:
            return "LOW"
        else:
            return "UNKNOWN"

    def batch_analyze(self, codes: List[str], vuln_type: str) -> List[Dict]:
        """
        Analyze multiple code snippets

        Args:
            codes: List of code snippets
            vuln_type: Type of vulnerability

        Returns:
            List of analysis results
        """
        results = []
        for code in codes:
            result = self.analyze_vulnerability(code, vuln_type)
            results.append(result)
        return results
