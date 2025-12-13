"""
LLM service for calling Hugging Face Inference API.
"""
import os
import json
import requests
from typing import Dict, Optional
from pathlib import Path


class LLMService:
    """Service to interact with Hugging Face Inference API."""
    
    # Hugging Face Inference API endpoint
    HF_API_URL = "https://router.huggingface.co/models"
    
    # Default model - using a free general-purpose model
    DEFAULT_MODEL = "gpt2"
    
    def __init__(self, model_name: Optional[str] = None, api_key: Optional[str] = None):
        """
        Initialize LLM service.
        
        Args:
            model_name: Hugging Face model name (default: Mistral-7B-Instruct)
            api_key: Hugging Face API key (optional, but recommended for rate limits)
        """
        self.model_name = model_name or self.DEFAULT_MODEL
        self.api_key = api_key or os.getenv('HUGGINGFACE_API_KEY')
        self.prompt_template = self._load_prompt_template()
    
    def _load_prompt_template(self) -> str:
        """Load the prompt template from file."""
        prompt_path = Path(__file__).parent.parent / 'prompts' / 'issue_prompt.txt'
        try:
            with open(prompt_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            raise Exception(f"Failed to load prompt template: {str(e)}")
    
    def _format_prompt(self, repo_url: str, issue_title: str, issue_body: str, issue_comments: list) -> str:
        """
        Format the prompt template with issue data.
        
        Args:
            repo_url: Repository URL
            issue_title: Issue title
            issue_body: Issue body
            issue_comments: List of comment strings
            
        Returns:
            Formatted prompt string
        """
        # Format comments
        comments_text = "\n".join([f"Comment {i+1}: {comment}" for i, comment in enumerate(issue_comments)])
        if not comments_text:
            comments_text = "No comments"
        
        # Replace placeholders
        prompt = self.prompt_template.replace('{{repo_url}}', repo_url)
        prompt = prompt.replace('{{issue_title}}', issue_title)
        prompt = prompt.replace('{{issue_body}}', issue_body or 'No body provided')
        prompt = prompt.replace('{{issue_comments}}', comments_text)
        
        return prompt
    
    def analyze_issue(self, repo_url: str, issue_title: str, issue_body: str, issue_comments: list) -> Dict:
        """
        Analyze issue using Hugging Face LLM.
        
        Args:
            repo_url: Repository URL
            issue_title: Issue title
            issue_body: Issue body
            issue_comments: List of comment strings
            
        Returns:
            Dict with analysis results:
            {
                'summary': str,
                'type': str,
                'priority_score': str,
                'suggested_labels': list,
                'potential_impact': str,
                'recommended_action': str
            }
            
        Raises:
            Exception: If API call fails or response is invalid
        """
        prompt = self._format_prompt(repo_url, issue_title, issue_body, issue_comments)

        if not self.api_key:
            # Mock response when no API key is provided - generate based on issue content
            issue_lower = issue_title.lower()
            if 'error' in issue_lower or 'fail' in issue_lower or 'crash' in issue_lower:
                recommended_action = 'Check application logs and error stack traces for detailed failure information.'
            elif 'performance' in issue_lower or 'slow' in issue_lower or 'lag' in issue_lower:
                recommended_action = 'Profile the application performance and identify bottlenecks using monitoring tools.'
            elif 'ui' in issue_lower or 'display' in issue_lower or 'render' in issue_lower:
                recommended_action = 'Inspect browser developer tools for CSS/JS errors and test on different browsers.'
            elif 'api' in issue_lower or 'endpoint' in issue_lower or 'request' in issue_lower:
                recommended_action = 'Verify API request/response formats and check network connectivity.'
            else:
                recommended_action = 'Gather more context about the issue and test in a development environment.'

            # Truncate summary to prevent overflow
            truncated_title = issue_title[:50] + '...' if len(issue_title) > 50 else issue_title

            return {
                'summary': f"User reports an issue with {truncated_title.lower()}.",
                'type': 'bug',
                'priority_score': '3 - Medium priority based on issue complexity',
                'suggested_labels': ['bug', 'enhancement', 'help-wanted'],
                'potential_impact': 'Affects user experience and functionality.',
                'recommended_action': recommended_action
            }

        # Prepare API request
        url = f"{self.HF_API_URL}/{self.model_name}"
        headers = {
            'Content-Type': 'application/json',
        }

        if self.api_key:
            headers['Authorization'] = f'Bearer {self.api_key}'

        payload = {
            'inputs': prompt,
            'parameters': {
                'max_new_tokens': 500,
                'temperature': 0.3,
                'return_full_text': False
            }
        }

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)

            if response.status_code != 200:
                error_msg = response.text
                if response.status_code == 503:
                    error_msg = "Model is loading. Please try again in a few moments."
                raise Exception(f"Hugging Face API error ({response.status_code}): {error_msg}")

            result = response.json()

            # Extract generated text
            if isinstance(result, list) and len(result) > 0:
                generated_text = result[0].get('generated_text', '')
            elif isinstance(result, dict):
                generated_text = result.get('generated_text', '')
            else:
                generated_text = str(result)

            # Parse JSON from response
            # Try to extract JSON from the response
            json_text = self._extract_json(generated_text)

            if not json_text:
                raise Exception("LLM did not return valid JSON format")

            analysis = json.loads(json_text)

            # Validate required fields
            required_fields = ['summary', 'type', 'priority_score', 'suggested_labels', 'potential_impact', 'recommended_action']
            for field in required_fields:
                if field not in analysis:
                    raise Exception(f"Missing required field: {field}")

            return analysis

        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse JSON from LLM response: {str(e)}")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Network error calling Hugging Face API: {str(e)}")
    
    def _extract_json(self, text: str) -> Optional[str]:
        """
        Extract JSON from LLM response text.
        Handles cases where LLM adds extra text before/after JSON.
        """
        text = text.strip()
        
        # Try to find JSON object
        start_idx = text.find('{')
        end_idx = text.rfind('}')
        
        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            return text[start_idx:end_idx + 1]
        
        return None



