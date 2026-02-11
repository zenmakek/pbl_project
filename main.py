import logging
import os
from dotenv import load_dotenv
from leetcode_api import LeetCodeAPI
from github_uploader import GitHubUploader
from storage import SubmissionStorage
from utils import (
    setup_logging,
    get_file_extension,
    format_file_name,
    sanitize_path,
)

# Load environment variables
load_dotenv()

# Setup logging
logger = setup_logging()


def get_env_variable(key: str, required: bool = True) -> str:
    """Get environment variable with validation."""
    value = os.getenv(key)
    if required and not value:
        raise ValueError(f"Missing required environment variable: {key}")
    return value


def main():
    """Main orchestrator function."""
    
    logger.info("=" * 50)
    logger.info("LeetCode to GitHub Automation Started")
    logger.info("=" * 50)

    # Load credentials
    try:
        leetcode_session = get_env_variable("LEETCODE_SESSION")
        csrf_token = get_env_variable("CSRFTOKEN")
        github_token = get_env_variable("GITHUB_TOKEN")
        github_repo = get_env_variable("GITHUB_REPO")
        leetcode_username = get_env_variable("LEETCODE_USERNAME")
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        logger.error("Please set up your .env file with required credentials")
        return False

    # Initialize components
    logger.info("Initializing LeetCode API connection...")
    lc_api = LeetCodeAPI(leetcode_session, csrf_token, leetcode_username)

    logger.info("Initializing GitHub connection...")
    gh_uploader = GitHubUploader(github_token, github_repo)

    storage = SubmissionStorage()

    # Test connections
    if not lc_api.test_connection():
        logger.error("Failed to connect to LeetCode. Check your credentials.")
        return False

    if not gh_uploader.test_connection():
        logger.error("Failed to connect to GitHub. Check your token and repository.")
        return False

    logger.info("Connections successful!")

    # Fetch submissions
    logger.info("Fetching recent submissions...")
    submissions = lc_api.fetch_recent_submissions(limit=50)

    if not submissions:
        logger.warning("No submissions found or error occurred")
        return False

    # Filter accepted submissions
    accepted_submissions = lc_api.filter_accepted(submissions)
    logger.info(f"Processing {len(accepted_submissions)} accepted submissions")

    # Process each submission
    processed_count = 0
    skipped_count = 0
    failed_count = 0

    for submission in accepted_submissions:
        submission_id = submission.get("id")
        title = submission.get("title")
        title_slug = submission.get("titleSlug")
        language = submission.get("langName")

        # Check if already processed
        if storage.is_processed(submission_id):
            logger.info(f"Skipping already processed: {title} ({submission_id})")
            skipped_count += 1
            continue

        # Fetch submission details
        logger.info(f"Fetching details for: {title} ({submission_id})")
        submission_detail = lc_api.fetch_submission_detail(submission_id)

        if not submission_detail:
            logger.warning(f"Could not fetch details for {title} ({submission_id})")
            failed_count += 1
            continue

        # Extract code
        code = submission_detail.get("code")
        if not code:
            logger.warning(f"No code found for {title} ({submission_id})")
            failed_count += 1
            continue

        # Prepare file
        extension = get_file_extension(language)
        file_name = format_file_name(title_slug, submission_id, extension)

        # Sanitize title slug for path
        safe_title_slug = sanitize_path(title_slug)

        # Upload to GitHub
        logger.info(f"Uploading {title} to GitHub...")
        if gh_uploader.upload_submission(
            title_slug=safe_title_slug,
            file_name=file_name,
            content=code,
            category=None,  # Change to desired category if needed
            title=title
        ):
            storage.mark_as_processed(submission_id)
            logger.info(f"✓ Successfully uploaded: {title}")
            processed_count += 1
        else:
            logger.error(f"✗ Failed to upload: {title}")
            failed_count += 1

    # Summary
    logger.info("=" * 50)
    logger.info("SUMMARY")
    logger.info("=" * 50)
    logger.info(f"Processed: {processed_count}")
    logger.info(f"Skipped (already uploaded): {skipped_count}")
    logger.info(f"Failed: {failed_count}")
    
    stats = storage.get_stats()
    logger.info(f"Total uploaded submissions: {stats['total_uploaded']}")
    
    logger.info("=" * 50)
    logger.info("LeetCode to GitHub Automation Completed")
    logger.info("=" * 50)

    return processed_count > 0 or skipped_count > 0


if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        exit(1)
