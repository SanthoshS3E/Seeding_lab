/**
 * Frontend JavaScript for AI-Powered GitHub Issue Assistant
 */

const API_BASE_URL = 'http://localhost:5000'; // Backend URL

// DOM Elements
const form = document.getElementById('issueForm');
const submitBtn = document.getElementById('submitBtn');
const submitText = document.getElementById('submitText');
const loadingSpinner = document.getElementById('loadingSpinner');
const errorMessage = document.getElementById('errorMessage');
const results = document.getElementById('results');

// Result display elements
const jsonOutputEl = document.getElementById('jsonOutput');

/**
 * Show loading state
 */
function setLoading(isLoading) {
    if (isLoading) {
        submitBtn.disabled = true;
        submitText.textContent = 'Analyzing...';
        loadingSpinner.classList.remove('hidden');
        errorMessage.classList.add('hidden');
        results.classList.add('hidden');
    } else {
        submitBtn.disabled = false;
        submitText.textContent = 'Analyze Issue';
        loadingSpinner.classList.add('hidden');
    }
}

/**
 * Show error message
 */
function showError(message) {
    errorMessage.textContent = message;
    errorMessage.classList.remove('hidden');
    results.classList.add('hidden');
}

/**
 * Hide error message
 */
function hideError() {
    errorMessage.classList.add('hidden');
}

/**
 * Display analysis results
 */
function displayResults(data) {
    // Validate data structure
    if (!data || typeof data !== 'object') {
        showError('Invalid response format from server');
        return;
    }

    // Display JSON output
    jsonOutputEl.textContent = JSON.stringify(data, null, 2);

    // Show results
    results.classList.remove('hidden');
    hideError();

    // Scroll to results
    results.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

/**
 * Validate repository URL format
 */
function validateRepoUrl(url) {
    if (!url || typeof url !== 'string') {
        return false;
    }
    
    // Basic validation - should contain github.com
    const trimmed = url.trim();
    return trimmed.includes('github.com') || trimmed.includes('/');
}

/**
 * Handle form submission
 */
async function handleSubmit(event) {
    event.preventDefault();
    
    // Get form values
    const repoUrl = document.getElementById('repoUrl').value.trim();
    const issueNumber = document.getElementById('issueNumber').value.trim();

    // Validate inputs
    if (!repoUrl) {
        showError('Please enter a GitHub repository URL');
        return;
    }

    if (!validateRepoUrl(repoUrl)) {
        showError('Please enter a valid GitHub repository URL (e.g., https://github.com/owner/repo)');
        return;
    }

    if (!issueNumber || isNaN(parseInt(issueNumber)) || parseInt(issueNumber) < 1) {
        showError('Please enter a valid issue number (must be a positive integer)');
        return;
    }

    // Set loading state
    setLoading(true);
    hideError();

    // Prepare request payload
    const payload = {
        repo_url: repoUrl,
        issue_number: parseInt(issueNumber)
    };

    try {
        // Send request to backend
        const response = await fetch(`${API_BASE_URL}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        // Check for errors
        if (!response.ok) {
            const errorMsg = data.error || `Server error: ${response.status}`;
            showError(errorMsg);
            setLoading(false);
            return;
        }

        // Display results
        displayResults(data);
        setLoading(false);

    } catch (error) {
        console.error('Error:', error);
        
        // Handle different error types
        if (error.name === 'TypeError' && error.message.includes('fetch')) {
            showError('Cannot connect to server. Make sure the backend is running on http://localhost:5000');
        } else {
            showError(`Network error: ${error.message}`);
        }
        
        setLoading(false);
    }
}

// Event Listeners
form.addEventListener('submit', handleSubmit);

// Initialize - hide error and results on page load
hideError();
results.classList.add('hidden');



