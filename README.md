# LeetCode → GitHub Auto Uploader

Automatically upload your accepted LeetCode submissions to a GitHub repository.

## Features

- ✅ Polls LeetCode for accepted submissions
- ✅ Fetches submission code and metadata
- ✅ Automatically uploads to GitHub
- ✅ Deduplication (avoids re-uploading)
- ✅ Structured organization
- ✅ Comprehensive logging

## Project Structure

```
project/
├── main.py                    # Orchestrator
├── leetcode_api.py           # LeetCode API interactions
├── github_uploader.py        # GitHub operations
├── storage.py                # State management
├── utils.py                  # Helper functions
├── .env                      # Credentials (not in repo)
├── processed_submissions.json # Upload tracking
├── logs/
│   └── app.log              # Execution logs
└── README.md                # This file
```

## Requirements

### Accounts
- LeetCode account
- GitHub account

### Dependencies
```bash
pip install requests PyGithub python-dotenv
```

Python 3.10+

## Setup

### 1. Clone / Setup Project

```bash
cd LeetcodeGithubProject
pip install -r requirements.txt
```

### 2. Get LeetCode Credentials

1. Login to [LeetCode](https://leetcode.com)
2. Open DevTools (F12)
3. Go to **Application** → **Cookies**
4. Copy values for:
   - `LEETCODE_SESSION`
   - `CSRFTOKEN` (or `csrf_token` depending on naming)

### 3. Get GitHub Token

1. Go to GitHub → Settings → Developer Settings → Personal Access Tokens
2. Generate a new token with `repo` scope
3. Copy the token

### 4. Configure Environment

Create a `.env` file in the project root:

```
LEETCODE_SESSION=your_leetcode_session_cookie_here
CSRFTOKEN=your_csrf_token_here
GITHUB_TOKEN=your_github_personal_access_token_here
GITHUB_REPO=your_username/your_repo_name
LEETCODE_USERNAME=your_leetcode_username
```

⚠️ **Never commit `.env` to version control!**

### 5. Create GitHub Repository

Create a new repository on GitHub (e.g., `leetcode-solutions`) where solutions will be uploaded.

## Usage

### Run Once

```bash
python main.py
```

### Schedule with Cron (Linux/Mac)

Edit crontab:
```bash
crontab -e
```

Add line to run every 10 minutes:
```
*/10 * * * * cd /path/to/project && python main.py >> /dev/null 2>&1
```

### Schedule with Task Scheduler (Windows)

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger: Repeat every X minutes
4. Set action: Run `python main.py` in project directory

### Schedule with GitHub Actions

Create `.github/workflows/leetcode-sync.yml`:

```yaml
name: LeetCode Sync

on:
  schedule:
    - cron: '*/30 * * * *'  # Every 30 minutes
  workflow_dispatch:

jobs:
  sync:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - run: pip install -r requirements.txt
      - run: python main.py
        env:
          LEETCODE_SESSION: ${{ secrets.LEETCODE_SESSION }}
          CSRFTOKEN: ${{ secrets.CSRFTOKEN }}
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          GITHUB_REPO: ${{ secrets.GITHUB_REPO }}
          LEETCODE_USERNAME: ${{ secrets.LEETCODE_USERNAME }}
```

## How It Works

1. **Fetch Submissions** - Uses LeetCode GraphQL API to get recent submissions
2. **Filter Accepted** - Only processes submissions with "Accepted" status
3. **Deduplication** - Checks `processed_submissions.json` to avoid re-uploads
4. **Fetch Details** - Retrieves full source code for each accepted submission
5. **Organize Files** - Creates files with format: `{timestamp}_{submission_id}.{ext}`
6. **Upload to GitHub** - Pushes files to repository with descriptive commit messages
7. **Track State** - Updates `processed_submissions.json` after successful upload

## File Organization

Default structure:
```
your-repo/
├── two-sum/
│   └── 2025-01-01_123456.py
├── add-two-numbers/
│   └── 2025-01-02_789012.py
└── ...
```

Optional category-based:
```
your-repo/
├── arrays/
│   ├── two-sum/
│   │   └── 2025-01-01_123456.py
│   └── add-two-numbers/
│       └── 2025-01-02_789012.py
├── dynamic-programming/
│   └── ...
└── ...
```

## Logging

All activities are logged to:
- **Console** - Real-time output
- **File** - `logs/app.log` - Persistent history

View logs:
```bash
tail -f logs/app.log
```

## Error Handling

The script handles:
- ❌ Expired LeetCode cookies
- ❌ Network timeouts
- ❌ Invalid GitHub tokens
- ❌ Rate limiting
- ❌ Duplicate uploads

## Security

- 🔐 Credentials stored in `.env` (not in git)
- 🔐 No sensitive data in logs
- 🔐 Uses GitHub Personal Access Token with minimal scope

## Troubleshooting

### "Missing required environment variable"
- Ensure `.env` file exists in project root
- Check all required variables are set

### "Failed to connect to LeetCode"
- Cookies may have expired → Get new ones
- Username must match LeetCode account
- Check internet connection

### "Failed to connect to GitHub"
- Verify GitHub token is valid and not expired
- Check repository name format: `username/repo-name`
- Token must have `repo` scope

### "No submissions found"
- You may not have accepted any submissions recently
- Check LeetCode account for accepted problems

## Limitations

- Relies on unofficial LeetCode APIs (may break if LeetCode changes their API)
- Cookies can expire and need refreshing
- Subject to rate limiting from both LeetCode and GitHub
