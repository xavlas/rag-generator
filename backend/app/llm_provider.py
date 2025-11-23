"""
LLM Provider - Support for Ollama and OpenAI
"""
import os
import requests
from typing import Optional


class OllamaProvider:
    """Ollama local LLM provider"""
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "mistral"):
        """
        Initialize Ollama provider
        
        Args:
            base_url: Ollama server URL
            model: Model name (mistral, llama2, neural-chat, etc.)
        """
        self.base_url = base_url
        self.model = model
        self.endpoint = f"{base_url}/api/generate"
    
    def is_available(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def generate(self, prompt: str, temperature: float = 0.7, max_tokens: int = 500) -> str:
        """
        Generate text using Ollama
        
        Args:
            prompt: Input prompt
            temperature: Sampling temperature
            max_tokens: Max tokens to generate
            
        Returns:
            Generated text
        """
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "temperature": temperature,
                "num_predict": max_tokens,
                "stream": False
            }
            
            response = requests.post(self.endpoint, json=payload, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            return result.get("response", "").strip()
        
        except Exception as e:
            raise Exception(f"Ollama error: {str(e)}")


class OpenAIProvider:
    """OpenAI LLM provider"""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        """
        Initialize OpenAI provider
        
        Args:
            api_key: OpenAI API key
            model: Model name
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
    
    def is_available(self) -> bool:
        """Check if API key is configured"""
        return bool(self.api_key)
    
    def generate(self, prompt: str, temperature: float = 0.7, max_tokens: int = 500) -> str:
        """
        Generate text using OpenAI
        
        Args:
            prompt: Input prompt
            temperature: Sampling temperature
            max_tokens: Max tokens to generate
            
        Returns:
            Generated text
        """
        try:
            from openai import OpenAI
            
            client = OpenAI(api_key=self.api_key)
            
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that answers questions based on provided context."},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            raise Exception(f"OpenAI error: {str(e)}")


class LLMProvider:
    """Unified LLM Provider - tries Ollama first, falls back to OpenAI"""
    
    def __init__(self):
        """Initialize LLM Provider"""
        # Try Ollama first
        self.ollama = OllamaProvider(
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
            model=os.getenv("OLLAMA_MODEL", "mistral")
        )
        
        # Fallback to OpenAI
        self.openai = OpenAIProvider(
            api_key=os.getenv("OPENAI_API_KEY"),
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        )
        
        self.provider = None
        self._select_provider()
    
    def _select_provider(self):
        """Select best available provider"""
        if self.ollama.is_available():
            self.provider = self.ollama
            print(f"✅ Using Ollama ({self.ollama.model})")
        elif self.openai.is_available():
            self.provider = self.openai
            print(f"✅ Using OpenAI ({self.openai.model})")
        else:
            print("⚠️  No LLM provider available. Will use fallback mode.")
            self.provider = None
    
    def generate(self, prompt: str, temperature: float = 0.7, max_tokens: int = 500) -> str:
        """
        Generate text using available provider
        
        Args:
            prompt: Input prompt
            temperature: Sampling temperature
            max_tokens: Max tokens to generate
            
        Returns:
            Generated text
        """
        if self.provider:
            try:
                return self.provider.generate(prompt, temperature, max_tokens)
            except Exception as e:
                print(f"Error with {self.provider.__class__.__name__}: {e}")
                return self._fallback_response()
        else:
            return self._fallback_response()
    
    def _fallback_response(self) -> str:
        """Fallback response when no provider available"""
        return "No LLM provider available. Please configure Ollama or OpenAI API key."
