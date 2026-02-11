# LeetCode to GitHub Auto Uploader - Project Context

## 📋 Project Overview

This is an automated Python application that synchronizes accepted LeetCode submissions to a GitHub repository. It continuously polls LeetCode for new accepted solutions and automatically uploads them to GitHub, maintaining a deduplicated archive of your solved problems with proper organization and metadata.

### 🎯 Key Objectives
- Automatically fetch accepted LeetCode submissions
- Upload solutions to GitHub with proper organization
- Prevent duplicate uploads through tracking
- Maintain comprehensive logging for debugging
- Enable scheduled execution for continuous synchronization

---

## 🏗️ Project Architecture

### High-Level Flow
```
LeetCode API (GraphQL) 
    ↓
LeetCodeAPI (Fetch submissions & code)
    ↓
SubmissionStorage (Check if already processed)
    ↓
GitHubUploader (Upload to GitHub repository)
    ↓
main.py (Orchestrate the workflow)
```

### Technology Stack
- **Language**: Python 3.10+
- **LeetCode Integration**: GraphQL API + REST endpoints
- **GitHub Integration**: PyGithub library (GitHub API wrapper)
- **Credentials**: python-dotenv (.env file)
- **HTTP Client**: requests library
- **Logging**: Python's built-in logging module

### Dependencies (requirements.txt)
```
requests==2.31.0          # HTTP client for API calls
PyGithub==2.1.1          # GitHub API wrapper
python-dotenv==1.0.0     # Environment variable management
```

---

## 📁 File Structure & Responsibilities

### Core Modules

#### `main.py` - Main Orchestrator
**Purpose**: Central coordinator that ties all components together
- **Key Functions**:
  - `get_env_variable()`: Validates and retrieves environment variables
  - `main()`: Main orchestration logic
- **Responsibilities**:
  - Load credentials from `.env` file
  - Initialize all API clients
  - Coordinate data flow between modules
  - Implement retry logic and error handling
  - Log overall execution progress
- **Dependencies**: Uses all other modules (leetcode_api, github_uploader, storage, utils)

#### `leetcode_api.py` - LeetCode API Interactions
**Purpose**: Handle all communication with LeetCode
- **Class**: `LeetCodeAPI`
- **Key Methods**:
  - `fetch_recent_submissions(limit=20)`: Fetches recent submissions via GraphQL
  - `fetch_submission_detail(submission_id)`: Gets full submission code and details
- **Technical Details**:
  - Uses GraphQL queries for data retrieval
  - Requires LEETCODE_SESSION cookie and CSRFTOKEN for authentication
  - Implements proper error handling for API failures
  - Sets appropriate headers (User-Agent, Referer) to avoid blocking
- **Data Returned**:
  - Submission ID, status, language, timestamp
  - Problem title and slug
  - Full source code of the solution

#### `github_uploader.py` - GitHub Repository Operations
**Purpose**: Manage all interactions with GitHub repository
- **Class**: `GitHubUploader`
- **Key Methods**:
  - `test_connection()`: Validates GitHub authentication
  - `file_exists(path)`: Checks if file already exists in repo
  - `create_or_update_file()`: Creates new files or updates existing ones
  - `create_directory_structure()`: Organizes files into folders
- **Authentication**: Uses GitHub Personal Access Token (PAT)
- **Features**:
  - Prevents duplicate uploads via `file_exists()` check
  - Creates meaningful commit messages
  - Organizes solutions by problem category/name
  - Handles GitHub API exceptions gracefully

#### `storage.py` - State Management & Deduplication
**Purpose**: Track which submissions have been processed to prevent duplicates
- **Class**: `SubmissionStorage`
- **Persistence**: JSON file (`processed_submissions.json`)
- **Key Methods**:
  - `is_processed(submission_id)`: Checks if already uploaded
  - `mark_as_processed(submission_id)`: Records submission as processed
  - `get_all_processed()`: Returns set of all processed IDs
  - `get_stats()`: Returns statistics about uploads
- **File Format**:
  ```json
  {
    "uploaded": ["123456", "123457", "123458"]
  }
  ```

#### `utils.py` - Helper Functions & Utilities
**Purpose**: Provide reusable utility functions
- **Key Functions**:
  - `setup_logging()`: Configures logging to both file and console
  - `get_file_extension(language)`: Maps programming languages to file extensions
  - `format_file_name()`: Creates standardized file names with timestamps
  - `format_directory_path()`: Organizes solutions by category/problem
  - `sanitize_path()`: Removes invalid filesystem characters from paths
- **Language Support**: Python, Java, C++, JavaScript, TypeScript, Go, Rust, Ruby, PHP, C#, Swift, Kotlin, and more
- **Logging**: Outputs to both `logs/app.log` and console for debugging

### Configuration & Data Files

