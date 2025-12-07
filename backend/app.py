"""
Flask application for AI-Powered GitHub Issue Assistant.
"""
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import sys
from pathlib import Path

# Add backend directory to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from services.github_service import GitHubService
from services.llm_service import LLMService
from utils import validate_json_structure, format_error_response, format_success_response

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend requests

# Path to frontend directory
frontend_dir = backend_dir.parent / 'frontend'

# Initialize services
github_service = GitHubService()
llm_service = LLMService(
    model_name=os.getenv('HF_MODEL_NAME'),
    api_key=os.getenv('HUGGINGFACE_API_KEY')
)


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'healthy'}), 200


@app.route('/analyze', methods=['POST'])
def analyze_issue():
    """
    Analyze a GitHub issue.
    
    Expected JSON payload:
    {
        "repo_url": "https://github.com/owner/repo",
        "issue_number": 123
    }
    
    Returns:
        JSON response with analysis:
        {
            "summary": "...",
            "type": "...",
            "priority_score": "...",
            "suggested_labels": [...],
            "potential_impact": "..."
        }
    """
    try:
        # Validate request
        if not request.is_json:
            response, status = format_error_response("Request must be JSON", 400)
            return jsonify(response), status
        
        data = request.get_json()
        
        repo_url = data.get('repo_url')
        issue_number = data.get('issue_number')
        
        if not repo_url:
            response, status = format_error_response("Missing 'repo_url' field", 400)
            return jsonify(response), status
        
        if issue_number is None:
            response, status = format_error_response("Missing 'issue_number' field", 400)
            return jsonify(response), status
        
        try:
            issue_number = int(issue_number)
        except (ValueError, TypeError):
            response, status = format_error_response("'issue_number' must be a valid integer", 400)
            return jsonify(response), status
        
        # Fetch issue data from GitHub
        try:
            issue_data = github_service.fetch_issue(repo_url, issue_number)
        except ValueError as e:
            response, status = format_error_response(str(e), 404)
            return jsonify(response), status
        except Exception as e:
            response, status = format_error_response(f"GitHub API error: {str(e)}", 500)
            return jsonify(response), status
        
        # Analyze issue with LLM
        try:
            analysis = llm_service.analyze_issue(
                repo_url=repo_url,
                issue_title=issue_data['title'],
                issue_body=issue_data['body'],
                issue_comments=issue_data['comments']
            )
            
            # Validate response structure
            if not validate_json_structure(analysis):
                response, status = format_error_response("Invalid analysis structure from LLM", 500)
                return jsonify(response), status
            
            response, status = format_success_response(analysis)
            return jsonify(response), status
            
        except Exception as e:
            response, status = format_error_response(f"LLM analysis error: {str(e)}", 500)
            return jsonify(response), status
    
    except Exception as e:
        response, status = format_error_response(f"Unexpected error: {str(e)}", 500)
        return jsonify(response), status


@app.route('/')
def serve_index():
    """Serve the main HTML page."""
    return send_from_directory(frontend_dir, 'index.html')


@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files (CSS, JS, etc.)."""
    return send_from_directory(frontend_dir, filename)


if __name__ == '__main__':
    # Run Flask app
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV') == 'development'
    
    app.run(host='0.0.0.0', port=port, debug=debug)

