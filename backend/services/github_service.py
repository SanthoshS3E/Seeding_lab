"""
GitHub API service for fetching issue data.
"""
import requests
from typing import Dict, Optional


class GitHubService:
    """Service to interact with GitHub API and fetch issue information."""
    
    BASE_URL = "https://api.github.com/repos"
    
    @staticmethod
    def extract_repo_info(repo_url: str) -> Optional[Dict[str, str]]:
        """
        Extract owner and repo name from GitHub URL.
        
        Args:
            repo_url: GitHub repository URL (e.g., https://github.com/owner/repo)
            
        Returns:
            Dict with 'owner' and 'repo' keys, or None if invalid
        """
        try:
            # Remove trailing slash and extract path
            repo_url = repo_url.rstrip('/')
            
            # Handle different URL formats
            if 'github.com' in repo_url:
                parts = repo_url.split('github.com/')[-1].split('/')
                if len(parts) >= 2:
                    return {
                        'owner': parts[0],
                        'repo': parts[1]
                    }
            elif '/' in repo_url and 'github.com' not in repo_url:
                # Handle format: owner/repo
                parts = repo_url.split('/')
                if len(parts) >= 2:
                    return {
                        'owner': parts[0],
                        'repo': parts[1]
                    }
        except Exception:
            pass
        
        return None
    
    @staticmethod
    def fetch_issue(repo_url: str, issue_number: int) -> Dict:
        """
        Fetch issue title, body, and comments from GitHub API.
        
        Args:
            repo_url: GitHub repository URL
            issue_number: Issue number to fetch
            
        Returns:
            Dict containing issue data:
            {
                'title': str,
                'body': str,
                'comments': list of comment strings
            }
            
        Raises:
            Exception: If API request fails or issue not found
        """
        repo_info = GitHubService.extract_repo_info(repo_url)
        if not repo_info:
            raise ValueError("Invalid repository URL format")
        
        owner = repo_info['owner']
        repo = repo_info['repo']
        
        # Fetch issue details
        issue_url = f"{GitHubService.BASE_URL}/{owner}/{repo}/issues/{issue_number}"
        headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'AI-GitHub-Issue-Assistant'
        }
        
        response = requests.get(issue_url, headers=headers, timeout=10)
        
        if response.status_code == 404:
            raise ValueError(f"Issue #{issue_number} not found in repository {owner}/{repo}")
        elif response.status_code != 200:
            raise Exception(f"GitHub API error: {response.status_code} - {response.text}")
        
        issue_data = response.json()
        
        # Fetch comments
        comments_url = f"{GitHubService.BASE_URL}/{owner}/{repo}/issues/{issue_number}/comments"
        comments_response = requests.get(comments_url, headers=headers, timeout=10)
        
        comments = []
        if comments_response.status_code == 200:
            comments_data = comments_response.json()
            comments = [comment.get('body', '') for comment in comments_data if comment.get('body')]
        
        return {
            'title': issue_data.get('title', ''),
            'body': issue_data.get('body', '') or '',
            'comments': comments
        }