#### `.env` (Not in repository)
**Purpose**: Store sensitive credentials
**Required Variables**:
```
LEETCODE_SESSION=your_leetcode_session_cookie
CSRFTOKEN=your_csrf_token_or_csrf_cookie
GITHUB_TOKEN=your_github_personal_access_token
GITHUB_REPO=your_username/repo_name
LEETCODE_USERNAME=your_leetcode_username
```
⚠️ **SECURITY**: Never commit `.env` to version control

#### `processed_submissions.json`
**Purpose**: Persistent tracking of uploaded submissions
**Format**: JSON file with list of submission IDs
**Auto-created**: Yes, generated on first run
**Usage**: Prevents re-uploading the same solution

#### `logs/app.log`
**Purpose**: Detailed execution logs for debugging
**Auto-created**: Yes, created in logs directory on first run
**Log Level**: INFO (covers all important events and errors)
**Format**: `TIMESTAMP - MODULE_NAME - LEVEL - MESSAGE`

#### `README.md`
**Purpose**: User-facing documentation with setup and usage instructions

---

## 🔄 Workflow & Execution Flow

### Complete Execution Cycle

1. **Initialization**
   - Load environment variables from `.env`
   - Validate required credentials
   - Initialize logging system

2. **Connection Setup**
   - Initialize `LeetCodeAPI` with session credentials
   - Initialize `GitHubUploader` with GitHub token
   - Load `SubmissionStorage` from JSON file
   - Test connections to both services

3. **Fetch Submissions**
   - Query LeetCode GraphQL API for recent submissions
   - Filter for "ACCEPTED" submissions only
   - Extract submission metadata

4. **Deduplication Check**
   - For each submission, check if already in `processed_submissions.json`
   - Skip submissions that have been previously uploaded

5. **Fetch Submission Details**
   - For new submissions, retrieve full source code
   - Get problem details (title, slug, category)
   - Determine programming language

6. **Organize & Format**
   - Determine file extension based on language
   - Create directory path: `{category}/{problem_slug}/`
   - Format filename with timestamp and submission ID
   - Sanitize paths to remove invalid filesystem characters

7. **Upload to GitHub**
   - Check if file already exists in repository
   - Create or update file in GitHub repo
   - Create meaningful commit message
   - Handle upload failures gracefully

8. **Mark as Processed**
   - Record submission ID in `processed_submissions.json`
   - Update local storage state
   - Log successful upload

9. **Error Handling & Logging**
   - Catch and log all exceptions
   - Continue processing other submissions if one fails
   - Provide detailed error messages for troubleshooting

### Data Flow Example

```
LeetCode Submission:
{
  "id": "123456",
  "title": "Two Sum",
  "titleSlug": "two-sum",
  "lang": "Python3",
  "timestamp": 1704067200,
  "statusDisplay": "Accepted"
}
         ↓
Check: Already in processed_submissions.json? NO
         ↓
Fetch: Full source code from LeetCode
         ↓
Format: 
  - Directory: "arrays/two-sum/"
  - Filename: "2024-01-01_120000_123456.py"
  - Content: [Full Python source code]
         ↓
Upload: Create file in GitHub repository
         ↓
Record: Add "123456" to processed_submissions.json
```

---

## 🔐 Authentication & Security

### LeetCode Authentication
- **Session Cookie**: `LEETCODE_SESSION` - Identifies your LeetCode account
- **CSRF Token**: `CSRFTOKEN` - Security token from LeetCode
- **Obtaining**:
  1. Login to LeetCode.com
  2. Open browser DevTools (F12)
  3. Navigate to Application → Cookies
  4. Find `LEETCODE_SESSION` and copy its value
  5. Find `csrf_token` (may vary) and copy its value

### GitHub Authentication
- **Personal Access Token (PAT)**: `GITHUB_TOKEN`
- **Required Scope**: `repo` (full repository access)
- **Obtaining**:
  1. Go to GitHub → Settings → Developer Settings → Personal Access Tokens
  2. Click "Generate New Token"
  3. Select `repo` scope
  4. Generate and copy the token immediately (not retrievable later)

### Best Practices
- ✅ Store credentials in `.env` (never in code)
- ✅ Add `.env` to `.gitignore`
- ✅ Rotate tokens periodically
- ✅ Use minimal required scopes (PAT should only have `repo` scope)
- ✅ Review application permissions regularly

---

## 🚀 Usage & Deployment

### Local Execution
```bash
# One-time run
python main.py

# Check logs
tail -f logs/app.log
```

### Scheduled Execution (Linux/Mac)
```bash
# Edit crontab
crontab -e

# Run every 10 minutes
*/10 * * * * cd /path/to/project && python main.py >> logs/cron.log 2>&1
```

### Scheduled Execution (Windows)
- Use **Task Scheduler** to run `python main.py` on a schedule
- Configure task to run at desired intervals (e.g., every 30 minutes)

