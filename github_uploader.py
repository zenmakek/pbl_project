import logging
from github import Github, GithubException
from typing import Optional

logger = logging.getLogger(__name__)


class GitHubUploader:
    """Handle GitHub repository operations."""

    def __init__(self, github_token: str, repo_name: str):
        """
        Initialize GitHub uploader.

        Args:
            github_token: Personal access token
            repo_name: Repository name in format 'username/repo-name'
        """
        self.github_token = github_token
        self.repo_name = repo_name
        
        try:
            self.client = Github(github_token)
            self.repo = self.client.get_user().get_repo(repo_name.split("/")[1])
            logger.info(f"Connected to repository: {repo_name}")
        except GithubException as e:
            logger.error(f"Failed to authenticate with GitHub: {e}")
            self.repo = None

    def test_connection(self) -> bool:
        """Test if GitHub connection is valid."""
        try:
            if self.repo:
                # Just verify we can access the repo name and URL
                _ = self.repo.name
                _ = self.repo.html_url
                return True
        except Exception as e:
            logger.error(f"GitHub connection test failed: {e}")
        return False

    def file_exists(self, path: str) -> bool:
        """Check if file exists in repository."""
        try:
            self.repo.get_contents(path)
            return True
        except GithubException:
            return False

    def create_or_update_file(
        self, 
        file_path: str, 
        content: str, 
        commit_message: str,
        overwrite: bool = False
    ) -> bool:
        """
        Create or update a file in the repository.

        Args:
            file_path: Path in repository (e.g., 'arrays/two-sum/solution.py')
            content: File content
            commit_message: Commit message
            overwrite: Whether to overwrite existing file

        Returns:
            True if successful, False otherwise
        """
        try:
            # Check if file exists
            try:
                existing_file = self.repo.get_contents(file_path)
                if not overwrite:
                    logger.warning(f"File {file_path} already exists, skipping")
                    return False
                
                # Update existing file
                self.repo.update_file(
                    file_path,
                    commit_message,
                    content,
                    existing_file.sha
                )
                logger.info(f"Updated file: {file_path}")
                return True

            except GithubException:
                # File doesn't exist, create it
                self.repo.create_file(
                    file_path,
                    commit_message,
                    content
                )
                logger.info(f"Created file: {file_path}")
                return True

        except GithubException as e:
            logger.error(f"Error uploading file {file_path}: {e}")
            return False

    def ensure_directory_structure(self, directory_path: str) -> bool:
        """
        Ensure directory structure exists by creating a .gitkeep file if needed.
        For empty repos, this may fail, so we just return True and let the file creation handle it.

        Args:
            directory_path: Directory path (e.g., 'arrays/two-sum/')

        Returns:
            True (directory creation is handled by file creation)
        """
        # For simplicity, directory structure is created automatically when files are created
        # PyGithub handles parent directory creation
        return True

    def upload_submission(
        self,
        title_slug: str,
        file_name: str,
        content: str,
        category: str = None,
        title: str = None
    ) -> bool:
        """
        Upload a submission to the repository.

        Args:
            title_slug: Problem slug (e.g., 'two-sum')
            file_name: File name with extension
            content: Source code
            category: Optional category (e.g., 'arrays')
            title: Problem title for commit message

        Returns:
            True if successful
        """
        # Build file path
        if category:
            file_path = f"{category}/{title_slug}/{file_name}"
        else:
            file_path = f"{title_slug}/{file_name}"

        # Build commit message
        commit_msg = f"Add LeetCode solution: {title or title_slug} (Accepted)"

        return self.create_or_update_file(file_path, content, commit_msg)

    def get_repo_url(self) -> str:
        """Get the HTTPS URL of the repository."""
        if self.repo:
            return self.repo.clone_url
        return ""
