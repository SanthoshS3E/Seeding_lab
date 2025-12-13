# AI-Powered GitHub Issue Assistant

A full-stack application that analyzes GitHub issues using AI and displays the results in JSON format.


## 🚀 Quick Setup (Under 5 Minutes)

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- A web browser

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Set Up Environment Variables (Optional)

Create a `.env` file in the project root (optional, but recommended for better rate limits):

```bash
# Optional: Hugging Face API Key for better rate limits
HUGGINGFACE_API_KEY=your_api_key_here

# Optional: Custom Hugging Face model
HF_MODEL_NAME=gpt2

# Optional: Flask configuration
FLASK_ENV=development
PORT=5000
```

**Note:** The application works without an API key by using a mock response for analysis. For real LLM analysis, get a free API key at [Hugging Face](https://huggingface.co/settings/tokens).

### Step 3: Start the Backend

```bash
cd backend
python app.py
```

The backend will start on `http://localhost:5000`

### Step 4: Open the Frontend

1. Open `frontend/index.html` in your web browser
   - **Option A:** Double-click the file
   - **Option B:** Right-click → Open with → Your browser
   - **Option C:** Use a local server (recommended):
     ```bash
     # Using Python
     cd frontend
     python -m http.server 8000
     # Then open http://localhost:8000
     ```

### Step 5: Use the Application

1. Enter a GitHub repository URL (e.g., `https://github.com/facebook/react`)
2. Enter an issue number (e.g., `123`)
3. Click "Analyze Issue"
4. View the AI-generated analysis!

## 📁 Project Structure

```
ai-github-issue-assistant/
│── backend/
│   ├── app.py                 # Flask application
│   ├── utils.py               # Utility functions
│   ├── prompts/
│   │   └── issue_prompt.txt   # LLM prompt template
│   ├── services/
│   │   ├── github_service.py  # GitHub API integration
│   │   └── llm_service.py     # Hugging Face LLM integration
│   └── __init__.py
│
│── frontend/
│   ├── index.html             # Main HTML page
│   ├── styles.css             # Styling
│   └── script.js              # Frontend logic
│
│── requirements.txt           # Python dependencies
│── README.md                  # This file
```

## 🔧 How It Works

1. **User Input**: User provides GitHub repo URL and issue number
2. **GitHub API**: Backend fetches issue title, body, and comments
3. **LLM Analysis**: Hugging Face model analyzes the issue data
4. **Response**: Structured JSON with:
   - Summary
   - Type classification
   - Priority score (1-5)
   - Suggested labels
   - Potential impact

## 📡 API Endpoints

### POST `/analyze`

Analyze a GitHub issue.

**Request:**
```json
{
  "repo_url": "https://github.com/owner/repo",
  "issue_number": 123
}
```

**Response:**
```json
{
  "summary": "Issue summary...",
  "type": "Bug",
  "priority_score": "3 - Medium priority",
  "suggested_labels": ["bug", "high-priority"],
  "potential_impact": "Impact description...",
  "recommended_action": "Simple actionable next step..."
}
```

### GET `/health`

Health check endpoint.

## 🛠️ Troubleshooting

### Backend won't start
- Make sure Python 3.8+ is installed
- Check that all dependencies are installed: `pip install -r requirements.txt`
- Verify port 5000 is not in use

### "Cannot connect to server" error
- Ensure the backend is running on `http://localhost:5000`
- Check browser console for CORS errors
- If using a local server for frontend, update `API_BASE_URL` in `script.js`

### "Model is loading" error
- Hugging Face models may take 30-60 seconds to load on first use
- Wait a moment and try again
- Consider using a Hugging Face API key for faster access

### Issue not found
- Verify the repository URL is correct
- Ensure the issue number exists
- Check that the repository is public

## 🔑 Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `HUGGINGFACE_API_KEY` | Hugging Face API key | No | None |
| `HF_MODEL_NAME` | Hugging Face model name | No | `mistralai/Mistral-7B-Instruct-v0.2` |
| `FLASK_ENV` | Flask environment | No | `production` |
| `PORT` | Backend port | No | `5000` |

## 📝 Notes

- The application works with **public repositories only**
- The frontend displays analysis results in JSON format only
- The application provides mock analysis without an API key; real LLM analysis requires a Hugging Face API key
- First-time model loading may take 30-60 seconds
- Rate limits apply without a Hugging Face API key
- All analysis is performed server-side for security

## 🎯 Features

- ✅ Clean, modern UI
- ✅ Real-time loading states
- ✅ Comprehensive error handling
- ✅ Responsive design
- ✅ Structured JSON responses
- ✅ GitHub API integration
- ✅ Hugging Face LLM integration

## 📄 License

This project is created for the Seedling Labs Engineering Intern Craft Case.

---