### Expected Output
```
2024-01-10 15:30:45 - root - INFO - ==================================================
2024-01-10 15:30:45 - root - INFO - LeetCode to GitHub Automation Started
2024-01-10 15:30:45 - root - INFO - ==================================================
2024-01-10 15:30:45 - __main__ - INFO - Initializing LeetCode API connection...
2024-01-10 15:30:46 - __main__ - INFO - Connected to LeetCode
2024-01-10 15:30:46 - leetcode_api - INFO - Fetched 20 recent submissions
2024-01-10 15:30:48 - __main__ - INFO - Processing submission: 123456 (Two Sum)
2024-01-10 15:30:49 - __main__ - INFO - Successfully uploaded to arrays/two-sum/
```

---

## 🔧 Configuration & Customization

### File Organization
**Default Structure in GitHub**:
```
your-repo/
├── arrays/
│   ├── two-sum/
│   │   └── 2024-01-10_150000_123456.py
│   └── best-time-to-buy-stock/
│       └── 2024-01-10_151000_123457.py
├── dynamic-programming/
│   └── climbing-stairs/
│       └── 2024-01-10_152000_123458.py
```

### Customizable Aspects
1. **Submission Limit**: Change `limit` parameter in `fetch_recent_submissions(limit=20)`
2. **Directory Structure**: Modify `format_directory_path()` in utils.py
3. **Filename Format**: Modify `format_file_name()` in utils.py
4. **Commit Messages**: Customize in `github_uploader.py`
5. **Logging Level**: Change `logging.INFO` to `logging.DEBUG` in utils.py
6. **Language Extensions**: Add/modify `LANGUAGE_EXTENSION_MAP` in utils.py

---

## 📊 Monitoring & Troubleshooting

### Check Status
1. **Recent Uploads**: `tail -f logs/app.log`
2. **Processed Count**: Check `processed_submissions.json` for array length
3. **GitHub Repo**: Verify files appear in your repository

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `Missing required environment variable` | `.env` not set up | Create `.env` with all required variables |
| `Failed to authenticate with LeetCode` | Invalid session/CSRF token | Refresh tokens from LeetCode DevTools |
| `GithubException: 401` | Invalid GitHub token | Verify token in `.env` and regenerate if needed |
| `No new submissions found` | Already uploaded all accepted problems | Expected behavior if all solutions already uploaded |
| `FileNotFoundError: logs/` | First run | Normal, logs directory is created automatically |

### Debugging
1. Check `logs/app.log` for detailed error messages
2. Run with test credentials to validate setup
3. Verify `.env` file has no extra spaces or quotes
4. Ensure GitHub token has `repo` scope
5. Verify LeetCode credentials are current (may expire)

---

## 📈 Performance & Limitations

### API Rate Limits
- **LeetCode**: No strict public rate limit (respectful delays recommended)
- **GitHub**: 5,000 requests/hour per authenticated user
- **Recommendation**: Run no more frequently than every 5-10 minutes

### Scalability
- Efficiently handles hundreds of submissions
- Deduplication prevents unnecessary API calls
- Storage file remains small (JSON with submission IDs)

### Known Limitations
1. Only captures "ACCEPTED" submissions
2. Requires valid session cookies (may expire)
3. Cannot retrieve deleted submissions
4. GitHub API rate limits apply for large uploads
5. File size limited by GitHub (100MB for web interface)

---

## 🎓 Learning Points & Code Quality

### Best Practices Implemented
- ✅ **Modular Design**: Separated concerns (API, storage, upload, utils)
- ✅ **Error Handling**: Try-catch blocks with meaningful error messages
- ✅ **Logging**: Comprehensive logging to file and console
- ✅ **Configuration**: Environment variables for sensitive data
- ✅ **Type Hints**: Python type annotations for clarity
- ✅ **Documentation**: Docstrings for all functions and classes
- ✅ **Deduplication**: Prevents unnecessary uploads and API calls

### Testing & Validation
- Connection tests to both APIs before processing
- File existence checks before uploading
- Graceful error handling for API failures
- Comprehensive logging for debugging

---

## 📝 File Manifest

| File | Purpose | Type |
|------|---------|------|
| `main.py` | Main orchestrator | Source Code |
| `leetcode_api.py` | LeetCode API integration | Source Code |
| `github_uploader.py` | GitHub operations | Source Code |
| `storage.py` | State management | Source Code |
| `utils.py` | Helper functions | Source Code |
| `.env` | Credentials (not in repo) | Configuration |
| `processed_submissions.json` | Upload tracking | Data |
| `requirements.txt` | Python dependencies | Configuration |
| `logs/app.log` | Execution logs | Logs |
| `README.md` | User documentation | Documentation |
| `CONTEXT.md` | This file - Project context | Documentation |

---

## 🔗 Related Resources

- **LeetCode API Documentation**: https://leetcode.com/graphql
- **PyGithub Documentation**: https://pygithub.readthedocs.io/
- **GitHub Personal Access Tokens**: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token
- **Python Logging**: https://docs.python.org/3/library/logging.html

---

## 📄 Document Information

- **Created**: 2024-01-10
- **Last Updated**: 2024-01-10
- **Project Type**: Python Automation
- **Status**: Active Development
