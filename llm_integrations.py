"""
LLM Integration Module - Handles communication with Gemini, OpenRouter, and Groq
"""
import json
import google.generativeai as genai
from openai import OpenAI
from groq import Groq
from typing import Dict, Optional


class LLMProvider:
    """Base class for LLM providers"""

    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    def generate(self, system_prompt: str, user_prompt: str) -> Dict:
        """Generate response from LLM"""
        raise NotImplementedError


class GeminiProvider(LLMProvider):
    """Google Gemini LLM Provider"""

    def __init__(self, api_key: str, model: str):
        super().__init__(api_key, model)
        genai.configure(api_key=self.api_key)
        self.client = genai.GenerativeModel(model)

    def generate(self, system_prompt: str, user_prompt: str) -> Dict:
        """Generate response using Gemini"""
        try:
            full_prompt = f"{system_prompt}\n\n{user_prompt}"
            response = self.client.generate_content(full_prompt)

            # Extract JSON from response
            response_text = response.text.strip()

            # Remove markdown code blocks if present
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]

            return json.loads(response_text.strip())
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse JSON response: {str(e)}\nResponse: {response_text}")
        except Exception as e:
            raise Exception(f"Gemini API error: {str(e)}")


class OpenRouterProvider(LLMProvider):
    """OpenRouter LLM Provider"""

    def __init__(self, api_key: str, model: str):
        super().__init__(api_key, model)
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=self.api_key
        )

    def generate(self, system_prompt: str, user_prompt: str) -> Dict:
        """Generate response using OpenRouter"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )

            response_text = response.choices[0].message.content.strip()

            # Remove markdown code blocks if present
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]

            return json.loads(response_text.strip())
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse JSON response: {str(e)}\nResponse: {response_text}")
        except Exception as e:
            raise Exception(f"OpenRouter API error: {str(e)}")


class GroqProvider(LLMProvider):
    """Groq LLM Provider"""

    def __init__(self, api_key: str, model: str):
        super().__init__(api_key, model)
        self.client = Groq(api_key=self.api_key)

    def generate(self, system_prompt: str, user_prompt: str) -> Dict:
        """Generate response using Groq"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )

            response_text = response.choices[0].message.content.strip()

            # Remove markdown code blocks if present
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]

            return json.loads(response_text.strip())
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse JSON response: {str(e)}\nResponse: {response_text}")
        except Exception as e:
            raise Exception(f"Groq API error: {str(e)}")


class LLMManager:
    """Manages LLM provider selection and usage"""

    @staticmethod
    def get_provider(provider_name: str, api_key: str, model: str) -> LLMProvider:
        """
        Get appropriate LLM provider instance

        Args:
            provider_name: Name of the provider (gemini, openrouter, groq)
            api_key: API key for the provider
            model: Model name to use

        Returns:
            LLMProvider instance
        """
        providers = {
            "gemini": GeminiProvider,
            "openrouter": OpenRouterProvider,
            "groq": GroqProvider
        }

        provider_class = providers.get(provider_name.lower())
        if not provider_class:
            raise ValueError(f"Unsupported provider: {provider_name}")

        return provider_class(api_key, model)
